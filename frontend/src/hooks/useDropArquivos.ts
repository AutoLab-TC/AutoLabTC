import { useState, useCallback, useRef } from "react";

const TAMANHO_MAXIMO_BYTES = 1024 * 1024; // 1MB
const EXTENSAO_PERMITIDA = ".jff";

function validarArquivo(arquivo: File): string | null {
  if (!arquivo.name.toLowerCase().endsWith(EXTENSAO_PERMITIDA)) {
    return `"${arquivo.name}" não é um arquivo .jff.`;
  }

  if (arquivo.size > TAMANHO_MAXIMO_BYTES) {
    return `"${arquivo.name}" é maior que 1 MB.`;
  }

  return null;
}

export function useDropArquivos(onArquivoSelecionado: (arquivo: File | null) => void) {
  const [isDragging, setIsDragging] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [arquivoNome, setArquivoNome] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleDragOver = useCallback((evento: React.DragEvent) => {
    evento.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((evento: React.DragEvent) => {
    evento.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((evento: React.DragEvent) => {
    evento.preventDefault();
    setIsDragging(false);

    const arquivo = evento.dataTransfer.files?.[0] ?? null;
    processarArquivo(arquivo);
  }, []);

  const handleSelecionarManual = useCallback(
    (evento: React.ChangeEvent<HTMLInputElement>) => {
      const arquivo = evento.target.files?.[0] ?? null;
      evento.target.value = "";
      processarArquivo(arquivo);
    },
    []
  );

  function processarArquivo(arquivo: File | null) {
    setErro(null);

    if (!arquivo) {
      setArquivoNome(null);
      onArquivoSelecionado(null);
      return;
    }

    const erroValidacao = validarArquivo(arquivo);
    if (erroValidacao) {
      setErro(erroValidacao);
      setArquivoNome(null);
      onArquivoSelecionado(null);
      return;
    }

    setArquivoNome(arquivo.name);
    onArquivoSelecionado(arquivo);
  }

  function abrirInput() {
    inputRef.current?.click();
  }

  return {
    isDragging,
    erro,
    arquivoNome,
    inputRef,
    handleDragOver,
    handleDragLeave,
    handleDrop,
    handleSelecionarManual,
    abrirInput,
  };
}
