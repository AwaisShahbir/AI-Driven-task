import app


def test_reset_route_returns_a_token():
    response = app.app.test_client().get("/reset")
    assert response.status_code == 200
    assert len(response.json["token"]) == 16
