from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.usuario import Usuario
from app.models.luta import Luta
from app.schemas.luta import LutaResultadoUpdate, LutaResponse
from app.services.luta_service import LutaService
from app.core.deps import require_roles

router = APIRouter(tags=["Chaves de Luta (Brackets) & Placares"])

@router.post("/eventos/{evento_id}/gerar-chaves", summary="Gerar chaves de luta do campeonato")
def gerar_chaves(evento_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(require_roles(["organizador", "admin"]))):
    lutas = LutaService.gerar_chaves_evento(db, evento_id)
    return {"mensagem": f"Chaves geradas com sucesso. Total de lutas criadas: {len(lutas)}."}

@router.get("/eventos/{evento_id}/chaves", response_model=List[LutaResponse], summary="Consultar chaves de luta do evento")
def consultar_chaves(evento_id: int, db: Session = Depends(get_db)):
    return db.query(Luta).join(Luta.categoria).filter(Luta.categoria.has(evento_id=evento_id)).all()

@router.put("/lutas/{luta_id}/resultado", response_model=LutaResponse, summary="Lançar resultado da luta")
def lancar_resultado(luta_id: int, res_in: LutaResultadoUpdate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_roles(["organizador", "admin"]))):
    return LutaService.lancar_resultado(db, luta_id, res_in)
