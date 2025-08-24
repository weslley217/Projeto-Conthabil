from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from . import models, schemas
from .db import SessionLocal, engine, Base

# cria tabelas se não existirem
Base.metadata.create_all(bind=engine)

app = FastAPI(title="DOM Natal API")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/diarios/", response_model=schemas.Diario)
def create_diario(diario: schemas.DiarioCreate, db: Session = Depends(get_db)):
    db_obj = models.DiarioOficial(**diario.dict())
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

@app.get("/diarios/", response_model=list[schemas.Diario])
def list_diarios(competencia: str = None, db: Session = Depends(get_db)):
    query = db.query(models.DiarioOficial)
    if competencia:
        query = query.filter(models.DiarioOficial.competencia == competencia)
    return query.all()
