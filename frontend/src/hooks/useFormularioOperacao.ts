import { useState } from "react";
import { obterQuantidadeSlots } from "../utils/quantidade-por-operacao";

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
    if (state.urlJff) URL.revokeObjectURL(state.urlJff);
    if (state.urlPdf) URL.revokeObjectURL(state.urlPdf);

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
    if (state.urlJff) URL.revokeObjectURL(state.urlJff);
    if (state.urlPdf) URL.revokeObjectURL(state.urlPdf);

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

    const quantidadeSlots =
      operacao ? obterQuantidadeSlots(operacao) : 0;

    const arquivosSelecionados = arquivos.slice(0, quantidadeSlots);

    if (arquivosSelecionados.some((a) => a === null)) {
      setState((s) => ({
        ...s,
        erro: "Selecione todos os arquivos .jff antes de gerar.",
      }));
      return;
    }

    if (enviando) return;

    setState((s) => ({ ...s, enviando: true, erro: null }));

    const formData = new FormData();

    if (quantidadeSlots === 1) {
      formData.append("arquivo", arquivosSelecionados[0]!);
    } else {
      arquivosSelecionados.forEach((arquivo, indice) => {
        formData.append(`arquivo${indice + 1}`, arquivo!);
      });
    }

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

      const data = await resposta.json();

      const jffBlob = new Blob([data.arquivo_jff], { type: "application/xml" });

      const binarioPdf = atob(data.relatorio_pdf);
      const bytesPdf = Uint8Array.from(binarioPdf, (c) => c.charCodeAt(0));
      const pdfBlob = new Blob([bytesPdf], { type: "application/pdf" });

      const urlJff = URL.createObjectURL(jffBlob);
      const urlPdf = URL.createObjectURL(pdfBlob);

      setState((s) => ({
        ...s,
        enviando: false,
        urlJff,
        urlPdf,
        nomeBase: data.nome_base,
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
