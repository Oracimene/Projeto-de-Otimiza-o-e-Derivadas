import { useState } from "react";
import { criarAnalise } from "../api.js";
import { CAMPOS, validar, valoresPadrao } from "../validar.js";

export default function Formulario({ aoCalcular }) {
  const [valores, setValores] = useState(valoresPadrao());
  const [erros, setErros] = useState({});
  const [erroServidor, setErroServidor] = useState("");
  const [calculando, setCalculando] = useState(false);

  async function enviar(evento) {
    evento.preventDefault();
    setErroServidor("");
    const { erros: novosErros, entradas } = validar(valores);
    setErros(novosErros);
    if (Object.keys(novosErros).length > 0) return;

    setCalculando(true);
    try {
      aoCalcular(await criarAnalise(entradas));
    } catch (erro) {
      setErroServidor(erro.message);
    } finally {
      setCalculando(false);
    }
  }

  return (
    <form className="painel" onSubmit={enviar} noValidate>
      <h2>Dados do estúdio</h2>
      {CAMPOS.map((c) => (
        <div className="campo" key={c.nome}>
          <label htmlFor={c.nome}>{c.rotulo}</label>
          <div className="entrada">
            <input
              id={c.nome}
              type="text"
              inputMode="decimal"
              value={valores[c.nome]}
              onChange={(e) => setValores({ ...valores, [c.nome]: e.target.value })}
              aria-invalid={Boolean(erros[c.nome])}
            />
            <span className="unidade">{c.unidade}</span>
          </div>
          {erros[c.nome] && <p className="erro-campo">{erros[c.nome]}</p>}
        </div>
      ))}
      {erroServidor && <p className="alerta">{erroServidor}</p>}
      <button className="botao-verde" type="submit" disabled={calculando}>
        {calculando ? "Calculando..." : "Calcular"}
      </button>
    </form>
  );
}
