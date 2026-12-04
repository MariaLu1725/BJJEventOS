from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from datetime import datetime, timezone

from app.core.config import settings
from app.core.exceptions import BJJException
from app.database import engine, Base
from app.routers import auth, usuarios, atleta, eventos, categorias, inscricoes, lutas

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="""
## 🥋 BJJEventOS API — Plataforma para Gestão de Campeonatos de Jiu-Jitsu

API RESTful completa desenvolvida por **Maria Luiza** para a gestão de torneios de Jiu-Jitsu no padrão IBJJF/CBJJ.

### 🛡️ Funcionalidades e Recursos
- **Autenticação JWT & Hash PBKDF2:** Autenticação por login/senha com expiração de token.
- **Matriz de Permissões RBAC:** Controle de acesso estrito entre `admin`, `organizador` e `atleta`.
- **Ficha Biométrica do Atleta:** Faixa, Peso corporal, Idade, Gênero e Academia.
- **Divisões Oficiais IBJJF:** Galo, Pluma, Pena, Leve, Médio, Meio-Pesado, Pesado, Super-Pesado, Pesadíssimo, Absoluto.
- **Categorias de Idade:** Adulto (18-29), Master 1 (30-35), Master 2 (36-40), Master 3 (41-45), Master 4 (46-50), Master 5 (51-55), Master 6+ (56+).
- **Tratamento de Erros Padronizado:** Respostas JSON uniformes para 400 Bad Request, 401 Unauthorized, 403 Forbidden e 404 Not Found.
""",
    docs_url="/docs",
    redoc_url="/redoc",
)

@app.exception_handler(BJJException)
async def bjj_exception_handler(request: Request, exc: BJJException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status_code": exc.status_code,
            "erro": exc.erro,
            "mensagem": exc.mensagem,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )

app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(usuarios.router, prefix=settings.API_V1_STR)
app.include_router(atleta.router, prefix=settings.API_V1_STR)
app.include_router(eventos.router, prefix=settings.API_V1_STR)
app.include_router(categorias.router, prefix=settings.API_V1_STR)
app.include_router(inscricoes.router, prefix=settings.API_V1_STR)
app.include_router(lutas.router, prefix=settings.API_V1_STR)

@app.get("/", tags=["Health Check"])
def root():
    return {
        "sistema": settings.PROJECT_NAME,
        "versao": settings.VERSION,
        "status": "online",
        "docs": "/docs"
    }
