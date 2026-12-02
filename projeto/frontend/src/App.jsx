import { useEffect, useState } from "react";
import { obterAnalise, saude } from "./api.js";
import Formulario from "./componentes/Formulario.jsx";
import Historico from "./componentes/Historico.jsx";
import Resultado from "./componentes/Resultado.jsx";
import Comparacao from "./componentes/Comparacao.jsx";

function Status() {
  const [estado, setEstado] = useState({ api: "...", banco: "..." });
  useEffect(() => {
    saude().then(setEstado).catch(() => setEstado({ api: "erro", banco: "erro" }));
  }, []);
  const ok = estado.api === "ok" && estado.banco === "ok";
  return (
    <span className={`status ${ok ? "ok" : "falha"}`} title={`API: ${estado.api} | Banco: ${estado.banco}`}>
      {ok ? "API e banco ativos" : "Serviço indisponível"}
    </span>
  );
}

export default function App() {
  const [aba, setAba] = useState("calculadora");
  const [analise, setAnalise] = useState(null);
  const [erro, setErro] = useState("");

  async function abrir(id) {
    try {
      setAnalise(await obterAnalise(id));
      setErro("");
      setAba("calculadora");
    } catch (e) {
      setErro(e.message);
    }
  }

  return (
    <>
      <header className="topo">
        <div className="topo-conteudo">
          <h1>Faturamento mínimo de um jogo indie</h1>
          <nav>
            <button className={aba === "calculadora" ? "ativa" : ""} onClick={() => setAba("calculadora")}>Calculadora</button>
            <button className={aba === "comparacao" ? "ativa" : ""} onClick={() => setAba("comparacao")}>Comparação</button>
            <button className={aba === "historico" ? "ativa" : ""} onClick={() => setAba("historico")}>Histórico</button>
          </nav>
          <Status />
        </div>
      </header>
      <main className="conteudo">
        {erro && <p className="alerta">{erro}</p>}
        {aba === "calculadora" ? (
          <div className="grade">
            <Formulario aoCalcular={setAnalise} />
            <div className="resultados">
              {analise ? (
                <Resultado analise={analise} />
              ) : (
                <div className="painel">
                  <h2>Quanto preciso faturar?</h2>
                  <p className="suave">
                    Informe os dados do estúdio e clique em Calcular. O sistema mostra o faturamento mínimo para o
                    projeto se pagar, o melhor prazo de desenvolvimento e a justificativa matemática.
                  </p>
                </div>
              )}
            </div>
          </div>
        ) : aba === "historico" ? (
          <Historico aoAbrir={abrir} />
        ) : (
          <Comparacao analise={analise} />
        )}
      </main>
    </>
  );
}
