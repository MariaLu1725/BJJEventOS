from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.usuario import Usuario
from app.models.inscricao import Inscricao
from app.schemas.inscricao import InscricaoCreate, InscricaoResponse
from app.services.inscricao_service import InscricaoService
from app.services.evento_service import EventoService
from app.core.deps import require_roles

router = APIRouter(prefix="/inscricoes", tags=["Inscrições dos Atletas"])

@router.post("", response_model=InscricaoResponse, status_code=status.HTTP_201_CREATED, summary="Realizar inscrição em categoria")
def realizar_inscricao(insc_in: InscricaoCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_roles(["atleta"]))):
    return InscricaoService.inscrever_atleta(db, current_user, insc_in.categoria_id)

@router.get("/evento/{evento_id}/checagem", summary="Listagem de atletas inscritos para Checagem Geral")
def listar_checagem_geral(evento_id: int, db: Session = Depends(get_db)):
    evt = EventoService.obter_evento(db, evento_id)
    inscricoes = db.query(Inscricao).join(Inscricao.categoria).filter(Inscricao.categoria.has(evento_id=evt.id)).all()
    return [{"inscricao_id": i.id, "atleta_id": i.atleta_id, "categoria_id": i.categoria_id, "status_pesagem": i.status_pesagem} for i in inscricoes]
