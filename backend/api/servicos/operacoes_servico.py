from collections.abc import Callable

from api.nucleo.automato_finito import AutomatoFinito
from api.nucleo.dto.resposta_operacao import RespostaOperacao
from api.nucleo.dto.resultado_operacao import ResultadoOperacao
from api.nucleo.operacao.complemento import complemento as complemento_afd
from api.nucleo.operacao.concatenacao import concatenacao as concatenacao_afd
from api.nucleo.operacao.uniao import uniao as uniao_afn
from api.nucleo.utilitario.utilitarios_jff import (
    converter_alfabeto_json,
    converter_automato_para_jff,
    converter_jff_para_automato,
)
from api.relatorios.documento import gerar_pdf


def _executar_operacao_binaria(
    jff1_bytes: bytes,
    jff2_bytes: bytes,
    operacao: Callable[[AutomatoFinito, AutomatoFinito], ResultadoOperacao],
    titulo: str,
    alfabeto1: str | None = None,
    alfabeto2: str | None = None,
) -> RespostaOperacao:
    """Decodifica dois .jff, executa uma operação binária e gera .jff e PDF."""
    jff1 = jff1_bytes.decode("utf-8")
    jff2 = jff2_bytes.decode("utf-8")

    alfabeto1_final = converter_alfabeto_json(alfabeto1) if alfabeto1 else None
    alfabeto2_final = converter_alfabeto_json(alfabeto2) if alfabeto2 else None

    automato1 = converter_jff_para_automato(jff1, alfabeto=alfabeto1_final)
    automato2 = converter_jff_para_automato(jff2, alfabeto=alfabeto2_final)
    resultado = operacao(automato1, automato2)

    resultado.automato_final.organizar()

    return RespostaOperacao(
        arquivo_jff=converter_automato_para_jff(resultado.automato_final),
        relatorio_pdf=gerar_pdf(resultado, titulo=titulo),
    )


def complemento(
    jff_bytes: bytes,
    alfabeto: str | None = None,
) -> RespostaOperacao:
    """Realiza o complemento de um AFD e gera o .jff e o PDF das etapas."""
    jff = jff_bytes.decode("utf-8")

    alfabeto_final = converter_alfabeto_json(alfabeto) if alfabeto else None

    automato = converter_jff_para_automato(jff, alfabeto=alfabeto_final)
    resultado = complemento_afd(automato)

    resultado.automato_final.organizar()

    return RespostaOperacao(
        arquivo_jff=converter_automato_para_jff(resultado.automato_final),
        relatorio_pdf=gerar_pdf(resultado, titulo="Complemento"),
    )


def concatenacao(
    jff1_bytes: bytes,
    jff2_bytes: bytes,
    alfabeto1: str | None = None,
    alfabeto2: str | None = None,
) -> RespostaOperacao:
    """Realiza a concatenação de dois autômatos e gera o .jff e o PDF das etapas."""
    return _executar_operacao_binaria(
        jff1_bytes,
        jff2_bytes,
        operacao=concatenacao_afd,
        titulo="Concatenação",
        alfabeto1=alfabeto1,
        alfabeto2=alfabeto2,
    )


def uniao(
    jff1_bytes: bytes,
    jff2_bytes: bytes,
    alfabeto1: str | None = None,
    alfabeto2: str | None = None,
) -> RespostaOperacao:
    """Realiza a união de dois autômatos e gera o .jff e o PDF das etapas."""
    return _executar_operacao_binaria(
        jff1_bytes,
        jff2_bytes,
        operacao=uniao_afn,
        titulo="União",
        alfabeto1=alfabeto1,
        alfabeto2=alfabeto2,
    )
