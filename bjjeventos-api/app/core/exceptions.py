from fastapi import status

class BJJException(Exception):
    def __init__(self, status_code: int, erro: str, mensagem: str):
        self.status_code = status_code
        self.erro = erro
        self.mensagem = mensagem

class RegraDeNegocioError(BJJException):
    def __init__(self, mensagem: str):
        super().__init__(status.HTTP_400_BAD_REQUEST, "RegraDeNegocioError", mensagem)

class CredenciaisInvalidasError(BJJException):
    def __init__(self, mensagem: str = "E-mail ou senha incorretos."):
        super().__init__(status.HTTP_400_BAD_REQUEST, "CredenciaisInvalidasError", mensagem)

class AutenticacaoError(BJJException):
    def __init__(self, mensagem: str = "Token de autenticação inválido ou ausente."):
        super().__init__(status.HTTP_401_UNAUTHORIZED, "AutenticacaoError", mensagem)

class AcessoNegadoError(BJJException):
    def __init__(self, mensagem: str = "Acesso negado: perfil sem permissão suficiente."):
        super().__init__(status.HTTP_403_FORBIDDEN, "AcessoNegadoError", mensagem)

class EntidadeNaoEncontradaError(BJJException):
    def __init__(self, mensagem: str = "Recurso não encontrado."):
        super().__init__(status.HTTP_404_NOT_FOUND, "EntidadeNaoEncontradaError", mensagem)
