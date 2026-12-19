import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from fastapi_blog import app
from fastapi_blog.database import Base, get_db


@pytest.fixture
def client():
    """A client backed by a fresh in-memory database, so blog.db is never touched."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine)

    def override_get_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def user(client):
    response = client.post(
        "/api/users", json={"username": "alice", "email": "alice@example.com"}
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def post(client, user):
    response = client.post(
        "/api/posts",
        json={"title": "Hello", "content": "First post", "user_id": user["id"]},
    )
    assert response.status_code == 201
    return response.json()


def test_duplicate_user_is_rejected(client, user):
    same_name = {"username": "alice", "email": "other@example.com"}
    same_email = {"username": "other", "email": "alice@example.com"}
    assert client.post("/api/users", json=same_name).status_code == 400
    assert client.post("/api/users", json=same_email).status_code == 400


def test_update_user(client, user):
    response = client.patch(f"/api/users/{user['id']}", json={"username": "alicia"})
    assert response.status_code == 200
    assert response.json()["username"] == "alicia"
    assert response.json()["email"] == "alice@example.com"


def test_update_user_to_taken_username(client, user):
    client.post("/api/users", json={"username": "bob", "email": "bob@example.com"})
    response = client.patch(f"/api/users/{user['id']}", json={"username": "bob"})
    assert response.status_code == 400
    assert response.json() == {"detail": "Username already exists"}


def test_delete_user_also_deletes_posts(client, user, post):
    assert client.delete(f"/api/users/{user['id']}").status_code == 204
    assert client.get(f"/api/users/{user['id']}").status_code == 404
    assert client.get(f"/api/posts/{post['id']}").status_code == 404


def test_read_posts(client, user, post):
    assert post["date_posted"]
    assert post["author"]["username"] == "alice"
    assert client.get("/api/posts").json() == [post]
    assert client.get(f"/api/posts/{post['id']}").json() == post
    assert client.get(f"/api/users/{user['id']}/posts").json() == [post]


def test_create_post_for_missing_user(client):
    response = client.post(
        "/api/posts", json={"title": "Hi", "content": "x", "user_id": 99}
    )
    assert response.status_code == 404


def test_replace_post(client, user, post):
    response = client.put(
        f"/api/posts/{post['id']}",
        json={"title": "New", "content": "Changed", "user_id": user["id"]},
    )
    assert response.status_code == 200
    assert response.json()["title"] == "New"
    assert response.json()["content"] == "Changed"


def test_partial_post_update_keeps_other_fields(client, post):
    response = client.patch(
        f"/api/posts/{post['id']}", json={"title": None, "content": "Edited"}
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Hello"
    assert response.json()["content"] == "Edited"


def test_delete_post(client, post):
    assert client.delete(f"/api/posts/{post['id']}").status_code == 204
    assert client.get(f"/api/posts/{post['id']}").status_code == 404


def test_pages_render(client, user, post):
    for url in ("/", "/posts", f"/posts/{post['id']}", f"/users/{user['id']}/posts"):
        response = client.get(url)
        assert response.status_code == 200
        assert "Hello" in response.text


def test_errors_are_json_for_api_and_html_for_pages(client):
    assert client.get("/api/posts/99").json() == {"detail": "Post not found"}
    page = client.get("/posts/99")
    assert page.status_code == 404
    assert "text/html" in page.headers["content-type"]
