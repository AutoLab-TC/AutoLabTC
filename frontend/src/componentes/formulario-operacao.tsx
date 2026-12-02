import BotaoPrincipal from "./botao-principal";
import "./formulario-operacao.css";
import PainelImportacao from "./importacao/painel-importacao";
import PainelSelecao, { obterQuantidadeSlots } from "./selecao/painel-selecao";
import { useFormularioOperacao } from "../hooks/useFormularioOperacao";
//import abrirPdfIcone from "../assets/abrir-pdf.svg";
import baixarAutomatoIcone from "../assets/automato-baixar.svg";

function FormularioOperacao() {
  const {
    state,
    handleSelecionarOperacao,
    handleSelecionarArquivo,
    handleEnviar,
    handleDownload,
    handleAbrirPdf,
  } = useFormularioOperacao();

  const quantidadeSlots = state.operacao
    ? obterQuantidadeSlots(state.operacao)
    : 0;

  return (
    <article className="formulario-operacao">
      <div className="paineis-container">
        {state.operacao && (
          <PainelImportacao
            key={state.operacao}
            quantidadeSlots={quantidadeSlots}
            onArquivoSelecionado={handleSelecionarArquivo}
          />
        )}

        <PainelSelecao
          valor={state.operacao}
          onSelecionar={handleSelecionarOperacao}
        />
      </div>
      <div className="botao-gerar-automato">
        {!state.urlJff && !state.urlPdf && (
          <BotaoPrincipal
            label="Gerar Autômato"
            disabled={state.enviando || !state.arquivo}
            onClick={handleEnviar}
            className="gerar-automato"
          />
        )}

        {(state.urlJff || state.urlPdf) && (
          <div className="botoes-baixar-abrir">
            <BotaoPrincipal
              label="Baixar autômato"
              onClick={handleDownload}
              className="baixar-automato"
              icon={<img src={baixarAutomatoIcone} alt="" aria-hidden="true" />}
            />

            <BotaoPrincipal
              label="Abrir PDF"
              onClick={handleAbrirPdf}
              className="abrir-pdf"
              //icon={<img src={abrirPdfIcone} alt="" aria-hidden="true" />}
            />
          </div>
        )}

        {state.erro && <p role="status">{state.erro}</p>}
      </div>
    </article>
  );
}

export default FormularioOperacao;
