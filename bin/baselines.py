#!/usr/bin/env python3
import argparse, sys
import pandas as pd
import numpy as np
AA = list("ACDEFGHIKLMNPQRSTVWY")

def aa_comp(seq: str):
    seq = (seq or '').upper()
    total = len(seq) or 1
    d = {aa:0 for aa in AA}
    for c in seq:
        if c in d: d[c]+=1
    return {f'aa_{k}': v/total for k,v in d.items()}

def kmer2(seq: str):
    seq = (seq or '').upper()
    if len(seq) < 2: return {}
    total = len(seq) - 1
    d = {}
    for i in range(total):
        k = seq[i:i+2]
        d[k] = d.get(k,0)+1
    return {f'k2_{k}': v/total for k,v in d.items()}

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--output', required=True)
    a = ap.parse_args(argv)
    df = pd.read_csv(a.input, sep='\t')
    rows = []
    for _,r in df.iterrows():
        pep = r.get('peptide', None)
        feat = {'id': r['id'], 'len_pep': len(pep) if isinstance(pep,str) else np.nan}
        feat.update(aa_comp(pep or ''))
        feat.update(kmer2(pep or ''))
        rows.append(feat)
    out = pd.DataFrame(rows).fillna(0.0)
    out.to_csv(a.output, sep='\t', index=False)

if __name__ == '__main__':
    main()
