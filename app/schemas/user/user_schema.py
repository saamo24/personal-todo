from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=256)
    first_name: str = Field(default=None, max_length=50)
    last_name: str = Field(default=None, max_length=50)
    password: str = Field(min_length=6)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserRead(BaseModel):
    id: int
    first_name: str
    last_name: str

    model_config = {"from_attributes": True}
