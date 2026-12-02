import Graficos from "./Graficos.jsx";
import Solucao from "./Solucao.jsx";
import { abreviar, brl, numero, pequeno } from "../formatar.js";

const NOMES = {
  beta: "β (saturação da qualidade)",
  A: "A (custos pontuais)",
  s: "s (custo por dev)",
  N: "N (número de devs)",
  F: "F (custos fixos)",
};

function Resposta({ entradas, resultado: r }) {
  const reducao = (1 - r.rho_otimo / r.rho_plano) * 100;
  const noOtimo = Math.abs(r.excesso) < 0.005;
  return (
    <div className="painel destaque">
      <h2>Resposta do sistema</h2>
      <p>
        Para um desenvolvimento de <strong>{numero(r.prazo, 0)} meses</strong> (equipe de {entradas.n_devs} devs,
        custo total de <strong>{abreviar(r.C_plano)}</strong>), você precisa faturar{" "}
        <strong>{abreviar(r.R0_plano)} líquidos por mês já no lançamento</strong>, o que soma{" "}
        <strong>cerca de {abreviar(r.bruta_plano)} em receita bruta</strong> ao longo da vida do jogo.
      </p>
      {r.posicao === "interior" ? (
        <p>
          {noOtimo ? (
            <>O prazo planejado já está praticamente no ótimo, de <strong>{numero(r.T_otimo, 1)} meses</strong>.</>
          ) : (
            <>
              O prazo ótimo é de <strong>{numero(r.T_otimo, 1)} meses</strong>: nele, o potencial de mercado
              mínimo cai de {abreviar(r.rho_plano)} para {abreviar(r.rho_otimo)} por mês ({numero(-reducao, 0)}%).
            </>
          )}
        </p>
      ) : (
        <p>
          Para os custos informados, o potencial mínimo só {r.posicao === "fronteira inferior" ? "cresce" : "diminui"}{" "}
          com o prazo no intervalo permitido (T* contínuo = {numero(r.T_cont, 1)} meses). O melhor prazo é{" "}
          <strong>{numero(r.T_otimo, 0)} meses</strong>, no limite {r.posicao === "fronteira inferior" ? "inferior" : "superior"}{" "}
          do domínio, com potencial mínimo de <strong>{abreviar(r.rho_otimo)} por mês</strong>.
        </p>
      )}
      <p className="suave">
        Na aba Comparação, veja esta meta ao lado de receitas reportadas e estimativas públicas de jogos indie. Os
        dados têm períodos e escopos diferentes; o resultado é uma régua do que o projeto exige, não uma previsão de lucro.
      </p>
    </div>
  );
}

function Metricas({ resultado: r }) {
  const cartoes = [
    ["Caixa necessário no ciclo", brl(r.C_plano)],
    ["Faturamento mínimo no lançamento", `${brl(r.R0_plano)}/mês`],
    ["Receita bruta vitalícia mínima", brl(r.bruta_plano)],
    ["Potencial mínimo (plano)", `${brl(r.rho_plano)}/mês`],
    ["Prazo ótimo T*", `${numero(r.T_otimo)} meses`],
    ["Excesso do plano sobre o ótimo", `${numero(r.excesso * 100, 1)}%`],
  ];
  return (
    <div className="metricas">
      {cartoes.map(([rotulo, valor]) => (
        <div className="metrica" key={rotulo}>
          <span className="rotulo">{rotulo}</span>
          <span className="valor">{valor}</span>
        </div>
      ))}
    </div>
  );
}

function Sensibilidade({ resultado: r }) {
  const linhas = Object.entries(r.sensibilidade);
  if (linhas.length === 0) return null;
  return (
    <div className="painel">
      <h2>Sensibilidade do prazo ótimo</h2>
      <table>
        <thead>
          <tr><th>Parâmetro</th><th>Derivada de T*</th><th>Elasticidade</th></tr>
        </thead>
        <tbody>
          {linhas.map(([nome, v]) => (
            <tr key={nome}>
              <td>{NOMES[nome]}</td>
              <td>{pequeno(v.derivada)} meses por unidade</td>
              <td>{numero(v.elasticidade, 3)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="suave">
        A elasticidade é a variação percentual de T* para 1% de variação do parâmetro. k e f não alteram T*.
      </p>
    </div>
  );
}

export default function Resultado({ analise }) {
  const { entradas, resultado } = analise;
  return (
    <>
      <Resposta entradas={entradas} resultado={resultado} />
      <Metricas resultado={resultado} />
      <Graficos entradas={entradas} resultado={resultado} />
      <Sensibilidade resultado={resultado} />
      <Solucao resultado={resultado} />
    </>
  );
}
