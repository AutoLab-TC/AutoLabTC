import base64
import shutil

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.nucleo.dto.resposta_operacao import RespostaOperacao
from api.nucleo.excecoes import ErroGeracaoPdf
from api.nucleo.utilitario.utilitarios_jff import converter_jff_para_automato
from api.rotas import operacoes_rotas

JFF = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<structure>
    <type>fa</type>
    <automaton>
        <state id="0" name="q0">
            <x>100</x>
            <y>100</y>
            <initial/>
            <final/>
        </state>
        <state id="1" name="q1">
            <x>200</x>
            <y>100</y>
        </state>
        <transition>
            <from>0</from>
            <to>1</to>
            <read>a</read>
        </transition>
    </automaton>
</structure>
"""

JFF_AFN = """<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<structure>
    <type>fa</type>
    <automaton>
        <state id="0" name="q0">
            <x>100</x>
            <y>100</y>
            <initial/>
        </state>
        <state id="1" name="q1">
            <x>200</x>
            <y>100</y>
            <final/>
        </state>
        <transition>
            <from>0</from>
            <to>1</to>
            <read>a</read>
        </transition>
        <transition>
            <from>0</from>
            <to>0</to>
            <read>a</read>
        </transition>
    </automaton>
</structure>
"""


@pytest.fixture
def cliente() -> TestClient:
    return TestClient(app)


def enviar(cliente: TestClient, conteudo: bytes = b""):
    arquivo = conteudo if conteudo else JFF.encode("utf-8")
    return cliente.post(
        "/operacoes/complemento",
        files={"arquivo": ("automato.jff", arquivo, "application/xml")},
    )


def test_complemento_retorna_json_com_jff_e_pdf_base64(cliente, monkeypatch):
    resposta_fake = RespostaOperacao(arquivo_jff=JFF, relatorio_pdf=b"%PDF-1.4\n")

    monkeypatch.setattr(
        operacoes_rotas, "complemento", lambda jff, alfabeto=None: resposta_fake
    )

    resposta = enviar(cliente)

    assert resposta.status_code == 200
    assert resposta.headers["content-type"] == "application/json"

    dados = resposta.json()
    assert dados["nome_base"] == "complemento"
    assert dados["arquivo_jff"] == JFF
    assert base64.b64decode(dados["relatorio_pdf"]) == b"%PDF-1.4\n"


@pytest.mark.skipif(
    shutil.which("pdflatex") is None,
    reason="pdflatex não está disponível no PATH.",
)
def test_complemento_retorna_json_real(cliente):
    resposta = enviar(cliente)

    assert resposta.status_code == 200

    dados = resposta.json()
    assert dados["nome_base"] == "complemento"
    assert base64.b64decode(dados["relatorio_pdf"]).startswith(b"%PDF")

    automato = converter_jff_para_automato(dados["arquivo_jff"])

    assert automato.eh_afd()


def test_jff_invalido_retorna_422(cliente):
    resposta = enviar(cliente, conteudo=b"isto nao e um xml")

    assert resposta.status_code == 422
    assert resposta.json()["detail"]


def test_afn_retorna_422(cliente):
    resposta = enviar(cliente, conteudo=JFF_AFN.encode("utf-8"))

    assert resposta.status_code == 422
    assert "AFD" in resposta.json()["detail"]


def test_erro_pdf_retorna_503(cliente, monkeypatch):
    def falhar(jff, alfabeto=None):
        raise ErroGeracaoPdf("O compilador LaTeX não está disponível no servidor.")

    monkeypatch.setattr(operacoes_rotas, "complemento", falhar)

    resposta = enviar(cliente)

    assert resposta.status_code == 503
    assert resposta.json() == {
        "detail": "O compilador LaTeX não está disponível no servidor."
    }


def test_alfabeto_ausente_usa_comportamento_atual(cliente, monkeypatch):
    resposta_fake = RespostaOperacao(arquivo_jff=JFF, relatorio_pdf=b"%PDF-1.4\n")
    monkeypatch.setattr(
        operacoes_rotas, "complemento", lambda jff, alfabeto=None: resposta_fake
    )

    resposta = enviar(cliente)

    assert resposta.status_code == 200


def test_alfabeto_com_simbodo_ausente_retorna_422(cliente):
    resposta = cliente.post(
        "/operacoes/complemento",
        files={"arquivo": ("automato.jff", JFF.encode("utf-8"), "application/xml")},
        data={"alfabeto": '["b"]'},
    )

    assert resposta.status_code == 422
    assert resposta.json()["detail"]


def test_concatenacao_retorna_json_com_jff_e_pdf_base64(cliente, monkeypatch):
    resposta_fake = RespostaOperacao(arquivo_jff=JFF, relatorio_pdf=b"%PDF-1.4\n")
    recebido = {}

    def falsa_concatenacao(jff1, jff2, alfabeto1=None, alfabeto2=None):
        recebido.update(
            jff1=jff1,
            jff2=jff2,
            alfabeto1=alfabeto1,
            alfabeto2=alfabeto2,
        )
        return resposta_fake

    monkeypatch.setattr(operacoes_rotas, "concatenacao", falsa_concatenacao)

    resposta = cliente.post(
        "/operacoes/concatenacao",
        files={
            "arquivo1": ("primeiro.jff", JFF.encode("utf-8"), "application/xml"),
            "arquivo2": ("segundo.jff", JFF.encode("utf-8"), "application/xml"),
        },
        data={"alfabeto1": '["a","b"]', "alfabeto2": '["a","c"]'},
    )

    assert resposta.status_code == 200
    assert resposta.headers["content-type"] == "application/json"

    dados = resposta.json()
    assert dados["nome_base"] == "concatenacao"
    assert dados["arquivo_jff"] == JFF
    assert base64.b64decode(dados["relatorio_pdf"]) == b"%PDF-1.4\n"

    assert recebido == {
        "jff1": JFF.encode("utf-8"),
        "jff2": JFF.encode("utf-8"),
        "alfabeto1": '["a","b"]',
        "alfabeto2": '["a","c"]',
    }


@pytest.mark.parametrize("indice_invalido", [0, 1])
def test_concatenacao_jff_invalido_retorna_422(cliente, indice_invalido):
    arquivos = [JFF.encode("utf-8"), JFF.encode("utf-8")]
    arquivos[indice_invalido] = b"isto nao e um xml"

    resposta = cliente.post(
        "/operacoes/concatenacao",
        files={
            "arquivo1": ("primeiro.jff", arquivos[0], "application/xml"),
            "arquivo2": ("segundo.jff", arquivos[1], "application/xml"),
        },
    )

    assert resposta.status_code == 422
    assert resposta.json()["detail"]


def test_uniao_retorna_json_com_jff_e_pdf_base64(cliente, monkeypatch):
    resposta_fake = RespostaOperacao(arquivo_jff=JFF, relatorio_pdf=b"%PDF-1.4\n")
    recebido = {}

    def falsa_uniao(jff1, jff2, alfabeto1=None, alfabeto2=None):
        recebido.update(
            jff1=jff1,
            jff2=jff2,
            alfabeto1=alfabeto1,
            alfabeto2=alfabeto2,
        )
        return resposta_fake

    monkeypatch.setattr(operacoes_rotas, "uniao", falsa_uniao)

    resposta = cliente.post(
        "/operacoes/uniao",
        files={
            "arquivo1": ("primeiro.jff", JFF.encode("utf-8"), "application/xml"),
            "arquivo2": ("segundo.jff", JFF.encode("utf-8"), "application/xml"),
        },
        data={"alfabeto1": '["a","b"]', "alfabeto2": '["a","c"]'},
    )

    assert resposta.status_code == 200
    assert resposta.headers["content-type"] == "application/json"

    dados = resposta.json()
    assert dados["nome_base"] == "uniao"
    assert dados["arquivo_jff"] == JFF
    assert base64.b64decode(dados["relatorio_pdf"]) == b"%PDF-1.4\n"

    assert recebido == {
        "jff1": JFF.encode("utf-8"),
        "jff2": JFF.encode("utf-8"),
        "alfabeto1": '["a","b"]',
        "alfabeto2": '["a","c"]',
    }


@pytest.mark.skipif(
    shutil.which("pdflatex") is None,
    reason="pdflatex não está disponível no PATH.",
)
def test_uniao_retorna_json_real(cliente):
    resposta = cliente.post(
        "/operacoes/uniao",
        files={
            "arquivo1": ("primeiro.jff", JFF.encode("utf-8"), "application/xml"),
            "arquivo2": ("segundo.jff", JFF.encode("utf-8"), "application/xml"),
        },
    )

    assert resposta.status_code == 200

    dados = resposta.json()
    assert dados["nome_base"] == "uniao"
    assert base64.b64decode(dados["relatorio_pdf"]).startswith(b"%PDF")

    automato = converter_jff_para_automato(dados["arquivo_jff"])
    assert automato.estado_inicial.nome == "q0"
    assert len([t for t in automato.transicoes if t.simbolo is None]) == 2


@pytest.mark.parametrize("indice_invalido", [0, 1])
def test_uniao_jff_invalido_retorna_422(cliente, indice_invalido):
    arquivos = [JFF.encode("utf-8"), JFF.encode("utf-8")]
    arquivos[indice_invalido] = b"isto nao e um xml"

    resposta = cliente.post(
        "/operacoes/uniao",
        files={
            "arquivo1": ("primeiro.jff", arquivos[0], "application/xml"),
            "arquivo2": ("segundo.jff", arquivos[1], "application/xml"),
        },
    )

    assert resposta.status_code == 422
    assert resposta.json()["detail"]
