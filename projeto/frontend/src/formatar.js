// Formatação de números no padrão brasileiro.

export const numero = (x, casas = 2) =>
  Number(x).toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });

export const brl = (x) => `R$ ${numero(x, 2)}`;

// Valores grandes em texto corrido: "R$ 87,6 mil", "R$ 1,25 milhão".
export function abreviar(x) {
  const v = Math.abs(x);
  if (v >= 2e6) return `R$ ${numero(x / 1e6, 2)} milhões`;
  if (v >= 1e6) return `R$ ${numero(x / 1e6, 2)} milhão`;
  if (v >= 1e3) return `R$ ${numero(x / 1e3, 1)} mil`;
  return brl(x);
}

// Versão curta para os eixos dos gráficos.
export const eixo = (x) =>
  x === 0 ? "0" : Math.abs(x) >= 1e6 ? `${numero(x / 1e6, 1)} mi` : `${numero(x / 1e3, 0)} mil`;

// Números pequenos (como 0,00005) em notação científica, para não aparecerem como zero.
export const pequeno = (x) =>
  Math.abs(x) >= 0.01 || x === 0 ? numero(x, 4) : x.toExponential(2).replace(".", ",").replace("e", " × 10^").replace("^+", "^");

export const dataHora = (iso) => new Date(iso).toLocaleString("pt-BR");
