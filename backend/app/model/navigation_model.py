from pydantic import BaseModel

class Navigation(BaseModel):
    id: int
    description: str
    status: bool