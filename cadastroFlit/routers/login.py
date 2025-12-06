# routers/login.py
from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models import Emitente

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/login")
def login_form(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@router.post("/login")
def login_submit(
    request: Request,
    db: Session = Depends(get_db),
    usuario: str = Form(...),
    senha: str = Form(...)
):
    user = (
        db.query(Emitente)
        .filter(
            Emitente.EMI_COL_OS_LOGIN == usuario
        )
        .first()
    )

    if not user or user.EMI_COL_OS_SENHA != senha or not user.EMI_COL_OS_LIBERADO or not user.EMI_COL_TECNICO:
        return templates.TemplateResponse("login.html", {"request": request, "error": "Usuário ou senha incorretos / não autorizado."})

    request.session["user_id"] = user.EMI_CODIGO
    request.session["user_nome"] = user.EMI_FANTASIA or user.EMI_RAZAO
    return RedirectResponse("/emitentes", status_code=302)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=302)
