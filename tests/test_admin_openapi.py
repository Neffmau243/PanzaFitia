from fastapi.testclient import TestClient

from app.main import app


def test_admin_paths_are_registered() -> None:
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/api/v1/admin/users" in paths
    assert "post" in paths["/api/v1/admin/users"]
    assert "/api/v1/admin/users/{user_id}" in paths
    assert "get" in paths["/api/v1/admin/users/{user_id}"]
    assert "put" in paths["/api/v1/admin/users/{user_id}"]
    assert "/api/v1/admin/users/{user_id}/profile" in paths
    assert "put" in paths["/api/v1/admin/users/{user_id}/profile"]
    assert "/api/v1/admin/food-logs/{log_id}" in paths
    assert "patch" in paths["/api/v1/admin/food-logs/{log_id}"]


def test_user_feature_paths_are_registered() -> None:
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/api/v1/profile/photo" in paths
    assert "post" in paths["/api/v1/profile/photo"]
    assert "/api/v1/food/{log_id}" in paths
    assert "get" in paths["/api/v1/food/{log_id}"]
    assert "patch" in paths["/api/v1/food/{log_id}"]
    assert "delete" in paths["/api/v1/food/{log_id}"]
    assert "/api/v1/food/{log_id}/feedback" in paths
    assert "post" in paths["/api/v1/food/{log_id}/feedback"]
    assert "/api/v1/food/{log_id}/components" in paths
    assert "get" in paths["/api/v1/food/{log_id}/components"]
    assert "post" in paths["/api/v1/food/{log_id}/components"]
    assert "/api/v1/food/{log_id}/components/{component_id}" in paths
    assert "patch" in paths["/api/v1/food/{log_id}/components/{component_id}"]
    assert "delete" in paths["/api/v1/food/{log_id}/components/{component_id}"]
    assert "/api/v1/recommendations/regenerate" in paths
    assert "post" in paths["/api/v1/recommendations/regenerate"]
    assert "/api/v1/recommendations/history" in paths
    assert "get" in paths["/api/v1/recommendations/history"]
    assert "/api/v1/nutrition/providers" in paths
    assert "get" in paths["/api/v1/nutrition/providers"]
    assert "/api/v1/nutrition/search" in paths
    assert "get" in paths["/api/v1/nutrition/search"]
    assert "/api/v1/nutrition/barcode/{barcode}" in paths
    assert "get" in paths["/api/v1/nutrition/barcode/{barcode}"]
    assert "/api/v1/hydration/logs" in paths
    assert "post" in paths["/api/v1/hydration/logs"]
    assert "/api/v1/hydration/history" in paths
    assert "get" in paths["/api/v1/hydration/history"]
    assert "/api/v1/hydration/summary/today" in paths
    assert "get" in paths["/api/v1/hydration/summary/today"]
    assert "/api/v1/hydration/logs/{log_id}" in paths
    assert "patch" in paths["/api/v1/hydration/logs/{log_id}"]
    assert "delete" in paths["/api/v1/hydration/logs/{log_id}"]
