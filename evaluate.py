import csv, sys
from rag import load, search, answer

chunks = load(sys.argv[1])
rows = list(csv.DictReader(open("questions.csv", encoding="utf-8")))
out = []
for method in ("tfidf", "bm25"):
    for r in rows:
        text, hits, secs = answer(chunks, r["question"], method)
        pages = [h["page"] for h in hits]
        gold = r["gold_page"].strip()
        out.append({**r, "method": method, "answer": text, "pages": pages,
                    "retrieval_hit": int(int(gold) in pages) if gold else "",
                    "seconds": round(secs, 1), "score_0_or_1": ""})
        print(method, r["id"], round(secs, 1), "s")
with open("results.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
for m in ("tfidf", "bm25"):
    s = [o for o in out if o["method"] == m]
    h = [o["retrieval_hit"] for o in s if o["retrieval_hit"] != ""]
    print(m, "avg seconds:", round(sum(o["seconds"] for o in s)/len(s), 1),
          "retrieval hit rate:", f"{sum(h)}/{len(h)}" if h else "fill gold_page first")
