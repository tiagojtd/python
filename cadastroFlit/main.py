from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from fastapi.staticfiles import StaticFiles

from routers import login, usuarios, emitentes, tecnicos
import os
print("MAIN REAL EXECUTADO:", os.path.abspath(__file__))


app = FastAPI()

# -------------------------
# SESSÃO — OBRIGATÓRIO
# -------------------------
app.add_middleware(
    SessionMiddleware,
    secret_key="uma_chave_secreta_longae_complexa",
    session_cookie="sessao_app",
)

# -------------------------
# MIDDLEWARE DE LOGIN
# -------------------------
PUBLIC_PATHS = {"/login", "/logout", "/static"}

@app.middleware("http")
async def verificar_login(request: Request, call_next):
    path = request.url.path

    # Libera rotas públicas
    if path.startswith("/login") or path.startswith("/static"):
        return await call_next(request)

    # Verifica sessão
    user_id = request.session.get("user_id")
    if not user_id:
        from fastapi.responses import RedirectResponse
        return RedirectResponse("/login")

    return await call_next(request)

# -------------------------
# STATIC
# -------------------------
app.mount("/static", StaticFiles(directory="static"), name="static")

# -------------------------
# ROTAS
# -------------------------
app.include_router(login.router)
app.include_router(usuarios.router, prefix="/usuarios")
app.include_router(emitentes.router, prefix="/emitentes")
app.include_router(tecnicos.router, prefix="/tecnicos")
