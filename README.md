# Runbook RAG

A local support Q&A API that retrieves the best matching section of a fictional product handbook and returns its text with a citation. It uses an extractive answer layer so the response can be checked directly against the handbook. No external service is required.

## Retrieval benchmark

The bundled benchmark contains 19 answerable and 8 unsupported questions, including short misspelled queries and unsupported requests that overlap existing topics.

| Metric | Result |
|---|---:|
| Word-only top-1 recall | 78.95% |
| Word + character top-1 recall | 100% |
| Correct citation or abstention | 26 / 27 |
| Unsupported questions correctly abstained on | 7 / 8 |

[Benchmark questions](examples/questions.json) · [Metrics and observed failure](examples/evaluation.json)

## Design

The index uses word one- and two-grams for contextual matches and character three- to five-grams for spelling variation. It combines their cosine scores, then applies a similarity threshold and a fuzzy query-term coverage check. When eligible, the API returns the winning passage verbatim and links to its Markdown section.

The included failure is a question about an API that receives a citation about a manual workflow. Shared terminology can pass the evidence rule when the requested detail is absent. The score measures retrieval similarity and has no probabilistic interpretation.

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

The [GitHub Actions template](ci/checks.yml) runs Ruff, pytest, and the demo on Python 3.14. GitHub activates it when it is committed at `.github/workflows/checks.yml`.
