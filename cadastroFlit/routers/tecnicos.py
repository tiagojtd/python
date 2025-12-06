# routers/tecnicos.py
from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db
from models import OrdemServicoProjetoTecnico, Emitente

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/")
def listar_tecnicos(request: Request, db: Session = Depends(get_db)):
    registros = db.query(OrdemServicoProjetoTecnico).all()
    emitentes_map = { e.EMI_CODIGO: e.EMI_RAZAO for e in db.query(Emitente).all() }
    return templates.TemplateResponse("tecnicos.html", {"request": request, "registros": registros, "emitentes": emitentes_map})


@router.get("/novo")
def novo_tecnico_form(request: Request, db: Session = Depends(get_db), emitente_id: int | None = None):
    emitentes = db.query(Emitente).filter(Emitente.EMI_COL_TECNICO == 1).all()
    emitentes_map = {e.EMI_CODIGO: e.EMI_RAZAO for e in emitentes}
    registro = None
    if emitente_id:
        registro = {"OSPU_TECNICO": emitente_id}
    return templates.TemplateResponse("tecnicos_form.html", {"request": request, "registro": registro, "emitentes": emitentes_map})


@router.get("/{osp_id}/{tecnico}/editar")
def editar_tecnico_form(osp_id: int, tecnico: int, request: Request, db: Session = Depends(get_db)):
    reg = db.query(OrdemServicoProjetoTecnico).filter(
        OrdemServicoProjetoTecnico.OSPU_OSP_ID == osp_id,
        OrdemServicoProjetoTecnico.OSPU_TECNICO == tecnico
    ).first()
    if not reg:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    emitentes = db.query(Emitente).filter(Emitente.EMI_COL_TECNICO == 1).all()
    emitentes_map = {e.EMI_CODIGO: e.EMI_RAZAO for e in emitentes}
    return templates.TemplateResponse("tecnicos_form.html", {"request": request, "registro": reg, "emitentes": emitentes_map})


@router.post("/salvar")
def salvar_tecnico(
    request: Request,
    db: Session = Depends(get_db),
    pk_osp_id: int | None = Form(None),
    pk_tecnico: int | None = Form(None),
    OSPU_OSP_ID: int = Form(...),
    OSPU_TECNICO: int = Form(...),
    OSPU_TECNICO_NIVEL: int = Form(...),
    OSPU_TECNICO_PROJETO_PADRAO: int = Form(...),
):
    if pk_osp_id and pk_tecnico:
        registro = db.query(OrdemServicoProjetoTecnico).filter(
            OrdemServicoProjetoTecnico.OSPU_OSP_ID == pk_osp_id,
            OrdemServicoProjetoTecnico.OSPU_TECNICO == pk_tecnico
        ).first()
        if not registro:
            raise HTTPException(status_code=404, detail="Registro não encontrado")
        registro.OSPU_TECNICO_NIVEL = OSPU_TECNICO_NIVEL
        registro.OSPU_TECNICO_PROJETO_PADRAO = OSPU_TECNICO_PROJETO_PADRAO
        db.commit()
        db.refresh(registro)
        return templates.TemplateResponse("tecnicos_salvo.html", {"request": request, "registro": registro, "modo": "editado"})

    novo = OrdemServicoProjetoTecnico(
        OSPU_OSP_ID=OSPU_OSP_ID,
        OSPU_TECNICO=OSPU_TECNICO,
        OSPU_TECNICO_NIVEL=OSPU_TECNICO_NIVEL,
        OSPU_TECNICO_PROJETO_PADRAO=OSPU_TECNICO_PROJETO_PADRAO
    )
    db.add(novo)
    db.commit()
    db.refresh(novo)
    return templates.TemplateResponse("tecnicos_salvo.html", {"request": request, "registro": novo, "modo": "criado"})


@router.get("/{osp_id}/{tecnico}/excluir")
def excluir_tecnico(osp_id: int, tecnico: int, db: Session = Depends(get_db)):
    reg = db.query(OrdemServicoProjetoTecnico).filter(
        OrdemServicoProjetoTecnico.OSPU_OSP_ID == osp_id,
        OrdemServicoProjetoTecnico.OSPU_TECNICO == tecnico
    ).first()
    if not reg:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    db.delete(reg)
    db.commit()
    from fastapi.responses import RedirectResponse
    return RedirectResponse("/tecnicos", status_code=302)
