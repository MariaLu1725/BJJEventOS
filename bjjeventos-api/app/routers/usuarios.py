from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate, UsuarioResponse
from app.services.usuario_service import UsuarioService
from app.core.deps import get_current_user, require_roles

router = APIRouter(prefix="/usuarios", tags=["Usuários & Contas"])

@router.post("", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED, summary="Cadastro inicial de usuários")
def criar_usuario(usuario_in: UsuarioCreate, db: Session = Depends(get_db)):
    return UsuarioService.criar_usuario(db, usuario_in)

@router.get("/me", response_model=UsuarioResponse, summary="Consulta dados da própria conta autenticada")
def consultar_meus_dados(current_user: Usuario = Depends(get_current_user)):
    return current_user

@router.get("", response_model=List[UsuarioResponse], summary="Listagem de todos os usuários (Exclusivo Admin)")
def listar_usuarios(db: Session = Depends(get_db), current_user: Usuario = Depends(require_roles(["admin"]))):
    return UsuarioService.listar_todos(db)
