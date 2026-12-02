import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import Formulario from "./Formulario.jsx";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe("Formulario", () => {
  it("mostra o erro do campo e não chama a API quando N é inválido", () => {
    const fetchFalso = vi.fn();
    vi.stubGlobal("fetch", fetchFalso);
    render(<Formulario aoCalcular={() => {}} />);
    fireEvent.change(screen.getByLabelText(/Número de devs/), { target: { value: "2" } });
    fireEvent.click(screen.getByRole("button", { name: "Calcular" }));
    expect(screen.getByText("Deve ser no mínimo 3.")).toBeTruthy();
    expect(fetchFalso).not.toHaveBeenCalled();
  });

  it("envia os dados e entrega o resultado quando tudo está válido", async () => {
    const analise = { id: 1, entradas: {}, resultado: {} };
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: true, status: 201, json: async () => analise }));
    const aoCalcular = vi.fn();
    render(<Formulario aoCalcular={aoCalcular} />);
    fireEvent.click(screen.getByRole("button", { name: "Calcular" }));
    await waitFor(() => expect(aoCalcular).toHaveBeenCalledWith(analise));
  });

  it("mostra mensagem clara quando a API está fora do ar", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("rede")));
    render(<Formulario aoCalcular={() => {}} />);
    fireEvent.click(screen.getByRole("button", { name: "Calcular" }));
    expect(await screen.findByText(/Não foi possível falar com a API/)).toBeTruthy();
  });
});
