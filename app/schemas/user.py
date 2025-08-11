from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    name: str = Field(min_length=1)
    phone: str = Field(min_length=6)

class UserOut(UserCreate):
    id: int
    class Config:
        orm_mode = True