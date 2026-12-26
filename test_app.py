from unittest.mock import patch

from fastapi.testclient import TestClient

from app import app


def test_chat_only_sends_masked_phone_to_fake_ai():
    with TestClient(app) as client, patch("app.fake_ai", return_value="OK") as fake_ai:
        response = client.post("/chat", json={"message": "Call me at 9876543210"})

    assert response.status_code == 200
    fake_ai.assert_called_once_with("Call me at [PHONE_1]")
    assert response.json() == {"masked_text": "Call me at [PHONE_1]", "reply": "OK"}
