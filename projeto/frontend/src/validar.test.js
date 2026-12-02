import { describe, expect, it } from "vitest";
import { validar, valoresPadrao } from "./validar.js";

describe("validar", () => {
  it("aceita os valores padrão e converte para número", () => {
    const { erros, entradas } = validar(valoresPadrao());
    expect(erros).toEqual({});
    expect(entradas.n_devs).toBe(3);
    expect(entradas.prazo).toBe(36);
    expect(entradas.beta).toBe(0.05);
  });

  it("aceita vírgula como separador decimal", () => {
    const { erros, entradas } = validar({ ...valoresPadrao(), beta: "0,02" });
    expect(erros).toEqual({});
    expect(entradas.beta).toBe(0.02);
  });

  it.each([
    ["n_devs", "2"],
    ["n_devs", "11"],
    ["n_devs", "3.5"],
    ["beta", "0"],
    ["k", "-0.1"],
    ["taxa_plataforma", "1"],
    ["custo_dev", "0"],
    ["prazo", "3"],
    ["prazo", "121"],
    ["custos_fixos", "abc"],
    ["custos_pontuais", ""],
  ])("rejeita %s = %s", (campo, valor) => {
    const { erros } = validar({ ...valoresPadrao(), [campo]: valor });
    expect(erros[campo]).toBeTruthy();
  });
});
