from pydantic import BaseModel
from datetime import date

class DiarioBase(BaseModel):
    competencia: str
    data_publicacao: date
    url: str

class DiarioCreate(DiarioBase):
    pass

class Diario(DiarioBase):
    id: int

    class Config:
        from_attributes = True
