from typing import List, Dict, Optional
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .utils import clean_text

class RecoIndex:
    def __init__(self, catalog_df: pd.DataFrame, name_col: str, url_col: str, ttype_col: Optional[str]):
        self.df = catalog_df.reset_index(drop=True)
        self.name_col, self.url_col, self.ttype_col = name_col, url_col, ttype_col
        self.vectorizer = TfidfVectorizer(ngram_range=(1,2), min_df=2, max_features=50000)
        self.X = self.vectorizer.fit_transform(self.df["_text"].fillna(""))

    def search(self, query: str, k: int = 10) -> pd.DataFrame:
        qv = self.vectorizer.transform([clean_text(query)])
        sims = cosine_similarity(qv, self.X).ravel()
        idx = np.argsort(-sims)[:max(k,10)]
        out = self.df.iloc[idx][[self.name_col, self.url_col, self.ttype_col] if self.ttype_col else [self.name_col, self.url_col]].copy()
        out["score"] = sims[idx]
        return out

    def balanced_topk(self, query: str, k: int = 10, enforce_balance: bool = True) -> pd.DataFrame:
        base = self.search(query, k=50)
        if not enforce_balance or self.ttype_col is None:
            return base.head(k)
        # enforce mix of K and P when both appear
        k_part = base[base[self.ttype_col].str.upper().str.contains("K", na=False)].head(k//2)
        p_part = base[base[self.ttype_col].str.upper().str.contains("P", na=False)].head(k - len(k_part))
        merged = pd.concat([k_part, p_part], axis=0).drop_duplicates(subset=[self.url_col]).head(k)
        if len(merged) < k:  # backfill
            backfill = base[~base[self.url_col].isin(merged[self.url_col])].head(k - len(merged))
            merged = pd.concat([merged, backfill], axis=0)
        return merged.head(k)
