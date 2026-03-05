#!/usr/bin/env python3
import argparse
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--features', required=True)
    ap.add_argument('--input', required=True)
    ap.add_argument('--output', required=True)
    a = ap.parse_args(argv)
    feats = pd.read_csv(a.features, sep='\t')
    df = pd.read_csv(a.input, sep='\t')
    if 'label' not in df.columns:
        open(a.output,'w').write('No label column in input; skipping classification.\n')
        return
    merged = df[['id','label']].merge(feats, on='id', how='inner')
    X = merged.drop(columns=['id','label']).values
    y = merged['label'].values
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    clf = LogisticRegression(max_iter=200)
    clf.fit(Xtr, ytr)
    yhat = clf.predict(Xte)
    open(a.output,'w').write(classification_report(yte, yhat))

if __name__ == '__main__':
    main()
