import "./painel-importacao.css";
import { useState } from "react";
import ZonaDeDrop from "./zona-de-drop";

interface SlotImportacao {
  arquivo: File | null;
  erro: string | null;
}

function criarSlot(): SlotImportacao {
  return { arquivo: null, erro: null };
}

interface PainelImportacaoProps {
  quantidadeSlots: number;
  onArquivoSelecionado: (posicao: number, arquivo: File | null) => void;
}

function PainelImportacao({ quantidadeSlots, onArquivoSelecionado }: PainelImportacaoProps) {
  const slotsIniciais = Array.from({ length: quantidadeSlots }, criarSlot);
  const [slots, setSlots] = useState<SlotImportacao[]>(slotsIniciais);

  function selecionar(posicao: number, arquivo: File | null): void {
    const erro = arquivo
      ? (arquivo.name.toLowerCase().endsWith(".jff") && arquivo.size <= 1024 * 1024
          ? null
          : !arquivo.name.toLowerCase().endsWith(".jff")
            ? `"${arquivo.name}" não é um arquivo .jff.`
            : `"${arquivo.name}" é maior que 1 MB.`)
      : null;

    setSlots((slotsAtuais) =>
      slotsAtuais.map((slot, indice) =>
        indice === posicao ? { arquivo: erro ? null : arquivo, erro } : slot,
      ),
    );
    onArquivoSelecionado(posicao, erro ? null : arquivo);
  }

  return (
    <section className="painel-importacao">
      <ul>
        {slots.map((slot, posicao) => (
          <li key={posicao}>
            <h2>Autômato {posicao + 1}</h2>
            <ZonaDeDrop
              onArquivoSelecionado={(arquivo) => selecionar(posicao, arquivo)}
              label="Importar .jff"
            />
            {slot.erro && <p role="status">{slot.erro}</p>}
          </li>
        ))}
      </ul>
    </section>
  );
}

export default PainelImportacao;
