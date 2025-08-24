from sqlalchemy import Column, Integer, String, Date
from .db import Base

class DiarioOficial(Base):
    __tablename__ = "diarios"

    id = Column(Integer, primary_key=True, index=True)
    competencia = Column(String, index=True)  # formato AAAA-MM
    data_publicacao = Column(Date)
    url = Column(String, unique=True, nullable=False)

    def __repr__(self):
        return f"<DiarioOficial(id={self.id}, competencia='{self.competencia}', data_publicacao={self.data_publicacao}, url='{self.url}')>"
