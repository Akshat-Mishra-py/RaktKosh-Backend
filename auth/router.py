"""Authentication routes and JWT helpers.

This module provides password and bearer/cookie authentication support for the
FastAPI application. Login credentials are currently checked by
``check_in_db``; replacing that function allows an application database or
identity provider to be used without changing the route interface.
"""

from fastapi import APIRouter, Cookie, Depends, Form, HTTPException, Response, status
from pydantic import SecretStr, EmailStr
from fastapi.security import OAuth2PasswordBearer
from .schemas import User, JWTSetting, LoginResponse
from typing import Annotated
import jwt
from datetime import datetime, timedelta, timezone


router = APIRouter(prefix="/auth", tags=["auth"])
settings = JWTSetting()

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def check_in_db(
    username: str | None = None,
    email: str | None = None,
    password: SecretStr | None = None,
) -> User | None:
    """Create a user record for a supplied username.

    Args:
        username: Username submitted during login.
        password: Password submitted during login. It is not currently validated
            by this placeholder implementation.

    Returns:
        A ``User`` with the supplied username, or ``None`` when no username was
        supplied.

    Note:
        Replace this function with real credential verification before using the
        application outside development.
    """
    if (username or email) is None:
        return None
    return User(username=username, email=email)


def get_secret_key() -> str:
    """Get the configured JWT signing secret.

    Raises:
        RuntimeError: If ``JWT_SECRET_KEY`` is not configured.
    """
    if not settings.secret_key:
        raise RuntimeError("JWT_SECRET_KEY must be configured")
    return settings.secret_key


def generate_token(user: User) -> str:
    """Generate a signed JWT for a user.

    Args:
        user: User information to include in the token payload.

    Returns:
        A compact, encoded JWT string.
    """
    payload = {
        "user": user.model_dump(),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=settings.ttl),
    }
    return jwt.encode(payload, get_secret_key(), algorithm=settings.algorithm)


def decode_token(token: str | None) -> User | None:
    """Decode a JWT and return the user it represents.

    Invalid signatures, malformed tokens, missing expiration values, and
    expired tokens are treated as unauthenticated and return ``None``.

    Args:
        token: Encoded JWT string, or ``None``.

    Returns:
        The authenticated ``User``, or ``None`` when the token is unusable.
    """
    if not token:
        return None
    try:
        payload = jwt.decode(
            token,
            key=get_secret_key(),
            algorithms=[settings.algorithm], # type: ignore
        )  
    except jwt.InvalidTokenError:
        return None

    username: str | None = payload.get("user").get("username")  # type: ignore
    email: str | None = payload.get("user").get("email")  # type: ignore
    expiration = payload.get("exp")

    if not expiration:
        return None
    expiration = datetime.fromtimestamp(expiration, timezone.utc)
    if expiration < datetime.now(timezone.utc):
        return None
    return User(username=username, email=email)


async def get_current_user(
    header_token: Annotated[str | None, Depends(oauth2_schema)] = None,
    cookie_token: Annotated[str | None, Cookie(alias="access_token")] = None,
) -> User | None:
    """Resolve the current user from a bearer header or JWT cookie.

    The bearer token takes precedence over the ``jwt_token`` cookie.

    Args:
        header_token: Optional bearer token extracted by OAuth2 password auth.
        cookie_token: Optional token read from the ``jwt_token`` cookie.

    Returns:
        The decoded ``User``, or ``None`` when no valid token is available.
    """
    token = header_token or cookie_token
    if not token:
        return None
    return decode_token(token)


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Log in or continue an existing session",
    description=(
        "Authenticates form credentials or reuses a valid bearer/cookie token "
        "and sets an HTTP-only JWT cookie."
    ),
)
def login(
    response: Response,
    username: Annotated[str | None, Form()] = None,
    email: Annotated[EmailStr|None, Form()] = None,
    password: Annotated[SecretStr | None, Form()] = None,
    user: Annotated[User | None, Depends(get_current_user)] = None,
) -> LoginResponse:
    """Authenticate a user and issue a JWT.

    If a valid current-user token is already available, that user is reused.
    Otherwise, the submitted username and password are checked by
    ``check_in_db``. On success, the returned JWT is also stored in an
    HTTP-only ``jwt_token`` cookie.

    Raises:
        HTTPException: 401 Unauthorized when no valid token or credentials are
            supplied.
    """
    print(username or email)
    if (username or email) and password:
        authorized_user = check_in_db(username, email, password) # Check via username or email
        
    else:
        authorized_user = user
        
    if authorized_user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid username or password",
                )
    token = generate_token(authorized_user)
    response.set_cookie("access_token", token, httponly=True)
    return LoginResponse(
        user=authorized_user,
        access_token=token,
        token_type="bearer",
    )