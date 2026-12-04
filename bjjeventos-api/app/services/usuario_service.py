from sqlalchemy.orm import Session
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate
from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.exceptions import RegraDeNegocioError, CredenciaisInvalidasError

class UsuarioService:
    @staticmethod
    def criar_usuario(db: Session, usuario_in: UsuarioCreate) -> Usuario:
        # RN01: Um usuário não pode utilizar o mesmo e-mail para mais de uma conta
        user_exists = db.query(Usuario).filter(Usuario.email == usuario_in.email).first()
        if user_exists:
            raise RegraDeNegocioError("Já existe uma conta cadastrada com este e-mail.")
        
        perfil_clean = usuario_in.perfil.lower().strip()
        if perfil_clean not in ["admin", "organizador", "atleta"]:
            raise RegraDeNegocioError("Perfil inválido. Escolha entre admin, organizador ou atleta.")

        novo_usuario = Usuario(
            nome=usuario_in.nome,
            email=usuario_in.email,
            senha=get_password_hash(usuario_in.senha),
            perfil=perfil_clean
        )
        db.add(novo_usuario)
        db.commit()
        db.refresh(novo_usuario)
        return novo_usuario

    @staticmethod
    def autenticar_usuario(db: Session, email: str, senha: str) -> dict:
        user = db.query(Usuario).filter(Usuario.email == email).first()
        if not user or not verify_password(senha, user.senha):
            raise CredenciaisInvalidasError("E-mail ou senha incorretos.")
        
        token = create_access_token(subject=user.id, role=user.perfil)
        return {
            "access_token": token,
            "token_type": "bearer",
            "perfil": user.perfil,
            "usuario_id": user.id
        }

    @staticmethod
    def listar_todos(db: Session):
        return db.query(Usuario).all()
