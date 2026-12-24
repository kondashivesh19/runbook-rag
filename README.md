# Runbook RAG

[![Checks](https://github.com/kondashivesh19/runbook-rag/actions/workflows/checks.yml/badge.svg)](https://github.com/kondashivesh19/runbook-rag/actions/workflows/checks.yml)

**Start here:** [evaluation results](examples/evaluation.json). Check citation quality, abstentions, and the documented false answer. The API returns an exact handbook excerpt with a citation.

## Overview

A local handbook Q&A service that returns the best supporting passage with a Markdown citation. It combines word and character retrieval, checks whether the query is supported, and abstains on weak matches. The API runs against the included fictional handbook with no external service.

## Architecture

```mermaid
flowchart LR
    A[Markdown handbook] --> B[Index sections by word and character features]
    C[POST /ask] --> D[Rank sections by blended similarity]
    B --> D
    D --> E{Similarity and term coverage}
    E -->|Pass| F[Return exact passage and citation]
    E -->|Fail| G[Return insufficient evidence]
```

The index uses word one- and two-grams for contextual matches and character three- to five-grams for spelling variation. It combines their cosine scores, then applies a similarity threshold and a fuzzy query-term coverage check. When eligible, the API returns the winning passage verbatim and links to its Markdown section.

The included failure is a question about an API that receives a citation about a manual workflow. Shared terminology can pass the evidence rule when the requested detail is absent. The score measures retrieval similarity and has no probabilistic interpretation.

## Results

The bundled benchmark contains 19 answerable and 8 unsupported questions, including short misspelled queries and unsupported requests that overlap existing topics.

| Metric | Result |
|---|---:|
| Word-only top-1 recall | 78.95% |
| Word + character top-1 recall | 100% |
| Correct citation or abstention | 26 / 27 |
| Unsupported questions correctly abstained on | 7 / 8 |

[Benchmark questions](examples/questions.json) · [Metrics and observed failure](examples/evaluation.json)

## Use and impact

A support team can use the service to look up procedures and open the cited section for verification. Character matching recovered **four typo-heavy questions** that the word-only index missed at rank one. The benchmark also records false answers on unsupported requests so coverage can be compared with answer quality.

The handbook has 15 fictional sections. One question about an API surfaced a manual procedure, illustrating where lexical evidence can be too permissive.

## Run the API

```bash
python --version  # Python 3.14
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
python evaluate.py

python -m uvicorn api:app --port 8000
```

```bash
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"How do I rotate a webhook signing secret?"}'
```

Open [the local interactive API reference](http://127.0.0.1:8000/docs) to try requests from a browser. To run it in a container, use `docker build -t runbook-rag .` and `docker run --rm -p 127.0.0.1:8000:8000 runbook-rag`. Add Markdown documents under `handbook/` with `##` section headings, then restart the service to refresh the index.

## Continuous integration

[GitHub Actions](https://github.com/kondashivesh19/runbook-rag/actions/workflows/checks.yml) installs dependencies, checks formatting and lint, runs the test suite, executes the demo, and uploads the resulting artifacts.
