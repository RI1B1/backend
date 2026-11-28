"""Format error mengikuti API Reference v1.3 bagian 17: {"detail": {"code", "message"}}."""


def test_not_found_uses_standard_format(client):
    res = client.get("/api/v1/tidak-ada")
    assert res.status_code == 404
    body = res.json()
    assert set(body) == {"detail"}
    assert body["detail"]["code"] == "NOT_FOUND"
    assert "message" in body["detail"]


def test_validation_error_keeps_field_details(client):
    res = client.post("/api/v1/auth/login", json={})
    assert res.status_code == 422
    detail = res.json()["detail"]
    assert detail["code"] == "VALIDATION_ERROR"
    assert isinstance(detail["details"], list) and detail["details"]


def test_unauthorized_uses_standard_format(client):
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401
    assert res.json()["detail"]["code"] == "UNAUTHORIZED"
