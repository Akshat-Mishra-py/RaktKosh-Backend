# RaktKosh Backend

FastAPI backend for RaktKosh.

## Requirements

- Windows 10 or later
- Python 3.11 or later
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
    ```bash
    pip install uv
    ```

## Local setup

1. Open PowerShell and change to the project directory:
   ```bash
   git clone "https://github.com/Akshat-Mishra-py/RaktKosh-Backend.git"
   ```

2. Install the locked dependencies:

   ```bash
   uv sync
   ```

3. Create a local `.env` file in the project root:

   ```dotenv
   JWT_SECRET_KEY=<replace-with-a-long-random-secret>
   JWT_ALGORITHM=<replace-with-supported-algorithm>
   JWT_TTL=30
   ```

   - `JWT_SECRET_KEY` is required for signing and verifying JWTs.

   - `JWT_TTL` is the token lifetime in minutes.

4. Start the development server:

   ```powershell
   uv run fastapi dev
   ```

   The API is available at `http://127.0.0.1:8000`.

   Interactive API documentation is available at:

   - Swagger UI: `http://127.0.0.1:8000/docs` (For testing endpoints)
   - ReDoc: `http://127.0.0.1:8000/redoc`

## Authentication

The login endpoint is `POST /auth/login`. For local development, submit a
username and password through the Swagger UI or use form data:

```powershell
$body = @{
    username = "test-user"
    password = "test-password"
}

Invoke-RestMethod `
    -Method Post `
    -Uri "http://127.0.0.1:8000/auth/login" `
    -ContentType "application/x-www-form-urlencoded" `
    -Body $body
```

The response contains a JWT and the login route also sets an HTTP-only
`jwt_token` cookie. The current database-backed credential check is a
development placeholder and must be replaced before production use.

## Useful commands

Run the API with FastAPI's CLI:

```powershell
uv run fastapi dev
```

Add a dependency and update the lock file:

```powershell
uv add <package-name>
```