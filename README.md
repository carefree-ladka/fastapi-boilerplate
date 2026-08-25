# FastAPI Boilerplate

A reusable, production-shaped FastAPI starter. Clone it, rename it, build on it.

**Stack:** FastAPI · SQLAlchemy 2.0 · Alembic · PostgreSQL (psycopg 3) · Pydantic v2 · pytest · ruff

---

## Quickstart

```bash
# 1. Dependencies (creates .venv and installs the project in editable mode)
make install
source .venv/bin/activate

# 2. Environment
cp .env.example .env          # then edit SECRET_KEY at minimum

# 3. Database
make db-up                    # starts PostgreSQL 17 in Docker
make upgrade                  # applies migrations

# 4. Run
make dev                      # uvicorn app.main:app --reload
```

Then open:

| URL | What |
| --- | --- |
| http://localhost:8000/docs | Swagger UI |
| http://localhost:8000/redoc | ReDoc |
| http://localhost:8000/health | Liveness probe |
| http://localhost:8000/health/db | Readiness probe (checks the database) |
| http://localhost:8000/api/v1/users | Example CRUD resource |

If you'd rather not use `make`:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
docker compose up -d          # or: docker-compose up -d
alembic upgrade head
uvicorn app.main:app --reload
```

---

## Project structure

```
app/
├── api/
│   ├── deps.py          # shared dependencies (DbSession, Pagination, services)
│   └── v1/
│       ├── router.py    # aggregates every v1 router
│       ├── health.py    # liveness + readiness
│       └── users.py     # example resource
├── core/
│   ├── config.py        # Settings from .env via pydantic-settings
│   ├── database.py      # engine, SessionLocal, Base, get_db
│   ├── exceptions.py    # AppError hierarchy (no HTTP imports)
│   └── security.py      # password hashing + JWT helpers
├── models/              # SQLAlchemy models
├── schemas/             # Pydantic request/response models
├── repositories/        # database queries only
├── services/            # business logic and validation
├── utils/response.py    # success() / error() envelope helpers
└── main.py              # app factory, middleware, exception handlers

alembic/                 # migration environment + versions/
tests/                   # pytest suite (runs on in-memory SQLite)
```

### Why the layers

| Layer | Responsibility | Must not |
| --- | --- | --- |
| `api/` | Parse and validate input, call a service, shape the response | Contain business rules or queries |
| `services/` | Business rules, orchestration, authorization decisions | Import from `fastapi` |
| `repositories/` | Build and execute queries | Contain business rules |
| `models/` | Table definitions | Know about HTTP or Pydantic |
| `schemas/` | The API contract | Touch the database |

A request flows one way: **route → service → repository → database**. Each layer only
knows about the one beneath it, which is what makes the pieces testable in isolation.

---

## Response format

Every response uses the same envelope, successes and failures alike.

Success (`response_model=ApiResponse[UserResponse]`):

```json
{
  "success": true,
  "message": "User created",
  "data": { "id": 1, "name": "Pawan", "email": "pawan@example.com" }
}
```

Failure (produced by the handlers in `app/main.py`):

```json
{ "success": false, "message": "User 42 not found" }
```

Validation failure, with per-field detail:

```json
{
  "success": false,
  "message": "Validation failed",
  "errors": [{ "field": "email", "message": "value is not a valid email address" }]
}
```

Services raise `AppError` subclasses (`NotFoundError`, `ConflictError`, `ForbiddenError`, …)
rather than `HTTPException`. `app/main.py` maps them to status codes. That keeps the
business layer reusable from a CLI job or worker, not just a request.

---

## Adding a new resource

Say you're adding `Product`. Touch six files, in this order:

1. `app/models/product.py` — the table
2. `app/models/__init__.py` — **import it here**, or Alembic autogenerate will miss it
3. `app/schemas/product.py` — `ProductCreate`, `ProductUpdate`, `ProductResponse`
4. `app/repositories/product_repository.py` — subclass `BaseRepository[Product]`, set `model`
5. `app/services/product_service.py` — the rules
6. `app/api/v1/products.py` — the routes, then register in `app/api/v1/router.py`

Then generate the migration:

```bash
make migrate m="add products table"
make upgrade
```

`BaseRepository` already provides `get_by_id`, `get_all`, `count`, `create`, `update`,
and `delete`, so a new repository is often three lines.

---

## Migrations

```bash
make migrate m="add products table"   # alembic revision --autogenerate
make upgrade                          # alembic upgrade head
make downgrade                        # alembic downgrade -1
```

Notes:

- `alembic/env.py` reads the URL from `settings.DATABASE_URL`, so `alembic.ini` holds
  no credentials.
- `compare_type` and `compare_server_default` are on, so column type and default drift
  is detected rather than silently ignored.
- Newly generated migrations are auto-fixed and formatted by ruff via Alembic's
  `post_write_hooks`. Comment out `hooks` in `alembic.ini` to disable.
- **Always read the generated migration before applying it.** Autogenerate is a good
  first draft, not a final answer.

---

## Testing

```bash
make test        # pytest -q
```

The suite runs against in-memory SQLite and sets its own environment defaults in
`tests/conftest.py`, so it needs neither Docker nor a `.env` file. The `client` fixture
overrides `get_db` through `app.dependency_overrides` and each test gets a fresh schema.

---

## Configuration

All settings come from the environment (or `.env`). See `.env.example` for the full list.

| Variable | Purpose |
| --- | --- |
| `APP_NAME`, `APP_ENV`, `DEBUG` | Identity and verbosity. `DEBUG` also controls SQL echo and whether 500s expose the exception message |
| `API_V1_PREFIX` | Where the versioned router mounts (default `/api/v1`) |
| `DATABASE_URL` | Full SQLAlchemy URL. Use the `postgresql+psycopg://` scheme (psycopg 3) |
| `POSTGRES_*`, `POSTGRES_PORT` | Read by `docker-compose.yml`. Bump `POSTGRES_PORT` if 5432 is taken locally, and keep `DATABASE_URL` in sync |
| `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT signing |
| `CORS_ORIGINS` | Comma-separated origins. Empty disables the CORS middleware |

---

## Adding authentication

`app/core/security.py` is ready and unwired. It gives you `hash_password`,
`verify_password`, `create_access_token`, and `decode_token`. To turn it on:

1. Add `hashed_password` and `is_active` to the `User` model, plus a migration
2. Hash on create in `UserService`, and keep the hash out of `UserResponse`
3. Add `/auth/login` returning `create_access_token(user.id)`
4. Add a `get_current_user` dependency in `app/api/deps.py` built on
   `OAuth2PasswordBearer` + `decode_token`
5. Protect routes with `current_user: CurrentUser`

Password hashing uses `bcrypt` directly rather than `passlib`: passlib has been
unmaintained since 2020 and its bcrypt backend breaks against bcrypt >= 4.1.

---

## Using this as a template

On GitHub: **Settings → General → Template repository**, then "Use this template" for
each new project. After cloning, rename the project in `pyproject.toml`, set a fresh
`SECRET_KEY`, and delete the `users` example if you don't need it.

`.env` is gitignored. `.env.example` is the file that ships.

---

## Reference

```bash
make install    # venv + dependencies
make dev        # run with auto-reload
make db-up      # start PostgreSQL
make db-down    # stop PostgreSQL
make migrate m="msg"
make upgrade
make downgrade
make test
make lint       # ruff check
make format     # ruff format + fix
```
