import { useEffect, useState } from "react";
import { excluirAnalise, importarAnalises, listarAnalises, urlExportar } from "../api.js";
import { brl, dataHora, numero } from "../formatar.js";

export default function Historico({ aoAbrir }) {
  const [analises, setAnalises] = useState(null);
  const [erro, setErro] = useState("");
  const [aviso, setAviso] = useState("");

  async function carregar() {
    try {
      setAnalises(await listarAnalises());
      setErro("");
    } catch (e) {
      setErro(e.message);
    }
  }

  useEffect(() => {
    carregar();
  }, []);

  async function excluir(id) {
    try {
      await excluirAnalise(id);
      carregar();
    } catch (e) {
      setErro(e.message);
    }
  }

  async function importar(evento) {
    const arquivo = evento.target.files[0];
    evento.target.value = "";
    if (!arquivo) return;
    const formato = arquivo.name.toLowerCase().endsWith(".json") ? "json" : "csv";
    try {
      const r = await importarAnalises(formato, await arquivo.text());
      const falhas = r.erros.map((x) => `linha ${x.linha}: ${x.erro}`).join("; ");
      setAviso(`${r.importadas} análise(s) importada(s)${falhas ? `. Com erro: ${falhas}` : "."}`);
      setErro("");
      carregar();
    } catch (e) {
      setAviso("");
      setErro(e.message);
    }
  }

  return (
    <div className="painel">
      <h2>Histórico de análises</h2>
      <div className="barra">
        <a className="botao-azul" href={urlExportar("csv")}>Exportar CSV</a>
        <a className="botao-azul" href={urlExportar("json")}>Exportar JSON</a>
        <label className="botao-azul">
          Importar arquivo
          <input type="file" accept=".csv,.json" onChange={importar} hidden />
        </label>
      </div>
      {erro && <p className="alerta">{erro}</p>}
      {aviso && <p className="aviso">{aviso}</p>}
      {analises === null && !erro && <p className="suave">Carregando...</p>}
      {analises && analises.length === 0 && <p className="suave">Nenhuma análise salva ainda.</p>}
      {analises && analises.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>#</th><th>Data</th><th>Devs</th><th>Plano</th><th>T* (meses)</th>
              <th>Faturamento mínimo</th><th>Excesso</th><th></th>
            </tr>
          </thead>
          <tbody>
            {analises.map((a) => (
              <tr key={a.id}>
                <td>{a.id}</td>
                <td>{dataHora(a.criado_em)}</td>
                <td>{a.entradas.n_devs}</td>
                <td>{numero(a.entradas.prazo, 0)} meses</td>
                <td>{numero(a.resumo.T_otimo)}</td>
                <td>{brl(a.resumo.R0_plano)}/mês</td>
                <td>{numero(a.resumo.excesso * 100, 1)}%</td>
                <td className="acoes">
                  <button className="botao-azul" onClick={() => aoAbrir(a.id)}>Abrir</button>
                  <button className="botao-cinza" onClick={() => excluir(a.id)}>Excluir</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
