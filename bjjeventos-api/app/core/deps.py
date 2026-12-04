from typing import List
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
import jwt
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.config import settings
from app.core.exceptions import AutenticacaoError, AcessoNegadoError, EntidadeNaoEncontradaError
from app.models.usuario import Usuario

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> Usuario:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise AutenticacaoError("Token de autenticação inválido.")
    except Exception:
        raise AutenticacaoError("Token expirado, adulterado ou ausente.")
    
    user = db.query(Usuario).filter(Usuario.id == int(user_id)).first()
    if not user:
        raise EntidadeNaoEncontradaError("Usuário associado ao token não foi encontrado.")
    return user

def require_roles(allowed_roles: List[str]):
    def role_checker(current_user: Usuario = Depends(get_current_user)):
        if current_user.perfil not in allowed_roles:
            raise AcessoNegadoError(f"O perfil '{current_user.perfil}' não tem permissão para esta operação. Perfis permitidos: {allowed_roles}")
        return current_user
    return role_checker
