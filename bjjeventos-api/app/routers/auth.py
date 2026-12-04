from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.usuario import Token
from app.services.usuario_service import UsuarioService

router = APIRouter(prefix="/auth", tags=["Autenticação & Token JWT"])

@router.post("/login", response_model=Token, summary="Autenticação por e-mail e senha")
def login_access_token(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    return UsuarioService.autenticar_usuario(db, form_data.username, form_data.password)
