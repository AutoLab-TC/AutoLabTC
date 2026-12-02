"""DTO com os arquivos gerados por uma operação sobre autômatos.

Encapsula o .jff do autômato resultante e o relatório PDF com as
etapas intermediárias, e os empacota em um arquivo .zip para
download no frontend.
"""

from base64 import b64encode
from dataclasses import dataclass
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile


@dataclass
class RespostaOperacao:
    """Arquivos de saída de uma operação sobre autômatos.

    Atributos:
        arquivo_jff: Conteúdo XML do arquivo .jff com o autômato resultante.
        relatorio_pdf: Conteúdo binário do relatório PDF com as etapas.
    """

    arquivo_jff: str
    relatorio_pdf: bytes

    def pdf_em_base64(self) -> str:
        """Retorna o conteúdo binário do relatório PDF codificado em Base64."""
        return b64encode(self.relatorio_pdf).decode("ascii")

