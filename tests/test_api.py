from fastapi.testclient import TestClient

from api import app, index

client = TestClient(app)


def test_response_quotes_the_cited_passage():
    result = client.post("/ask", json={"question": "How do I rotate a webhook signing secret?"})
    assert result.status_code == 200
    answer = result.json()
    citation = answer["citations"][0]["reference"]
    assert citation == "handbook/integrations.md#rotate-a-webhook-signing-secret"
    assert answer["answer"] == next(
        item.text for item in index.passages if item.reference == citation
    )


def test_unsupported_question_abstains():
    result = client.post("/ask", json={"question": "What is the recipe for mushroom risotto?"})
    assert result.json() == {"status": "insufficient_evidence", "answer": None, "citations": []}


def test_input_validation_and_health():
    assert client.post("/ask", json={"question": "   "}).status_code == 422
    assert client.get("/health").json()["sections"] == 15


def test_related_topic_without_requested_detail_abstains():
    response = client.post(
        "/ask", json={"question": "What encryption algorithm protects export files?"}
    )
    assert response.json()["status"] == "insufficient_evidence"
