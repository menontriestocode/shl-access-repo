import pandas as pd
from pathlib import Path
from .utils import clean_text

CAT_ALLOWED_COLS = ["name","title","url","link","description","summary","skills","competencies","test type","type"]

def _find_col(cols, *keys):
    low = {c.lower(): c for c in cols}
    for k in keys:
        for lc, orig in low.items():
            if k in lc:
                return orig
    return None

def load_excel_catalog(xlsx_path: str) -> pd.DataFrame:
    xls = pd.ExcelFile(xlsx_path)
    dfs = {s: xls.parse(s) for s in xls.sheet_names}
    # pick sheet containing name+url
    best = None
    for s, df in dfs.items():
        cols = [c.strip() for c in df.columns]
        has_url = any("url" in c.lower() or "link" in c.lower() for c in cols)
        has_name = any("name" in c.lower() or "title" in c.lower() for c in cols)
        if has_url and has_name: best = df; break
    if best is None: best = list(dfs.values())[0]
    cat = best.copy()
    # standardize
    cat.columns = [c.strip() for c in cat.columns]
    name_col = _find_col(cat.columns, "name","title") or cat.columns[0]
    url_col  = _find_col(cat.columns, "url","link")
    desc_col = _find_col(cat.columns, "description","summary","about","detail","content")
    skills   = _find_col(cat.columns, "skills","competenc")
    ttype    = _find_col(cat.columns, "test type","test_type","type")
    text_cols = [c for c in [name_col, desc_col, skills, ttype] if c]
    cat["_name_col"] = name_col; cat["_url_col"] = url_col; cat["_ttype_col"] = ttype
    cat["_text"] = cat[text_cols].astype(str).applymap(clean_text).agg(" ".join, axis=1)
    cat["_text"] = cat.apply(lambda r: r["_text"] if r["_text"] else clean_text(r[name_col]), axis=1)
    return cat, name_col, url_col, ttype

def load_train_test(xlsx_path: str):
    xls = pd.ExcelFile(xlsx_path)
    dfs = {s: xls.parse(s) for s in xls.sheet_names}
    train = None; test = None
    for s, df in dfs.items():
        cols = [c.strip().lower() for c in df.columns.astype(str)]
        if "query" in cols and any(k in c for c in cols for k in ["label","relevant","assessment"]): train = df.copy()
        if cols == ["query"] or ("query" in cols and len(cols)==1): test = df.copy()
    if train is None:
        keys = list(dfs.keys()); train = dfs[keys[1]].copy() if len(keys)>1 else dfs[keys[0]].copy()
    if test is None:
        keys = list(dfs.keys()); test = dfs[keys[-1]].copy()
    train.columns = [c.strip().lower() for c in train.columns]
    test.columns  = [c.strip().lower() for c in test.columns]
    return train, test
