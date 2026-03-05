#!/usr/bin/env python3
import argparse
import pandas as pd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--output_bed', required=True)
    ap.add_argument('--output_map', required=True)
    ap.add_argument('--window', type=int, default=512)
    a = ap.parse_args()
    df = pd.read_csv(a.input, sep='\t')
    if not set(['id','chrom','start','end']).issubset(df.columns):
        raise SystemExit('Input must contain id, chrom, start, end columns')
    # center and expand to fixed window
    rows = []
    maps = []
    for _, r in df.iterrows():
        mid = int((int(r['start']) + int(r['end']))/2)
        half = a.window//2
        s = max(0, mid - half)
        e = s + a.window
        rows.append((r['chrom'], s, e, r['id']))
        maps.append({'id': r['id'], 'chrom': r['chrom'], 'start': s, 'end': e})
    with open(a.output_bed, 'w') as fh:
        for chrom, s, e, name in rows:
            fh.write(f"{chrom}\t{s}\t{e}\t{name}\n")
    pd.DataFrame(maps).to_csv(a.output_map, sep='\t', index=False)

if __name__ == '__main__':
    main()
