def test_health_endpoint_returns_service_state(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["service"] == "INTENSITY CLIPPER"
