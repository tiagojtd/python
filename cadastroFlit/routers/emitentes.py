# routers/emitentes.py
from fastapi import APIRouter, Request, Depends, Form, Query
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional

from database import get_db
from models import Emitente

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("")
def listar_emitentes(
    request: Request,
    db: Session = Depends(get_db),
    codigo: Optional[str] = Query(None),
    login: Optional[str] = Query(None),
    os_liberado: Optional[str] = Query(None),
    login_vazio: Optional[bool] = Query(False),
):
    # busca por código (se codigo numerico)
    if codigo and codigo.isdigit():
        emitente = db.query(Emitente).filter(Emitente.EMI_CODIGO == int(codigo)).first()
        if emitente:
            return RedirectResponse(f"/emitentes/{emitente.EMI_CODIGO}/editar", status_code=302)

    q = db.query(Emitente)
    filters = []

    if login:
        filters.append(Emitente.EMI_COL_OS_LOGIN.ilike(f"%{login}%"))
    if login_vazio:
        filters.append((Emitente.EMI_COL_OS_LOGIN == None) | (Emitente.EMI_COL_OS_LOGIN == ""))
    if os_liberado in ("0", "1"):
        filters.append(Emitente.EMI_COL_OS_LIBERADO == int(os_liberado))

    if filters:
        for f in filters:
            q = q.filter(f)
    else:
        # filtro padrão: tecnico=1 OR login not null OR liberado=1
        q = q.filter(
            (Emitente.EMI_COL_TECNICO == 1) |
            (Emitente.EMI_COL_OS_LOGIN != None) |
            (Emitente.EMI_COL_OS_LIBERADO == 1)
        )

    emitentes = q.order_by(desc(Emitente.EMI_COL_OS_LIBERADO), Emitente.EMI_CODIGO).all()
    return templates.TemplateResponse("emitentes.html", {"request": request, "emitentes": emitentes})


@router.get("/novo")
def novo_emitente(request: Request):
    return templates.TemplateResponse("emitentes_form.html", {"request": request, "emitente": None})


@router.get("/{id}/editar")
def editar_emitente(id: int, request: Request, db: Session = Depends(get_db)):
    emitente = db.query(Emitente).filter(Emitente.EMI_CODIGO == id).first()
    return templates.TemplateResponse("emitentes_form.html", {"request": request, "emitente": emitente})


@router.post("/salvar")
def salvar_emitente(
    request: Request,
    db: Session = Depends(get_db),
    id: Optional[int] = Form(None),
    EMI_RAZAO: str = Form(...),
    EMI_FANTASIA: Optional[str] = Form(None),
    EMI_COL_OS_LOGIN: Optional[str] = Form(None),
    EMI_COL_OS_SENHA: Optional[str] = Form(None),
    EMI_COL_OS_LIBERADO: Optional[str] = Form(None),
    EMI_COL_TECNICO: Optional[str] = Form(None),
):
    liberado = 1 if EMI_COL_OS_LIBERADO else 0
    tecnico = 1 if EMI_COL_TECNICO else 0

    if id:
        emitente = db.query(Emitente).filter(Emitente.EMI_CODIGO == id).first()
        if not emitente:
            return JSONResponse({"error": "Emitente não encontrado"}, status_code=404)
        emitente.EMI_RAZAO = EMI_RAZAO
        emitente.EMI_FANTASIA = EMI_FANTASIA
        emitente.EMI_COL_OS_LOGIN = EMI_COL_OS_LOGIN
        emitente.EMI_COL_OS_SENHA = EMI_COL_OS_SENHA
        emitente.EMI_COL_OS_LIBERADO = liberado
        emitente.EMI_COL_TECNICO = tecnico
    else:
        emitente = Emitente(
            EMI_RAZAO=EMI_RAZAO,
            EMI_FANTASIA=EMI_FANTASIA,
            EMI_COL_OS_LOGIN=EMI_COL_OS_LOGIN,
            EMI_COL_OS_SENHA=EMI_COL_OS_SENHA,
            EMI_COL_OS_LIBERADO=liberado,
            EMI_COL_TECNICO=tecnico
        )
        db.add(emitente)

    db.commit()
    db.refresh(emitente)

    return templates.TemplateResponse("emitentes_salvo.html", {"request": request, "emitente": emitente})


@router.get("/validar-login/{login}")
def validar_login(login: str, exclude_id: Optional[int] = Query(None), db: Session = Depends(get_db)):
    q = db.query(Emitente).filter(Emitente.EMI_COL_OS_LOGIN == login)
    if exclude_id:
        q = q.filter(Emitente.EMI_CODIGO != exclude_id)
    exists = db.query(q.exists()).scalar()
    found = q.first()
    return {"exists": bool(exists), "id": found.EMI_CODIGO if found else None}
