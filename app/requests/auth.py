from pydantic import BaseModel, Field, EmailStr, field_validator
from app.helpers.validator import validate_password

class RegisterRequest(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=100)
    last_name: str | None = Field(None, min_length=2, max_length=100)
    phone: str = Field(..., pattern=r'^\d{9,15}$')
    email: EmailStr = Field(...)
    password: str = Field(..., min_length=8, max_length=72)

    @field_validator('password')
    @classmethod
    def validate_password_field(cls, value):
        return validate_password(value)

class LoginRequest(BaseModel):
    email: EmailStr = Field(...)
    password: str = Field(...)