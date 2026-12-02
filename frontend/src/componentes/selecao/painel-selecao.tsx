import './painel-selecao.css'
import { QUANTIDADE_POR_OPERACAO, obterQuantidadeSlots } from "../../utils/quantidade-por-operacao";

export { QUANTIDADE_POR_OPERACAO, obterQuantidadeSlots };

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
          <option value="concatenacao">Concatenação</option>
        </select>
      </div>

    </section>
  )
}

export default PainelSelecao;
