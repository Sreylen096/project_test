from pydantic import BaseModel, Field

class ContactResponse(BaseModel):
    id: str
    first_name: str
    last_name: str | None
    nick_name: str | None
    phone: str
    email: str
    facebook_url: str | None
    avatar: str | None 