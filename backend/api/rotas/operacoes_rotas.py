from typing import Annotated

from fastapi import APIRouter, File, Form, Response, UploadFile

from api.nucleo.dto.resposta_operacao import RespostaOperacao
from api.servicos.operacoes_servico import complemento, concatenacao, uniao

router = APIRouter(prefix="/operacoes", tags=["Operações"])


def _resposta_zip(resposta: RespostaOperacao, nome_base: str) -> Response:
    return Response(
        content=resposta.compactar(nome_base),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{nome_base}.zip"'},
    )


@router.post("/complemento")
async def realizar_complemento(
    arquivo: Annotated[UploadFile, File()],
    alfabeto: Annotated[str | None, Form()] = None,
) -> Response:
    """Gera um .zip com o .jff do complemento e o relatório PDF das etapas."""
    arquivo_bytes = await arquivo.read()
    resposta = complemento(arquivo_bytes, alfabeto=alfabeto)

    return _resposta_zip(resposta, "complemento")


@router.post("/concatenacao")
async def realizar_concatenacao(
    arquivo1: Annotated[UploadFile, File()],
    arquivo2: Annotated[UploadFile, File()],
    alfabeto1: Annotated[str | None, Form()] = None,
    alfabeto2: Annotated[str | None, Form()] = None,
) -> Response:
    """Gera um .zip com o .jff da concatenação e o relatório PDF das etapas."""
    arquivo1_bytes = await arquivo1.read()
    arquivo2_bytes = await arquivo2.read()
    resposta = concatenacao(
        arquivo1_bytes,
        arquivo2_bytes,
        alfabeto1=alfabeto1,
        alfabeto2=alfabeto2,
    )

    return _resposta_zip(resposta, "concatenacao")


@router.post("/uniao")
async def realizar_uniao(
    arquivo1: Annotated[UploadFile, File()],
    arquivo2: Annotated[UploadFile, File()],
    alfabeto1: Annotated[str | None, Form()] = None,
    alfabeto2: Annotated[str | None, Form()] = None,
) -> Response:
    """Gera um .zip com o .jff da união e o relatório PDF das etapas."""
    arquivo1_bytes = await arquivo1.read()
    arquivo2_bytes = await arquivo2.read()
    resposta = uniao(
        arquivo1_bytes,
        arquivo2_bytes,
        alfabeto1=alfabeto1,
        alfabeto2=alfabeto2,
    )

    return _resposta_zip(resposta, "uniao")
