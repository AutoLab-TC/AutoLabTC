from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile
from pydantic import BaseModel, Field

from api.nucleo.dto.resposta_operacao import RespostaOperacao
from api.servicos.operacoes_servico import complemento, concatenacao, uniao

router = APIRouter(prefix="/operacoes", tags=["Operações"])


class RespostaOperacaoJson(BaseModel):
    """Schema da resposta JSON retornada pelas rotas de operações."""

    nome_base: str = Field(
        description="Nome base sugerido para os arquivos de saída, sem extensão."
    )
    arquivo_jff: str = Field(description="Conteúdo XML (.jff) do autômato resultante.")
    relatorio_pdf: str = Field(
        description="Relatório PDF das etapas codificado em Base64."
    )


def _resposta_json(resposta: RespostaOperacao, nome_base: str) -> RespostaOperacaoJson:
    return RespostaOperacaoJson(
        nome_base=nome_base,
        arquivo_jff=resposta.arquivo_jff,
        relatorio_pdf=resposta.pdf_em_base64(),
    )


@router.post("/complemento")
async def realizar_complemento(
    arquivo: Annotated[UploadFile, File()],
    alfabeto: Annotated[str | None, Form()] = None,
) -> RespostaOperacaoJson:
    """Retorna o .jff do complemento e o relatório PDF das etapas em Base64."""
    arquivo_bytes = await arquivo.read()
    resposta = complemento(arquivo_bytes, alfabeto=alfabeto)

    return _resposta_json(resposta, "complemento")


@router.post("/concatenacao")
async def realizar_concatenacao(
    arquivo1: Annotated[UploadFile, File()],
    arquivo2: Annotated[UploadFile, File()],
    alfabeto1: Annotated[str | None, Form()] = None,
    alfabeto2: Annotated[str | None, Form()] = None,
) -> RespostaOperacaoJson:
    """Retorna o .jff da concatenação e o relatório PDF das etapas em Base64."""
    arquivo1_bytes = await arquivo1.read()
    arquivo2_bytes = await arquivo2.read()
    resposta = concatenacao(
        arquivo1_bytes,
        arquivo2_bytes,
        alfabeto1=alfabeto1,
        alfabeto2=alfabeto2,
    )

    return _resposta_json(resposta, "concatenacao")


@router.post("/uniao")
async def realizar_uniao(
    arquivo1: Annotated[UploadFile, File()],
    arquivo2: Annotated[UploadFile, File()],
    alfabeto1: Annotated[str | None, Form()] = None,
    alfabeto2: Annotated[str | None, Form()] = None,
) -> RespostaOperacaoJson:
    """Retorna o .jff da união e o relatório PDF das etapas em Base64."""
    arquivo1_bytes = await arquivo1.read()
    arquivo2_bytes = await arquivo2.read()
    resposta = uniao(
        arquivo1_bytes,
        arquivo2_bytes,
        alfabeto1=alfabeto1,
        alfabeto2=alfabeto2,
    )

    return _resposta_json(resposta, "uniao")
