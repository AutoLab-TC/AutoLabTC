import './painel-selecao.css'

export const QUANTIDADE_POR_OPERACAO: Record<string, number> = {
  complemento: 1,
  uniao: 2,
};

export function obterQuantidadeSlots(operacao: string): number {
  return QUANTIDADE_POR_OPERACAO[operacao] ?? 1;
}

interface PainelSelecaoProps {
  valor: string;
  onSelecionar: (valor: string) => void;
}

function PainelSelecao({ valor, onSelecionar }: PainelSelecaoProps) {
  return (
    <section className="painel-selecao">
      <h2>Operações</h2>

      <div className="botao-selecao">
        <select name="selecao" id="selecao" value={valor} onChange={(e) => onSelecionar(e.target.value)}>
          <option value="">Selecionar Operação</option>
          <option value="complemento">Complemento</option>
          <option value="uniao">União</option>
        </select>
      </div>

    </section>
  )
}

export default PainelSelecao;
