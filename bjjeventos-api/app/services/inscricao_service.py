from sqlalchemy.orm import Session
from app.models.usuario import Usuario
from app.models.perfil_atleta import PerfilAtleta
from app.models.categoria import Categoria
from app.models.inscricao import Inscricao
from app.services.atleta_service import calcular_divisao_idade
from app.core.exceptions import RegraDeNegocioError, EntidadeNaoEncontradaError

class InscricaoService:
    @staticmethod
    def inscrever_atleta(db: Session, usuario: Usuario, categoria_id: int) -> Inscricao:
        perfil = db.query(PerfilAtleta).filter(PerfilAtleta.usuario_id == usuario.id).first()
        if not perfil:
            raise RegraDeNegocioError("O atleta precisa cadastrar sua ficha biométrica antes de se inscrever (Faixa, Peso, Idade, Academia).")
        
        categoria = db.query(Categoria).filter(Categoria.id == categoria_id).first()
        if not categoria:
            raise EntidadeNaoEncontradaError("Categoria não encontrada.")
        
        # RN07: Veto a Inscrições Duplicadas
        duplicada = db.query(Inscricao).filter(
            Inscricao.atleta_id == usuario.id,
            Inscricao.categoria_id == categoria.id
        ).first()
        if duplicada:
            raise RegraDeNegocioError("Atleta já está inscrito nesta mesma categoria.")
        
        # RN04: Controle de Peso na Inscrição
        if categoria.peso_limite_kg is not None and perfil.peso_atual_kg > categoria.peso_limite_kg:
            raise RegraDeNegocioError(
                f"Peso corporal do atleta ({perfil.peso_atual_kg}kg) excede o limite da categoria '{categoria.nome_categoria}' ({categoria.peso_limite_kg}kg)."
            )
        
        nova_inscricao = Inscricao(
            atleta_id=usuario.id,
            categoria_id=categoria.id,
            status_pagamento="Pago",
            status_pesagem="Aguardando"
        )
        db.add(nova_inscricao)
        db.commit()
        db.refresh(nova_inscricao)
        return nova_inscricao
