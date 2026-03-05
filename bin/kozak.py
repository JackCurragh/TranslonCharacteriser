#!/usr/bin/env python3
import argparse
import pandas as pd
import numpy as np

STOPS = {"UAA","UAG","UGA"}

def to_rna(seq: str) -> str:
    s = (seq or '').upper().replace('T','U')
    return s

def find_first_aug(seq: str):
    idx = seq.find('AUG')
    return idx

def kozak_flags(window: str, aug_idx: int):
    minus3 = window[aug_idx-3] if aug_idx is not None and aug_idx >= 3 else 'N'
    plus4_idx = aug_idx + 3  # 0-based; +4 rel A is index +3
    plus4 = window[plus4_idx] if aug_idx is not None and plus4_idx < len(window) else 'N'
    minus3_R = 1 if minus3 in {'A','G'} else 0
    plus4_G = 1 if plus4 == 'G' else 0
    strong = 1 if (minus3_R and plus4_G) else 0
    return minus3_R, plus4_G, strong

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--output', required=True)
    args = ap.parse_args()
    df = pd.read_csv(args.input, sep='\t')
    rows = []
    for _, r in df.iterrows():
        rid = r['id']
        window = to_rna(str(r.get('nuc_window', '')))
        nuc = to_rna(str(r.get('nucleotide', '')))
        aug_idx = find_first_aug(window) if window else -1
        uaug_count = window.count('AUG') if window else 0
        m3, p4, strong = kozak_flags(window, aug_idx if aug_idx>=0 else None)
        rows.append({
            'id': rid,
            'kozak_uaug_count': uaug_count,
            'kozak_first_aug_pos': int(aug_idx),
            'kozak_minus3_R': m3,
            'kozak_plus4_G': p4,
            'kozak_strong': strong,
        })
    out = pd.DataFrame(rows)
    out.to_csv(args.output, sep='\t', index=False)

if __name__ == '__main__':
    main()
