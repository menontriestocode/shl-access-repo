from fastapi import FastAPI, Query
from pydantic import BaseModel
import pandas as pd
from app.data import load_excel_catalog
from app.model import RecoIndex

# Load once
CAT_PATH = "data/Gen_AI Dataset.xlsx"
catalog, NAME_COL, URL_COL, TTYPE_COL = load_excel_catalog(CAT_PATH)
INDEX = RecoIndex(catalog, NAME_COL, URL_COL, TTYPE_COL)

app = FastAPI(title="SHL Assessment Recommendation API")

class RecoItem(BaseModel):
    assessment_name: str
    assessment_url: str
    score: float

class RecoResponse(BaseModel):
    query: str
    recommendations: list[RecoItem]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/recommend", response_model=RecoResponse)
def recommend(q: str = Query(..., description="Natural language query or JD text"), top_k: int = 10, balanced: bool = True):
    k = max(1, min(10, top_k))
    res = INDEX.balanced_topk(q, k=k, enforce_balance=balanced)
    items = [
        {"assessment_name": r[NAME_COL], "assessment_url": r[URL_COL], "score": float(r["score"])}
        for _, r in res.iterrows()
    ]
    return {"query": q, "recommendations": items}
