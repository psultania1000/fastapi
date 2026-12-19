# FastAPI Blog

A small blog with server-rendered pages and a JSON API for users and posts.

Built with FastAPI, SQLAlchemy 2, Pydantic, Jinja2 and SQLite.

## Run it

You need [uv](https://docs.astral.sh/uv/). From the project folder:

```bash
uv sync
uv run fastapi-blog
```

- Blog: http://127.0.0.1:8000
- Interactive API docs: http://127.0.0.1:8000/docs

To reload on code changes, use `uv run uvicorn fastapi_blog:app --reload` instead.

## API

| Method | Path | What it does |
| --- | --- | --- |
| POST | `/api/users` | Create a user |
| GET | `/api/users/{user_id}` | Get a user |
| PATCH | `/api/users/{user_id}` | Update some of a user's fields |
| DELETE | `/api/users/{user_id}` | Delete a user and their posts |
| GET | `/api/users/{user_id}/posts` | List a user's posts |
| GET | `/api/posts` | List all posts |
| POST | `/api/posts` | Create a post |
| GET | `/api/posts/{post_id}` | Get a post |
| PUT | `/api/posts/{post_id}` | Replace a post |
| PATCH | `/api/posts/{post_id}` | Update some of a post's fields |
| DELETE | `/api/posts/{post_id}` | Delete a post |

## Test it

```bash
uv run pytest
```

Tests use an in-memory database, so they don't change `blog.db`.

## Not done yet

There is no login. Anyone who can reach the API can edit or delete anything, so run it locally only.
