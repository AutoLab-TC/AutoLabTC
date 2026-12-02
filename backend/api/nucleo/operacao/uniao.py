"""Operação de união de autômatos finitos."""

from api.nucleo.automato_finito import AutomatoFinito
from api.nucleo.dto.etapa import Etapa
from api.nucleo.dto.resultado_operacao import ResultadoOperacao
from api.nucleo.estado import Estado
from api.nucleo.excecoes import OperacaoInvalidaError
from api.nucleo.transicao import Transicao

REF_UNIAO = "Sipser, Teorema 1.22 (Figura 1.24)"


def _copiar_com_prefixo(automato: AutomatoFinito, prefixo: str) -> AutomatoFinito:
    """Copia o autômato renomeando seus estados com o prefixo dado."""
    renomeados: dict[Estado, Estado] = {
        estado: Estado(
            nome=f"{prefixo}_{estado.nome}",
            inicial=estado.inicial,
            final=estado.final,
            x=estado.x,
            y=estado.y,
        )
        for estado in automato.estados
    }
    estado_inicial = (
        renomeados[automato.estado_inicial]
        if automato.estado_inicial is not None
        else None
    )
    return AutomatoFinito(
        estados=set(renomeados.values()),
        alfabeto=set(automato.alfabeto),
        transicoes=[
            Transicao(
                origem=renomeados[transicao.origem],
                simbolo=transicao.simbolo,
                destino=renomeados[transicao.destino],
            )
            for transicao in automato.transicoes
        ],
        estado_inicial=estado_inicial,
        estados_finais={renomeados[estado] for estado in automato.estados_finais},
    )


def uniao(automato1: AutomatoFinito, automato2: AutomatoFinito) -> ResultadoOperacao:
    """Une as linguagens de dois autômatos, retornando o AFN resultante e suas etapas."""
    try:
        automato1.validar()
    except ValueError as erro:
        raise OperacaoInvalidaError(f"O primeiro autômato é inválido: {erro}") from erro

    try:
        automato2.validar()
    except ValueError as erro:
        raise OperacaoInvalidaError(f"O segundo autômato é inválido: {erro}") from erro

    primeiro = _copiar_com_prefixo(automato1, "A1")
    segundo = _copiar_com_prefixo(automato2, "A2")

    etapas = [
        Etapa(
            titulo="Primeiro autômato de entrada",
            descricao=(
                "Este é o autômato N1, que reconhece a linguagem A1.\n"
                "Seus estados receberam o prefixo A1 para não se confundirem "
                "com os estados de N2 quando os dois forem juntados em uma "
                "única máquina.\n"
                "Por enquanto, N1 ainda tem seu próprio estado inicial e seus "
                "estados de aceitação F1.\n"
                f"Referência: {REF_UNIAO}."
            ),
            automato=primeiro.copiar(),
        ),
        Etapa(
            titulo="Segundo autômato de entrada",
            descricao=(
                "Este é o autômato N2, que reconhece a linguagem A2.\n"
                "Seus estados receberam o prefixo A2, ficando separados dos "
                "estados de N1.\n"
                "Ele também mantém aqui seu próprio estado inicial e seus "
                "estados de aceitação F2."
            ),
            automato=segundo.copiar(),
        ),
    ]

    novo_inicial = Estado(nome="q0", inicial=True, final=False)
    estados_finais = set(primeiro.estados_finais) | set(segundo.estados_finais)

    automato_combinado = AutomatoFinito(
        estados={novo_inicial} | primeiro.estados | segundo.estados,
        alfabeto=primeiro.alfabeto | segundo.alfabeto,
        transicoes=primeiro.transicoes + segundo.transicoes,
        estado_inicial=novo_inicial,
        estados_finais=estados_finais,
    )

    # Mantém os atributos inicial/final de cada Estado coerentes com os
    # campos estado_inicial e estados_finais do autômato combinado.
    for estado in automato_combinado.estados:
        estado.inicial = estado == novo_inicial
        estado.final = estado in estados_finais

    etapas.append(
        Etapa(
            titulo="Novo estado inicial e união dos autômatos",
            descricao=(
                "Para construir o AFN N da união, reunimos N1 e N2 em um "
                "mesmo autômato e criamos um novo estado inicial q0.\n"
                "Os antigos estados iniciais de N1 e N2 deixam de ser "
                "iniciais, e todos os estados de aceitação de N1 e N2 "
                "continuam sendo de aceitação (F = F1 U F2).\n"
                "O estado q0 ainda está isolado: falta ligá-lo a N1 e N2 "
                "para que a palavra possa seguir por um dos dois caminhos."
            ),
            automato=automato_combinado.copiar(),
        )
    )

    if primeiro.estado_inicial is None or segundo.estado_inicial is None:
        raise OperacaoInvalidaError(
            "Os autômatos de entrada precisam ter estado inicial definido."
        )

    automato_combinado.adicionar_transicao(
        Transicao(
            origem=novo_inicial,
            simbolo=None,
            destino=primeiro.estado_inicial,
        )
    )
    automato_combinado.adicionar_transicao(
        Transicao(
            origem=novo_inicial,
            simbolo=None,
            destino=segundo.estado_inicial,
        )
    )

    try:
        automato_combinado.validar()
    except ValueError as erro:
        raise OperacaoInvalidaError(
            f"A união produziu um autômato inválido: {erro}"
        ) from erro

    etapas.append(
        Etapa(
            titulo="Transições épsilon para N1 e N2",
            descricao=(
                "Ligamos o novo estado inicial q0 aos antigos estados "
                "iniciais de N1 e N2 usando duas setas épsilon.\n"
                "Como épsilon não consome nenhum símbolo da entrada, o "
                "autômato pode seguir para N1 ou para N2 logo no início, "
                "sem gastar letras da palavra.\n"
                "Na prática, o não determinismo permite que N 'adivinhe' "
                "qual das duas máquinas vai aceitar a entrada."
            ),
            automato=automato_combinado.copiar(),
        )
    )

    etapas.append(
        Etapa(
            titulo="Autômato final da união",
            descricao=(
                "Este é o autômato N do Teorema 1.22: começa em q0, escolhe "
                "via épsilon entre executar N1 ou N2 e aceita a palavra se "
                "pelo menos uma das duas máquinas chegar a um estado final.\n"
                "Portanto, a linguagem reconhecida por N é exatamente "
                "A1 U A2, mostrando que linguagens regulares são fechadas "
                "sob a união."
            ),
            automato=automato_combinado.copiar(),
        )
    )

    return ResultadoOperacao(
        automato_final=automato_combinado.copiar(),
        etapas=etapas,
    )
