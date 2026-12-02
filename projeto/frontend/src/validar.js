// Campos do formulário e validação. Os limites repetem as restrições do modelo (e da API).

export const CAMPOS = [
  { nome: "n_devs", rotulo: "Número de devs (N)", unidade: "pessoas", padrao: 3, min: 3, max: 10, inteiro: true },
  { nome: "custo_dev", rotulo: "Custo mensal por dev (s)", unidade: "R$/mês", padrao: 6000, min: 0, minExclusivo: true },
  { nome: "custos_fixos", rotulo: "Custos fixos mensais (F)", unidade: "R$/mês", padrao: 3000, min: 0 },
  { nome: "custos_pontuais", rotulo: "Arte, música e licenças (A)", unidade: "R$", padrao: 120000, min: 0 },
  { nome: "beta", rotulo: "Saturação da qualidade (β)", unidade: "1/mês", padrao: 0.05, min: 0, minExclusivo: true },
  { nome: "k", rotulo: "Decaimento da receita (k)", unidade: "1/mês", padrao: 0.1, min: 0, minExclusivo: true },
  { nome: "taxa_plataforma", rotulo: "Taxa da plataforma (f)", unidade: "0 a 1", padrao: 0.3, min: 0, max: 1, maxExclusivo: true },
  { nome: "custo_pos", rotulo: "Custo pós-lançamento (B_pós)", unidade: "R$/mês", padrao: 0, min: 0 },
  { nome: "meses_pos", rotulo: "Meses de custo pós-lançamento (D)", unidade: "meses", padrao: 0, min: 0 },
  { nome: "prazo", rotulo: "Prazo planejado (T)", unidade: "meses", padrao: 36, min: 6, max: 120 },
];

export const valoresPadrao = () => Object.fromEntries(CAMPOS.map((c) => [c.nome, String(c.padrao)]));

// Aceita vírgula ou ponto como separador decimal.
const converter = (texto) => (texto.trim() === "" ? NaN : Number(texto.trim().replace(",", ".")));

export function validar(valores) {
  const erros = {};
  const entradas = {};
  for (const c of CAMPOS) {
    const numero = converter(valores[c.nome] ?? "");
    if (!Number.isFinite(numero)) {
      erros[c.nome] = "Informe um número.";
    } else if (c.inteiro && !Number.isInteger(numero)) {
      erros[c.nome] = "Deve ser um número inteiro.";
    } else if (c.min !== undefined && (c.minExclusivo ? numero <= c.min : numero < c.min)) {
      erros[c.nome] = c.minExclusivo ? `Deve ser maior que ${c.min}.` : `Deve ser no mínimo ${c.min}.`;
    } else if (c.max !== undefined && (c.maxExclusivo ? numero >= c.max : numero > c.max)) {
      erros[c.nome] = c.maxExclusivo ? `Deve ser menor que ${c.max}.` : `Deve ser no máximo ${c.max}.`;
    } else {
      entradas[c.nome] = numero;
    }
  }
  return { erros, entradas };
}
