from fastapi.testclient import TestClient


def test_create_project(client: TestClient, auth_headers: dict):
    resp = client.post(
        "/projects",
        json={"title": "Test Song", "genre": "trap", "bpm": 142},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Test Song"
    assert data["bpm"] == 142


def test_list_projects(client: TestClient, auth_headers: dict):
    client.post("/projects", json={"title": "Song A"}, headers=auth_headers)
    client.post("/projects", json={"title": "Song B"}, headers=auth_headers)
    resp = client.get("/projects", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 2


def test_get_project(client: TestClient, auth_headers: dict):
    create = client.post("/projects", json={"title": "My Project"}, headers=auth_headers)
    project_id = create.json()["id"]
    resp = client.get(f"/projects/{project_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["title"] == "My Project"


def test_update_project(client: TestClient, auth_headers: dict):
    create = client.post("/projects", json={"title": "Old Title"}, headers=auth_headers)
    project_id = create.json()["id"]
    resp = client.patch(f"/projects/{project_id}", json={"title": "New Title"}, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["title"] == "New Title"


def test_delete_project(client: TestClient, auth_headers: dict):
    create = client.post("/projects", json={"title": "To Delete"}, headers=auth_headers)
    project_id = create.json()["id"]
    resp = client.delete(f"/projects/{project_id}", headers=auth_headers)
    assert resp.status_code == 200
    resp = client.get(f"/projects/{project_id}", headers=auth_headers)
    assert resp.status_code == 404
