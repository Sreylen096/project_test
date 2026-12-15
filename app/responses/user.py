from pydantic import BaseModel

class UserResponse(BaseModel):
    id: str
    first_name: str
    last_name: str | None
    phone: str
    email: str
