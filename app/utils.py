import re, pandas as pd

def clean_text(x: str) -> str:
    s = "" if x is None or (isinstance(x, float) and pd.isna(x)) else str(x)
    s = s.lower()
    s = re.sub(r"http\S+|www\.\S+", " ", s)
    s = re.sub(r"[^a-z0-9\s\-\+\#\./]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def norm_url(u: str) -> str:
    s = (u or "").strip().lower()
    s = s.split("?")[0].rstrip("/")
    return s
