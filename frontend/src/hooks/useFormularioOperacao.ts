import { useState } from "react";

export interface FormOperacaoState {
  operacao: string;
  arquivo: File | null;
  arquivos: (File | null)[];
  enviando: boolean;
  erro: string | null;
  urlDownload: string | null;
  urlJff: string | null;
  urlPdf: string | null;
  nomeBase: string | null;
}

export function useFormularioOperacao() {
  const [state, setState] = useState<FormOperacaoState>({
    operacao: "",
    arquivo: null,
    arquivos: [null],
    enviando: false,
    erro: null,
    urlDownload: null,
    urlJff: null,
    urlPdf: null,
    nomeBase: null,
  });

  function handleSelecionarOperacao(operacao: string) {
    setState((s) => ({
      ...s,
      operacao,
      arquivo: null,
      arquivos: [null],
      enviando: false,
      erro: null,
      urlDownload: null,
      urlJff: null,
      urlPdf: null,
      nomeBase: null,
    }));
  }

  function handleSelecionarArquivo(posicao: number, arquivo: File | null) {
    setState((s) => {
      const novosArquivos = [...s.arquivos];
      novosArquivos[posicao] = arquivo;

      return {
        ...s,
        arquivos: novosArquivos,
        arquivo: posicao === 0 ? arquivo : s.arquivo,
        erro: null,
        urlDownload: null,
        urlJff: null,
        urlPdf: null,
        nomeBase: null,
      };
    });
  }

  async function handleEnviar() {
    const { operacao, arquivos, enviando } = state;

    const arquivo = arquivos.find((a) => a !== null);

    if (!arquivo) {
      setState((s) => ({
        ...s,
        erro: "Selecione um arquivo .jff antes de gerar.",
      }));
      return;
    }

    if (enviando) return;

    setState((s) => ({ ...s, enviando: true, erro: null }));

    const formData = new FormData();
    formData.append("arquivo", arquivo);

    try {
      const resposta = await fetch(`/operacoes/${operacao}`, {
        method: "POST",
        body: formData,
      });

      if (!resposta.ok) {
        const texto = await resposta.text();

        setState((s) => ({
          ...s,
          enviando: false,
          erro: texto,
        }));
        return;
      }

      const blob = await resposta.blob();
      const url = URL.createObjectURL(blob);

      setState((s) => ({
        ...s,
        enviando: false,
        urlDownload: url,
      }));
    } catch {
      setState((s) => ({
        ...s,
        enviando: false,
        erro: "Erro ao comunicar com o backend",
      }));
    }
  }

  function handleDownload() {
    const { urlJff, nomeBase } = state;

    if (!urlJff || !nomeBase) return;

    const a = document.createElement("a");
    a.href = urlJff;
    a.download = `${nomeBase}.jff`;

    document.body.append(a);
    a.click();
    a.remove();
  }

  function handleAbrirPdf() {
    const { urlPdf } = state;

    if (!urlPdf) return;

    window.open(urlPdf, "_blank");
  }

  return {
    state,
    handleSelecionarOperacao,
    handleSelecionarArquivo,
    handleEnviar,
    handleDownload,
    handleAbrirPdf,
  };
}
