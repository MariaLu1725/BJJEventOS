from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.usuario import Usuario
from app.schemas.evento import EventoCreate, EventoResponse
from app.services.evento_service import EventoService
from app.core.deps import require_roles

router = APIRouter(prefix="/eventos", tags=["Campeonatos & Torneios"])

@router.post("", response_model=EventoResponse, status_code=status.HTTP_201_CREATED, summary="Cadastrar novo campeonato")
def criar_evento(evento_in: EventoCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_roles(["organizador", "admin"]))):
    return EventoService.criar_evento(db, evento_in, current_user.id)

@router.get("", response_model=List[EventoResponse], summary="Listar todos os campeonatos abertos")
def listar_eventos(db: Session = Depends(get_db)):
    return EventoService.listar_eventos(db)

@router.get("/{evento_id}", response_model=EventoResponse, summary="Consultar detalhes de um campeonato")
def obter_evento(evento_id: int, db: Session = Depends(get_db)):
    return EventoService.obter_evento(db, evento_id)
