from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.usuario import Usuario
from app.schemas.perfil_atleta import PerfilAtletaCreate, PerfilAtletaResponse
from app.services.atleta_service import AtletaService
from app.core.deps import require_roles

router = APIRouter(prefix="/atleta", tags=["Ficha do Atleta (Jiu-Jitsu)"])

@router.post("/perfil", response_model=PerfilAtletaResponse, status_code=status.HTTP_201_CREATED, summary="Cadastrar ficha biométrica do atleta")
def cadastrar_perfil(perfil_in: PerfilAtletaCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_roles(["atleta"]))):
    return AtletaService.criar_ou_atualizar_perfil(db, current_user, perfil_in)

@router.put("/perfil", response_model=PerfilAtletaResponse, summary="Atualizar própria ficha biométrica")
def atualizar_perfil(perfil_in: PerfilAtletaCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_roles(["atleta"]))):
    return AtletaService.criar_ou_atualizar_perfil(db, current_user, perfil_in)

@router.get("/perfil", response_model=PerfilAtletaResponse, summary="Consultar própria ficha biométrica")
def obter_perfil(db: Session = Depends(get_db), current_user: Usuario = Depends(require_roles(["atleta"]))):
    return AtletaService.obter_perfil(db, current_user.id)
