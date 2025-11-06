import re, numpy as np, pandas as pd
from .utils import norm_url

def mean_recall_at_k(train_df: pd.DataFrame, recommender, url_col: str, k:int=10) -> float:
    label_cols = [c for c in train_df.columns if c != "query"]
    scores = []
    for _, row in train_df.iterrows():
        q = row["query"]
        labels = []
        for c in label_cols:
            v = row[c]
            if pd.isna(v): continue
            parts = re.split(r"[,;\n]+", str(v)) if isinstance(v, str) else [str(v)]
            labels.extend([p.strip() for p in parts if p.strip()])
        # normalize to URL set
        label_urls = {norm_url(l) for l in labels if l.lower().startswith("http")}
        rec = recommender.balanced_topk(q, k=k, enforce_balance=True)
        rec_urls = [norm_url(u) for u in rec[url_col].tolist()]
        unique_rec_urls = list(dict.fromkeys(rec_urls))  # dedupe
        if label_urls:
            hits = sum(u in label_urls for u in unique_rec_urls[:k])
            scores.append(hits / max(1, len(label_urls)))
    return float(np.mean(scores)) if scores else float("nan")
