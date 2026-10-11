from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class SignUpRequest(BaseModel):
    email: EmailStr = Field(
        ..., example="user@example.com", description="User's email address"
    )
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not any(char.isupper() for char in value):
            raise ValueError("Password must contain an uppercase letter")

        if "@" not in value:
            raise ValueError("Password must have @")

        return value

    full_name: str = Field(..., example="John Doe", description="User's full name")
    # role: str = Field(..., example="user", description="User's role in the system")
    terms_of_service: bool = Field(
        ..., example=True, description="User's agreement to the terms of service"
    )


class SignInRequest(BaseModel):
    email: EmailStr = Field(
        ..., example="example@example.com", description="User's email address"
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        example="Strongpassword@123",
        description="User's password",
    )


class SignUpResponse(BaseModel):
    id: int
    email: EmailStr


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    access_token: str = Field(
        ...,
        example="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
        description="JWT access token",
    )
    refresh_token: str = Field(
        ...,
        example="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
        description="JWT refresh token",
    )
    token_type: str = Field(..., example="bearer", description="Type of the token")


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    username: str
    name: str
    role: str

class ForgetPasswordRequest(BaseModel):
    email: EmailStr = Field(
        ..., example="example@example.com", description="User's email address"
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        example="Strongpassword@123",
        description="User's password",
    )
    confirm_password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        example="Strongpassword@123",
        description="User's confirm password",
    )
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        example="Strongpassword@123",
        description="User's new password",
    )


class TokenResponse(BaseModel):
    access_token: str = Field(
        ...,
        example="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
        description="JWT access token",
    )
    refresh_token: str = Field(
        ...,
        example="dGhpcyBpcyBhIHJlZnJlc2ggdG9rZW4gZXhhbXBsZQ==",
        description="JWT refresh token",
    )
    token_type: str = Field(..., example="bearer", description="Type of the token")


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(
        ...,
        example="dGhpcyBpcyBhIHJlZnJlc2ggdG9rZW4gZXhhbXBsZQ==",
        description="JWT refresh token",
    )


class RefreshTokenResponse(BaseModel):
    access_token: str = Field(
        ...,
        example="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
        description="JWT access token",
    )
    token_type: str = Field(..., example="bearer", description="Type of the token")


class LogoutRequest(BaseModel):
    refresh_token: str = Field(
        ...,
        example="dGhpcyBpcyBhIHJlZnJlc2ggdG9rZW4gZXhhbXBsZQ==",
        description="JWT refresh token",
    )


class SuccessResponse(BaseModel):
    message: str = Field(
        ...,
        example="Operation completed successfully",
        description="A message indicating the success of the operation",
    )

class ErrorResponse(BaseModel):
    error: str = Field(
        ...,
        example="An error occurred while processing your request",
        description="A message indicating the error that occurred",
    )
