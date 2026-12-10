from pydantic import BaseModel, Field, EmailStr, HttpUrl

class CreateContactRequest(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=100)
    last_name: str | None = Field(None, min_length=2, max_length=100)
    nick_name: str | None = Field(None, min_length=2, max_length=100)
    phone: str = Field(..., pattern=r'^\d{9,15}$')
    email: EmailStr = Field(...)
    facebook_url: HttpUrl | None = Field(None)