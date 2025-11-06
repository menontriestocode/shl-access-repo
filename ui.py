import streamlit as st
from app.data import load_excel_catalog
from app.model import RecoIndex

st.set_page_config(page_title="SHL Assessment Recommender", layout="wide")
st.title("SHL Assessment Recommendation")

catalog, NAME_COL, URL_COL, TTYPE_COL = load_excel_catalog("data/Gen_AI Dataset.xlsx")
index = RecoIndex(catalog, NAME_COL, URL_COL, TTYPE_COL)

q = st.text_area("Query or Job Description", height=160, placeholder="e.g., Hiring Java developer who can collaborate with stakeholders")
topk = st.slider("Top-K", 5, 10, 10)
balanced = st.toggle("Balance Knowledge (K) and Personality (P)", value=True)

if st.button("Recommend") and q.strip():
    recs = index.balanced_topk(q, k=topk, enforce_balance=balanced)
    st.dataframe(recs.rename(columns={
        NAME_COL:"Assessment Name", URL_COL:"Assessment URL", TTYPE_COL:"Test Type", "score":"Score"
    })[["Assessment Name","Assessment URL"] + ([ "Test Type" ] if TTYPE_COL else []) + ["Score"]])
