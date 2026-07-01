"""Authentication-related Pydantic schemas."""

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    """Registration payload."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=255)


class UserLogin(BaseModel):
    """Login payload."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class GoogleAuthRequest(BaseModel):
    """Google Sign-In ID token from the client."""

    id_token: str = Field(min_length=10)


class VerifyEmailRequest(BaseModel):
    """Email verification token payload."""

    token: str = Field(min_length=10)


class TokenResponse(BaseModel):
    """JWT token pair returned after auth."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    """Refresh token rotation payload."""

    refresh_token: str


class ChangePasswordRequest(BaseModel):
    """Password change payload."""

    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class MessageResponse(BaseModel):
    """Simple message response."""

    message: str
