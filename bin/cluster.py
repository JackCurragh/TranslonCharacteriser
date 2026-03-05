#!/usr/bin/env python3
import argparse
import pandas as pd
import numpy as np

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--features', required=True)
    ap.add_argument('--output', required=True)
    a = ap.parse_args(argv)
    df = pd.read_csv(a.features, sep='\t')
    X = df.drop(columns=[c for c in ['id'] if c in df.columns]).values
    try:
        import umap
        import hdbscan
        reducer = umap.UMAP(n_neighbors=15, min_dist=0.1, metric='cosine', random_state=42)
        Z = reducer.fit_transform(X)
        clusterer = hdbscan.HDBSCAN(min_cluster_size=20, metric='euclidean')
        labels = clusterer.fit_predict(Z)
    except Exception:
        from sklearn.cluster import KMeans
        k = 5 if len(df) >= 5 else max(1, len(df))
        km = KMeans(n_clusters=k, n_init=10, random_state=42)
        labels = km.fit_predict(X)
    out = pd.DataFrame({'id': df['id'].values if 'id' in df.columns else np.arange(len(df)), 'cluster': labels})
    out.to_csv(a.output, sep='\t', index=False)

if __name__ == '__main__':
    main()
