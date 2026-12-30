**English** | [简体中文](./README_zh.md) · [PostTrainLab](../README.md)

# Retrieval-Augmented Generation for Financial Reports

Evaluate retrieval independently or use the [serving gateway](../serving/README.md) to expose report QA and the customer support model through one endpoint.

Analysts can ask questions in natural language. The system searches hundreds of research reports and policy PDFs, reranks the evidence and generates answers with **source documents and page numbers**.

Plain-text chunking loses context when reports contain multiple columns, dense tables, repeated headers and footers, or similar passages from different years.

## Directory layout

```
rag/
├── src/finrag/
│   ├── pdf_parser.py     # Compare NaiveParser with LayoutParser, which converts tables to Markdown, detects column gaps, strips headers and footers and merges paragraphs
│   ├── chunker.py        # Split at sentence boundaries with overlap and heading prefixes. Keep tables separate and repeat headers across row groups for long tables.
│   ├── bm25.py           # jieba, a finance dictionary and rank_bm25
│   ├── dense.py          # Cached BGE embeddings with query instructions and FAISS Flat/IVF/HNSW indexes
│   ├── retriever.py      # Hybrid retrieval with reciprocal rank fusion (RRF) or weighted scores
│   ├── query_rewrite.py  # Expand synonyms such as NIM to net interest margin, normalize dates such as Q3 '25 to Q3 2025 and optionally rewrite with an LLM
│   ├── reranker.py       # bge-reranker-v2-m3 / base Cross-Encoder
│   ├── generator.py      # Ground prompts in evidence, check year, quarter, entity and metric constraints, then verify citations
│   ├── pipeline.py       # Rewrite, retrieve 20 candidates, rerank to five, check whether to abstain, generate and validate
│   └── evaluation.py     # Evidence-level Recall@k and MRR, answer and citation accuracy, abstention and false refusal rates
├── scripts/
│   ├── 00_make_demo_corpus.py  # Build a reproducible corpus of 110 fictional reports (315 pages) and 114 evaluation questions
│   ├── 01_parse_pdfs.py        # Compare both parsers by how much evidence survives parsing
│   ├── 02_exp_chunking.py      # Vary parser, chunk size (256/512/1024), overlap (50/100) and table protection
│   ├── 03_exp_retrieval.py     # Compare dense, BM25, RRF and weighted fusion, query rewriting and heading prefixes
│   ├── 04_exp_faiss_index.py   # Compare Flat, IVF and HNSW recall, latency, build time and memory on 200,000 vectors
│   ├── 05_exp_rerank.py        # Compare results before and after reranking and sweep abstention thresholds
│   ├── 06_eval_e2e.py          # Evaluate answer and citation accuracy, abstentions, latency by stage and error categories
│   └── 07_build_eval_set.py    # Build an evaluation set from real reports with LLM questions and human review
├── app/streamlit_app.py  # Show the question, evidence, reranking scores, answer and page citations
├── app/api.py            # FastAPI retrieval service called by the serving gateway
└── configs/default.yaml
```

## Quick start

Run these commands from `rag/`. For the final two commands, use separate terminals if you want both services running at once.

```bash
pip install -r requirements.txt
# Download models with ModelScope
modelscope download --model BAAI/bge-large-zh-v1.5 --local_dir models/bge-large-zh-v1.5
modelscope download --model BAAI/bge-reranker-v2-m3 --local_dir models/bge-reranker-v2-m3
export EMB_MODEL=models/bge-large-zh-v1.5 RERANK_MODEL=models/bge-reranker-v2-m3
# Smaller CPU demo models: BAAI/bge-small-zh-v1.5 and BAAI/bge-reranker-base

python scripts/00_make_demo_corpus.py          # Demo corpus and questions. For real reports, place PDFs in data/pdfs/ and use script 07.
python scripts/01_parse_pdfs.py
python scripts/02_exp_chunking.py
python scripts/03_exp_retrieval.py
python scripts/04_exp_faiss_index.py --scale 200000
python scripts/05_exp_rerank.py
# End-to-end evaluation requires the vLLM endpoint from the serving module
LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=cs-model python scripts/06_eval_e2e.py --backend openai
# Streamlit demo and retrieval API
streamlit run app/streamlit_app.py
uvicorn app.api:app --port 8100
```

If macOS reports a segmentation fault with `OMP: Error #179`, try `export KMP_DUPLICATE_LIB_OK=TRUE`. The code already sets this by default and limits FAISS to one thread.

## Evaluation

- A retrieval hit requires both the correct document ID and the expected evidence string (for example, `24.8`) in the same chunk. Comparison questions require both pieces of evidence.
- The test set covers facts, year disambiguation across the same company’s 2023–2025 quarterly reports, paraphrases, tables, comparisons, summaries, policy questions and unanswerable questions.
- See `results/*.md` for experiment reports.
