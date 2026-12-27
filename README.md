# Local AI Academic Assistant
RAG question answering that runs fully on a CPU laptop. Model: Qwen2.5-0.5B-Instruct (Q4_0, under 4B parameters) via llama.cpp. Every answer shows its source PDF pages.

## Setup (Windows 11)
1. Install Python 3.11 64-bit (tick "Add to PATH").
2. From github.com/ggml-org/llama.cpp/releases download the Windows x64 CPU zip and unzip it to `llama`.
3. Terminal 1 (first run downloads the model, so needs internet):
   `llama\llama-server.exe -hf Qwen/Qwen2.5-0.5B-Instruct-GGUF:Q4_0 -c 2048 --port 8080`
4. Terminal 2, in this folder:
   `py -3.11 -m venv .venv`
   `.venv\Scripts\python -m pip install -r requirements.txt`
   `.venv\Scripts\python -m streamlit run app.py`

## Document
National Education Policy 2020 (download from education.gov.in). Save as `nep.pdf`.

## Evaluation
1. Check each expected answer in `questions.csv` against the PDF and fill `gold_page` (PDF viewer page number).
2. `.venv\Scripts\python evaluate.py nep.pdf`
3. Score answers 0 or 1 in `results.csv`.

Baseline: TF-IDF. Improvement under test: BM25.

## Limits
A very small model can make mistakes or ignore the refusal instruction. Scanned PDFs are not supported (no OCR).

## AI tools used
Claude wrote the initial code, question drafts and templates. (Add any others, and what you changed.)
