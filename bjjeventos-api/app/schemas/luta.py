from pydantic import BaseModel
from typing import Optional

class LutaResultadoUpdate(BaseModel):
    vencedor_id: int
    metodo_vitoria: str # Finalização, Pontos, Vantagens, W.O.
    placar_detalhado: Optional[str] = None

class LutaResponse(BaseModel):
    id: int
    categoria_id: int
    fase: str
    tatame_numero: int
    ordem_luta: int
    atleta_1_id: Optional[int] = None
    atleta_2_id: Optional[int] = None
    vencedor_id: Optional[int] = None
    metodo_vitoria: Optional[str] = None
    placar_detalhado: Optional[str] = None

    class Config:
        from_attributes = True
