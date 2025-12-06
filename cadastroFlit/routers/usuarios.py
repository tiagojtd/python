# routers/usuarios.py
from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db
from models import Emitente

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/")
def listar_usuarios(request: Request, db: Session = Depends(get_db)):
    usuarios = db.query(Emitente).filter(Emitente.EMI_COL_TECNICO == 1).all()
    return templates.TemplateResponse("emitentes.html", {"request": request, "emitentes": usuarios})
