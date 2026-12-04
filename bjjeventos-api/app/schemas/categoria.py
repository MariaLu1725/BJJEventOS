from pydantic import BaseModel
from typing import Optional

class CategoriaCreate(BaseModel):
    modalidade: str # Gi / No-Gi
    genero: str # Masculino / Feminino
    divisao_idade: str # Adulto, Master 1, Master 2, Master 3, Master 4, Master 5, Master 6+
    faixa: str # Branca, Azul, Roxa, Marrom, Preta
    nome_categoria: str # Galo, Pluma, Pena, Leve, Médio, Meio-Pesado, Pesado, Super-Pesado, Pesadíssimo, Absoluto
    peso_limite_kg: Optional[float] = None

class CategoriaResponse(CategoriaCreate):
    id: int
    evento_id: int

    class Config:
        from_attributes = True
