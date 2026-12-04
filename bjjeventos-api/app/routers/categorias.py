from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.usuario import Usuario
from app.models.categoria import Categoria
from app.schemas.categoria import CategoriaCreate, CategoriaResponse
from app.services.evento_service import EventoService
from app.core.deps import require_roles

router = APIRouter(prefix="/eventos", tags=["Categorias de Peso & Faixa"])

@router.post("/{evento_id}/categorias", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED, summary="Cadastrar categoria no evento")
def adicionar_categoria(evento_id: int, cat_in: CategoriaCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_roles(["organizador", "admin"]))):
    return EventoService.adicionar_categoria(db, evento_id, cat_in)

@router.get("/{evento_id}/categorias", response_model=List[CategoriaResponse], summary="Listar categorias do evento")
def listar_categorias(evento_id: int, db: Session = Depends(get_db)):
    evt = EventoService.obter_evento(db, evento_id)
    return db.query(Categoria).filter(Categoria.evento_id == evt.id).all()
