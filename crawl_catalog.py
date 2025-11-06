import time, pandas as pd, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "https://www.shl.com/solutions/products/product-catalog/"

def is_individual_test(card_text: str) -> bool:
    t = (card_text or "").lower()
    return "pre-packaged job solution" not in t and "pre-packaged job solution" not in t

def crawl():
    r = requests.get(BASE, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    cards = soup.select("a")  # robust fallback
    rows = []
    for a in cards:
        name = (a.get_text() or "").strip()
        href = a.get("href") or ""
        if not href or not name: continue
        url = urljoin(BASE, href)
        if not url.startswith("https://www.shl.com/"): continue
        if not is_individual_test(name): continue
        rows.append({"name": name, "url": url})
    # de-duplicate
    df = pd.DataFrame(rows).drop_duplicates("url")
    # optional: follow each URL for description/type
    descs, types = [], []
    for u in df["url"]:
        try:
            t = requests.get(u, timeout=20); t.raise_for_status()
            s = BeautifulSoup(t.text, "html.parser")
            d = s.find("meta", {"name":"description"})
            desc = d["content"] if d and d.get("content") else ""
            page_text = s.get_text(" ").lower()
            # heuristic Test Type extraction
            ttype = "K" if any(k in page_text for k in ["skill","knowledge","coding","technical"]) else ("P" if "personality" in page_text or "behavior" in page_text else "")
        except Exception:
            desc, ttype = "", ""
        descs.append(desc); types.append(ttype); time.sleep(0.5)
    df["description"] = descs; df["test type"] = types
    df.to_parquet("data/catalog.parquet", index=False)
    print("Saved data/catalog.parquet", len(df))

if __name__ == "__main__":
    crawl()
