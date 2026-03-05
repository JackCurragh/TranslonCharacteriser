#!/usr/bin/env python3
import argparse
import pandas as pd
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--features', nargs='+', required=True, help='List of feature TSV files')
    ap.add_argument('--output', required=True)
    a = ap.parse_args()
    dfs = []
    for i, f in enumerate(a.features):
        p = Path(f)
        df = pd.read_csv(p, sep='\t')
        # prefix all non-id columns by stem
        stem = p.stem
        df = df.rename(columns={c: f"{stem}_{c}" for c in df.columns if c != 'id'})
        dfs.append(df)
    if not dfs:
        raise SystemExit('No features to fuse')
    out = dfs[0]
    for df in dfs[1:]:
        out = out.merge(df, on='id', how='outer')
    out.to_csv(a.output, sep='\t', index=False)

if __name__ == '__main__':
    main()
