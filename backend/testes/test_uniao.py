import pytest

from api.nucleo.automato_finito import AutomatoFinito
from api.nucleo.estado import Estado
from api.nucleo.excecoes import OperacaoInvalidaError
from api.nucleo.operacao.uniao import uniao
from api.nucleo.transicao import Transicao
from api.relatorios.diagrama import automato_para_tikz


def _criar_automato(
    simbolo: str, nome_inicial: str = "q0", nome_final: str = "q1"
) -> tuple[AutomatoFinito, Estado, Estado]:
    inicial = Estado(nome_inicial, inicial=True, final=False)
    final = Estado(nome_final, inicial=False, final=True)
    automato = AutomatoFinito(
        estados={inicial, final},
        alfabeto={simbolo},
        estado_inicial=inicial,
        estados_finais={final},
    )
    automato.adicionar_transicao(Transicao(inicial, simbolo, final))
    return automato, inicial, final


def test_uniao_cria_novo_inicial_e_transicoes_epsilon():
    automato1, q0, q1 = _criar_automato("a")
    automato2, p0, p1 = _criar_automato("b")

    resultado = uniao(automato1, automato2)
    final = resultado.automato_final

    final.validar()
    assert final.estado_inicial is not None
    assert final.estado_inicial.nome == "q0"
    assert final.estado_inicial.inicial is True
    assert final.estado_inicial.final is False

    assert {estado.nome for estado in final.estados} == {
        "q0",
        "A1_q0",
        "A1_q1",
        "A2_q0",
        "A2_q1",
    }
    assert {estado.nome for estado in final.estados_finais} == {"A1_q1", "A2_q1"}
    assert final.alfabeto == {"a", "b"}

    iniciais_marcados = {estado.nome for estado in final.estados if estado.inicial}
    finais_marcados = {estado.nome for estado in final.estados if estado.final}
    assert iniciais_marcados == {"q0"}
    assert finais_marcados == {"A1_q1", "A2_q1"}

    transicoes_epsilon = [t for t in final.transicoes if t.simbolo is None]
    assert len(transicoes_epsilon) == 2
    assert all(t.origem.nome == "q0" for t in transicoes_epsilon)
    assert {t.destino.nome for t in transicoes_epsilon} == {"A1_q0", "A2_q0"}

    # Não modifica os autômatos de entrada.
    assert automato1.estado_inicial == q0
    assert q0.inicial is True
    assert automato2.estado_inicial == p0
    assert p0.inicial is True
    assert q1.final is True and p1.final is True


def test_uniao_registra_etapas_validas_e_compativeis_com_tikz():
    automato1, *_ = _criar_automato("a")
    automato2, *_ = _criar_automato("b")

    resultado = uniao(automato1, automato2)

    assert len(resultado.etapas) == 5
    for etapa in resultado.etapas:
        assert etapa.titulo
        assert etapa.descricao
        assert isinstance(etapa.automato, AutomatoFinito)
        etapa.automato.validar()
        etapa.automato.organizar()
        assert "\\begin{tikzpicture}" in automato_para_tikz(etapa.automato)


def test_uniao_rejeita_automato_invalido():
    automato_valido, *_ = _criar_automato("a")
    automato_invalido = AutomatoFinito(estados=set(), alfabeto=set())

    with pytest.raises(OperacaoInvalidaError, match="primeiro"):
        uniao(automato_invalido, automato_valido)

    with pytest.raises(OperacaoInvalidaError, match="segundo"):
        uniao(automato_valido, automato_invalido)
