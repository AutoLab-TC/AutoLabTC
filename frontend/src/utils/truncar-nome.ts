const LIMITE_NOME = "Selecionar Arquivo".length;

export function truncarNome(nome: string): string {
  return nome.length <= LIMITE_NOME ? nome : `${nome.slice(0, LIMITE_NOME)}...`;
}
