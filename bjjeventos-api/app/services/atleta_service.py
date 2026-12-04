from datetime import date
from sqlalchemy.orm import Session
from app.models.usuario import Usuario
from app.models.perfil_atleta import PerfilAtleta
from app.schemas.perfil_atleta import PerfilAtletaCreate
from app.core.exceptions import RegraDeNegocioError, EntidadeNaoEncontradaError

def calcular_divisao_idade(data_nascimento: date, ano_referencia: int = None) -> str:
    if ano_referencia is None:
        ano_referencia = date.today().year
    idade = ano_referencia - data_nascimento.year
    if 18 <= idade <= 29:
        return "Adulto"
    elif 30 <= idade <= 35:
        return "Master 1"
    elif 36 <= idade <= 40:
        return "Master 2"
    elif 41 <= idade <= 45:
        return "Master 3"
    elif 46 <= idade <= 50:
        return "Master 4"
    elif 51 <= idade <= 55:
        return "Master 5"
    elif idade >= 56:
        return "Master 6+"
    else:
        return "Juvenil"

class AtletaService:
    @staticmethod
    def criar_ou_atualizar_perfil(db: Session, usuario: Usuario, perfil_in: PerfilAtletaCreate) -> PerfilAtleta:
        if usuario.perfil != "atleta":
            raise RegraDeNegocioError("Apenas usuários com perfil 'atleta' podem cadastrar dados biométricos.")
        
        # Validar divisões de peso oficiais
        pesos_validos = ["Galo", "Pluma", "Pena", "Leve", "Médio", "Meio-Pesado", "Pesado", "Super-Pesado", "Pesadíssimo", "Absoluto"]
        
        perfil = db.query(PerfilAtleta).filter(PerfilAtleta.usuario_id == usuario.id).first()
        if not perfil:
            perfil = PerfilAtleta(
                usuario_id=usuario.id,
                data_nascimento=perfil_in.data_nascimento,
                genero=perfil_in.genero,
                faixa=perfil_in.faixa,
                peso_atual_kg=perfil_in.peso_atual_kg,
                academia_equipe=perfil_in.academia_equipe
            )
            db.add(perfil)
        else:
            perfil.data_nascimento = perfil_in.data_nascimento
            perfil.genero = perfil_in.genero
            perfil.faixa = perfil_in.faixa
            perfil.peso_atual_kg = perfil_in.peso_atual_kg
            perfil.academia_equipe = perfil_in.academia_equipe
        
        db.commit()
        db.refresh(perfil)
        return perfil

    @staticmethod
    def obter_perfil(db: Session, usuario_id: int) -> PerfilAtleta:
        perfil = db.query(PerfilAtleta).filter(PerfilAtleta.usuario_id == usuario_id).first()
        if not perfil:
            raise EntidadeNaoEncontradaError("Ficha biométrica de atleta não cadastrada.")
        return perfil
