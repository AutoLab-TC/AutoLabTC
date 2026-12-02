export const QUANTIDADE_POR_OPERACAO: Record<string, number> = {
  complemento: 1,
  uniao: 2,
  concatenacao: 2,
};

export function obterQuantidadeSlots(operacao: string): number {
  return QUANTIDADE_POR_OPERACAO[operacao] ?? 1;
}
