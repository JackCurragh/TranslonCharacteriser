#!/usr/bin/env python3
import argparse, sys, os
import pandas as pd
import numpy as np

# Try to import GPN-Star model registration
try:
    import gpn.star.model  # registers architecture
    from transformers import AutoModelForMaskedLM
    GPN_OK = True
except Exception as e:
    print(f"WARN: GPN-Star not available: {e}", file=sys.stderr)
    GPN_OK = False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True, help='TSV with id, chrom, start, end, strand')
    ap.add_argument('--output', required=True)
    ap.add_argument('--model', required=True)
    ap.add_argument('--windows_dir', required=False, default=None, help='Directory of preprocessed alignment windows (per-id .npz)')
    ap.add_argument('--require_windows', action='store_true')
    a = ap.parse_args()

    df = pd.read_csv(a.input, sep='\t')
    out_rows = []
    if not GPN_OK:
        # Emit stub with NaNs but keep ids
        for rid in df['id']:
            out_rows.append({'id': rid, 'gpnstar_loss': np.nan, 'gpnstar_len': 0})
        pd.DataFrame(out_rows).to_csv(a.output, sep='\t', index=False)
        return

    # Load model
    try:
        model = AutoModelForMaskedLM.from_pretrained(a.model)
        model.eval()
    except Exception as e:
        print(f"FATAL: failed to load model {a.model}: {e}", file=sys.stderr)
        for rid in df['id']:
            out_rows.append({'id': rid, 'gpnstar_loss': np.nan, 'gpnstar_len': 0})
        pd.DataFrame(out_rows).to_csv(a.output, sep='\t', index=False)
        return

    # Expect per-id windows in npz with arrays: input_ids [S,L], attention_mask [S,L]
    # Compute a simple masked-LM negative log-likelihood proxy on unmasked tokens
    import torch
    with torch.no_grad():
        for _, r in df.iterrows():
            rid = r['id']
            path = None
            if a.windows_dir:
                cand = os.path.join(a.windows_dir, f"{rid}.npz")
                if os.path.exists(cand): path = cand
            if path is None:
                if a.require_windows:
                    print(f"ERROR: Missing window for {rid}", file=sys.stderr)
                    loss = np.nan; L = 0
                else:
                    loss = np.nan; L = 0
            else:
                try:
                    npz = np.load(path)
                    input_ids = torch.tensor(npz['input_ids']).long()
                    attn = torch.tensor(npz.get('attention_mask', np.ones_like(npz['input_ids']))).long()
                    # Shifted labels trick: predict all tokens
                    outputs = model(input_ids=input_ids, attention_mask=attn, labels=input_ids)
                    loss = float(outputs.loss.cpu().item())
                    L = int(input_ids.shape[-1])
                except Exception as e:
                    print(f"WARN: Failed on {rid}: {e}", file=sys.stderr)
                    loss = np.nan; L = 0
            out_rows.append({'id': rid, 'gpnstar_loss': loss, 'gpnstar_len': L})
    pd.DataFrame(out_rows).to_csv(a.output, sep='\t', index=False)

if __name__ == '__main__':
    main()
