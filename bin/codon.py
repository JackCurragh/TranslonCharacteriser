#!/usr/bin/env python3
import argparse
import pandas as pd
import numpy as np
from math import log

STOPS = {"UAA","UAG","UGA"}
NUC = set('ACGU')

def to_rna(seq: str) -> str:
    s = (seq or '').upper().replace('T','U')
    return ''.join([c for c in s if c in NUC])

def codons(seq: str):
    n = (len(seq)//3)*3
    seq = seq[:n]
    return [seq[i:i+3] for i in range(0, n, 3)]

def dinuc_odds(seq: str, di: str):
    if not seq:
        return 0.0
    di = di.upper()
    L = len(seq)
    di_count = sum(1 for i in range(L-1) if seq[i:i+2]==di)
    p_di = di_count/max(1, L-1)
    p_a = seq.count(di[0])/L
    p_b = seq.count(di[1])/L
    denom = (p_a*p_b) if (p_a>0 and p_b>0) else 1e-9
    return float(p_di/denom)

def shannon_entropy(counts):
    total = sum(counts.values())
    if total == 0:
        return 0.0
    H = 0.0
    for v in counts.values():
        if v>0:
            p = v/total
            H -= p*log(p)
    # Normalize by log(K) for comparability
    K = max(1, len([v for v in counts.values() if v>0]))
    return float(H / log(K)) if K>1 else 0.0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--output', required=True)
    args = ap.parse_args()
    df = pd.read_csv(args.input, sep='\t')
    rows = []
    for _, r in df.iterrows():
        rid = r['id']
        seq = to_rna(str(r.get('nucleotide', '')))
        if not seq:
            window = to_rna(str(r.get('nuc_window','')))
            # derive coding from first AUG to end if any
            pos = window.find('AUG')
            seq = window[pos:] if pos>=0 else ''
        cds_codons = codons(seq)
        third = [c[2] for c in cds_codons if len(c)==3]
        gc = (seq.count('G')+seq.count('C'))/len(seq) if len(seq)>0 else 0.0
        gc3 = (third.count('G')+third.count('C'))/len(third) if len(third)>0 else 0.0
        inframe_stops = sum(1 for c in cds_codons if c in STOPS)
        ent = shannon_entropy({c: cds_codons.count(c) for c in set(cds_codons)}) if cds_codons else 0.0
        cpg = dinuc_odds(seq, 'CG')
        upa = dinuc_odds(seq, 'UA')
        rows.append({
            'id': rid,
            'codon_len_nt': len(seq),
            'codon_len_codon': len(cds_codons),
            'codon_gc': gc,
            'codon_gc3': gc3,
            'codon_inframe_stop_count': inframe_stops,
            'codon_codon_entropy': ent,
            'codon_CpG_odds': cpg,
            'codon_UpA_odds': upa,
        })
    out = pd.DataFrame(rows)
    out.to_csv(args.output, sep='\t', index=False)

if __name__ == '__main__':
    main()
