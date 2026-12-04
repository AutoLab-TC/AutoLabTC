import base64

from api.nucleo.dto.resposta_operacao import RespostaOperacao


def test_pdf_em_base64_retorna_string_decodificavel():
    pdf_bytes = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\nconteudo binario"
    resposta = RespostaOperacao(
        arquivo_jff="<structure/>",
        relatorio_pdf=pdf_bytes,
    )

    codificado = resposta.pdf_em_base64()

    assert isinstance(codificado, str)
    assert codificado.isascii()
    assert base64.b64decode(codificado) == pdf_bytes
