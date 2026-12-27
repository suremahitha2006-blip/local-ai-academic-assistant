import math, re, time
from collections import Counter
import fitz, requests

STOP = set("a an the is are was of to in on for and or what which how who when does do by be with as at it this that will".split())
def tok(t): return [w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP]

def load(pdf, size=180, overlap=40):
    """Return page-wise chunks. pdf is a path or bytes."""
    doc = fitz.open(stream=pdf, filetype="pdf") if isinstance(pdf, bytes) else fitz.open(pdf)
    chunks = []
    for n, page in enumerate(doc, 1):
        words = page.get_text().split()
        for i in range(0, len(words), size - overlap):
            text = " ".join(words[i:i + size])
            chunks.append({"page": n, "text": text, "tf": Counter(tok(text))})
    return chunks

def search(chunks, q, method="bm25", k=3):
    N = len(chunks)
    df = Counter(w for c in chunks for w in c["tf"])
    avg = sum(sum(c["tf"].values()) for c in chunks) / max(N, 1)
    qt = set(tok(q))
    out = []
    for c in chunks:
        L = sum(c["tf"].values())
        if method == "bm25":
            s = sum(math.log(1 + (N - df[w] + .5) / (df[w] + .5)) * c["tf"][w] * 2.5 /
                    (c["tf"][w] + 1.5 * (.25 + .75 * L / avg)) for w in qt if c["tf"][w])
        else:  # TF-IDF cosine (baseline)
            v = {w: f * math.log((N + 1) / (df[w] + 1)) for w, f in c["tf"].items()}
            norm = math.sqrt(sum(x * x for x in v.values())) or 1
            s = sum(v.get(w, 0) * math.log((N + 1) / (df[w] + 1)) for w in qt) / norm
        out.append((s, c))
    return [c for s, c in sorted(out, key=lambda x: -x[0])[:k] if s > 0]

def answer(chunks, q, method="bm25"):
    t = time.time()
    hits = search(chunks, q, method)
    text = "Not found in the document."
    if hits:
        ctx = "\n\n".join(f"[Page {h['page']}] {h['text']}" for h in hits)
        r = requests.post("http://127.0.0.1:8080/v1/chat/completions", timeout=600, json={
            "temperature": 0, "max_tokens": 150, "messages": [
                {"role": "system", "content": "Answer briefly using only the context. Cite the page. "
                 "If the context does not contain the answer, reply exactly: Not found in the document."},
                {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {q}"}]})
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"].strip()
    return text, hits, time.time() - t
