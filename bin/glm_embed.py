#!/usr/bin/env python3
import argparse, sys
import pandas as pd
import numpy as np
try:
    import torch
    from transformers import AutoModel, AutoTokenizer
except Exception as e:
    print(f"FATAL: transformers/torch not available: {e}", file=sys.stderr)
    sys.exit(1)

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--model', default='InstaDeepAI/nucleotide-transformer-250m-1000g')
    ap.add_argument('--batch_size', type=int, default=8)
    a = ap.parse_args(argv)
    df = pd.read_csv(a.input, sep='\t')
    seqs = [str(s).replace(' ','').upper() if pd.notna(s) else '' for s in df.get('nuc_window', df.get('nucleotide', pd.Series(['']*len(df))))]
    tok = AutoTokenizer.from_pretrained(a.model)
    mdl = AutoModel.from_pretrained(a.model)
    mdl.eval()
    vecs = []
    for i in range(0, len(seqs), a.batch_size):
        batch = seqs[i:i+a.batch_size]
        inputs = tok(batch, return_tensors='pt', padding=True, truncation=True)
        with torch.no_grad():
            out = mdl(**inputs)
            last = out.last_hidden_state
            mask = inputs['attention_mask'].unsqueeze(-1)
            mean = (last * mask).sum(1) / mask.sum(1).clamp(min=1)
            vecs.append(mean.cpu().numpy())
    X = np.vstack(vecs) if vecs else np.zeros((len(seqs), mdl.config.hidden_size))
    emb = pd.DataFrame(X)
    emb.insert(0, 'id', df['id'].values)
    emb.to_csv(a.output, sep='\t', index=False)

if __name__ == '__main__':
    main()
