import {
  CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { brl, eixo } from "../formatar.js";

const estiloTooltip = { background: "#171a21", border: "1px solid #2e4157", color: "#c7d5e0" };

function Grafico({ dados, chaveY, titulo, nomeY, linhas = [], tipo = "monotone", dominioX }) {
  return (
    <div className="grafico">
      <h3>{titulo}</h3>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={dados} margin={{ top: 16, right: 24, left: 8, bottom: 16 }}>
          <CartesianGrid stroke="#2e4157" strokeDasharray="3 3" />
          <XAxis dataKey="t" type="number" domain={dominioX} stroke="#8f98a0"
                 label={{ value: "meses", position: "insideBottom", offset: -8, fill: "#8f98a0" }} />
          <YAxis stroke="#8f98a0" tickFormatter={eixo} width={64} domain={["auto", "auto"]} />
          <Tooltip contentStyle={estiloTooltip} labelFormatter={(t) => `${Number(t).toFixed(1)} meses`}
                   formatter={(v) => [brl(v), nomeY]} />
          <Line type={tipo} dataKey={chaveY} stroke="#66c0f4" strokeWidth={2} dot={tipo === "linear"} isAnimationActive={false} />
          {linhas.map((l) => (
            <ReferenceLine key={l.rotulo} x={l.x} stroke={l.cor} strokeDasharray="5 4"
                           label={{ value: l.rotulo, fill: l.cor, position: "top", fontSize: 12 }} />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export default function Graficos({ entradas, resultado }) {
  const linhas = [{ x: resultado.T_otimo, cor: "#a4d007", rotulo: "T* (ótimo)" }];
  if (Math.abs(entradas.prazo - resultado.T_otimo) > 0.5) {
    linhas.push({ x: entradas.prazo, cor: "#e8a33d", rotulo: "plano" });
  }
  return (
    <div className="painel">
      <h2>Gráficos</h2>
      <Grafico dados={resultado.curva_rho} chaveY="rho" nomeY="Potencial mínimo" dominioX={[6, 120]}
               titulo="Potencial de mercado mínimo, ρ_min(T), em R$/mês" linhas={linhas} />
      <Grafico dados={resultado.curva_lucro_minimo} chaveY="valor" nomeY="Capital a recuperar" tipo="linear"
               dominioX={[0, "dataMax"]} titulo="Capital acumulado a recuperar, L_min(t), em R$" />
      <GraficoEquipes entradas={entradas} />
    </div>
  );
}

function GraficoEquipes({ entradas }) {
  const dados = Array.from({ length: 115 }, (_, i) => {
    const t = i + 6;
    const q = 1 - Math.exp(-entradas.beta * t);
    const A = entradas.custos_pontuais + entradas.custo_pos * entradas.meses_pos;
    const linha = { t };
    for (const n of [3, 5, 10]) {
      const B = n * entradas.custo_dev + entradas.custos_fixos;
      linha[`N${n}`] = entradas.k * (B * t + A) / q;
    }
    return linha;
  });
  return (
    <div className="grafico">
      <h3>Equipe e potencial mínimo: N = 3, 5 e 10</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={dados} margin={{ top: 16, right: 24, left: 8, bottom: 16 }}>
          <CartesianGrid stroke="#2e4157" strokeDasharray="3 3" />
          <XAxis dataKey="t" type="number" domain={[6, 120]} stroke="#8f98a0"
                 label={{ value: "prazo T (meses)", position: "insideBottom", offset: -8, fill: "#8f98a0" }} />
          <YAxis stroke="#8f98a0" tickFormatter={eixo} width={64} domain={["auto", "auto"]} />
          <Tooltip contentStyle={estiloTooltip} labelFormatter={(t) => `${Number(t).toFixed(0)} meses`}
                   formatter={(v, nome) => [brl(v), `${nome} desenvolvedores`]} />
          <Line type="monotone" dataKey="N3" name="N=3" stroke="#a4d007" strokeWidth={2} dot={false} isAnimationActive={false} />
          <Line type="monotone" dataKey="N5" name="N=5" stroke="#66c0f4" strokeWidth={2} dot={false} isAnimationActive={false} />
          <Line type="monotone" dataKey="N10" name="N=10" stroke="#e8a33d" strokeWidth={2} dot={false} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
      <p className="suave">Mantém custos, beta e k do cenário atual; muda apenas o tamanho da equipe. Use como comparação de sensibilidade, não como previsão de vendas.</p>
    </div>
  );
}
