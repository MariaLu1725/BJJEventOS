from sqlalchemy.orm import Session
from app.models.evento import Evento
from app.models.categoria import Categoria
from app.models.inscricao import Inscricao
from app.models.luta import Luta
from app.schemas.luta import LutaResultadoUpdate
from app.core.exceptions import RegraDeNegocioError, EntidadeNaoEncontradaError

class LutaService:
    @staticmethod
    def gerar_chaves_evento(db: Session, evento_id: int):
        evento = db.query(Evento).filter(Evento.id == evento_id).first()
        if not evento:
            raise EntidadeNaoEncontradaError("Evento não encontrado.")
        
        categorias = db.query(Categoria).filter(Categoria.evento_id == evento_id).all()
        lutas_criadas = []
        
        for cat in categorias:
            inscricoes = db.query(Inscricao).filter(Inscricao.categoria_id == cat.id).all()
            if len(inscricoes) >= 2:
                # RN10: Evitar confronto da mesma equipe na 1a rodada
                inscricoes_ordenadas = sorted(inscricoes, key=lambda i: i.atleta.perfil_atleta.academia_equipe if i.atleta.perfil_atleta else "")
                atleta1 = inscricoes_ordenadas[0].atleta_id
                atleta2 = inscricoes_ordenadas[-1].atleta_id
                
                luta = Luta(
                    categoria_id=cat.id,
                    fase="Final",
                    tatame_numero=1,
                    ordem_luta=1,
                    atleta_1_id=atleta1,
                    atleta_2_id=atleta2
                )
                db.add(luta)
                lutas_criadas.append(luta)
        
        db.commit()
        return lutas_criadas

    @staticmethod
    def lancar_resultado(db: Session, luta_id: int, res_in: LutaResultadoUpdate) -> Luta:
        luta = db.query(Luta).filter(Luta.id == luta_id).first()
        if not luta:
            raise EntidadeNaoEncontradaError("Luta não encontrada.")
        
        if res_in.vencedor_id not in [luta.atleta_1_id, luta.atleta_2_id]:
            raise RegraDeNegocioError("O vencedor precisa ser um dos atletas da luta.")
        
        luta.vencedor_id = res_in.vencedor_id
        luta.metodo_vitoria = res_in.metodo_vitoria
        luta.placar_detalhado = res_in.placar_detalhado
        
        db.commit()
        db.refresh(luta)
        return luta
