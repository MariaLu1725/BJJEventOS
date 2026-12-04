from sqlalchemy.orm import Session
from app.models.evento import Evento
from app.models.categoria import Categoria
from app.schemas.evento import EventoCreate
from app.schemas.categoria import CategoriaCreate
from app.core.exceptions import RegraDeNegocioError, EntidadeNaoEncontradaError

PESOS_OFICIAIS = ["Galo", "Pluma", "Pena", "Leve", "Médio", "Meio-Pesado", "Pesado", "Super-Pesado", "Pesadíssimo", "Absoluto"]
DIVISOES_IDADE_OFICIAIS = ["Adulto", "Master 1", "Master 2", "Master 3", "Master 4", "Master 5", "Master 6+"]

class EventoService:
    @staticmethod
    def criar_evento(db: Session, evento_in: EventoCreate, organizador_id: int) -> Evento:
        novo_evento = Evento(
            nome=evento_in.nome,
            descricao=evento_in.descricao,
            local_ginasio=evento_in.local_ginasio,
            data_evento=evento_in.data_evento,
            data_limite_inscricao=evento_in.data_limite_inscricao,
            data_checagem_geral=evento_in.data_checagem_geral,
            qtd_tatames=evento_in.qtd_tatames,
            regulamento=evento_in.regulamento,
            organizador_id=organizador_id
        )
        db.add(novo_evento)
        db.commit()
        db.refresh(novo_evento)
        return novo_evento

    @staticmethod
    def obter_evento(db: Session, evento_id: int) -> Evento:
        evento = db.query(Evento).filter(Evento.id == evento_id).first()
        if not evento:
            raise EntidadeNaoEncontradaError(f"Campeonato com ID {evento_id} não encontrado.")
        return evento

    @staticmethod
    def listar_eventos(db: Session):
        return db.query(Evento).all()

    @staticmethod
    def adicionar_categoria(db: Session, evento_id: int, cat_in: CategoriaCreate) -> Categoria:
        evento = EventoService.obter_evento(db, evento_id)
        
        nova_cat = Categoria(
            evento_id=evento.id,
            modalidade=cat_in.modalidade,
            genero=cat_in.genero,
            divisao_idade=cat_in.divisao_idade,
            faixa=cat_in.faixa,
            nome_categoria=cat_in.nome_categoria,
            peso_limite_kg=cat_in.peso_limite_kg
        )
        db.add(nova_cat)
        db.commit()
        db.refresh(nova_cat)
        return nova_cat
