import "./zona-de-drop.css";
import { useDropArquivos } from "../../hooks/useDropArquivos";
import { truncarNome } from "../../utils/truncar-nome";

interface ZonaDeDropProps {
  onArquivoSelecionado: (arquivo: File | null) => void;
  label?: string;
}

function ZonaDeDrop({ onArquivoSelecionado, label = "Importar .jff" }: ZonaDeDropProps) {
  const {
    isDragging,
    erro,
    arquivoNome,
    inputRef,
    handleDragOver,
    handleDragLeave,
    handleDrop,
    handleSelecionarManual,
    abrirInput,
  } = useDropArquivos(onArquivoSelecionado);

  return (
    <section
      className={`zona-de-drop ${isDragging ? "ativo" : ""}`}
      onClick={abrirInput}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      role="button"
      tabIndex={0}
      aria-label={label}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".jff"
        onChange={handleSelecionarManual}
        hidden
      />
      {arquivoNome ? (
        <span className="zona-nome-arquivo">{truncarNome(arquivoNome)}</span>
      ) : (
        <span className="zona-label">{label}</span>
      )}
      {erro && <p role="status" className="zona-erro">{erro}</p>}
    </section>
  );
}

export default ZonaDeDrop;
