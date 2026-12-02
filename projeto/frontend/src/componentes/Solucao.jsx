import Formula from "./Formula.jsx";
import { brl, numero } from "../formatar.js";

// Seção "Como a solução foi escolhida": ponto ótimo e justificativa matemática.
export default function Solucao({ resultado: r }) {
  const interior = r.posicao === "interior";
  return (
    <div className="painel">
      <h2>Como a solução foi escolhida</h2>
      <ol className="passos">
        <li>
          <strong>Função objetivo.</strong> Minimizamos o potencial mensal mínimo para o projeto se pagar,
          com B = {brl(r.B)} por mês e A = {brl(r.A_tot)}, no domínio de 6 a 120 meses.
          <Formula latex={String.raw`\rho_{\min}(T)=\frac{k\,(B\,T+A)}{1-e^{-\beta T}},\qquad T\in[6,\,120]`} />
        </li>
        <li>
          <strong>1º critério.</strong> A derivada tem o sinal de N(T). Como N é estritamente crescente,
          com N(0) &lt; 0 e N(T) → B &gt; 0, ela tem uma única raiz, e a derivada muda de negativa para positiva.
          <Formula latex={String.raw`N(T)=B\left(1-e^{-\beta T}\right)-\beta\,(B\,T+A)\,e^{-\beta T}`} />
        </li>
        <li>
          <strong>Ponto crítico.</strong> A raiz tem forma fechada pela função W de Lambert:
          <Formula latex={String.raw`T^{*}=\frac{1}{\beta}\left[-W_{-1}\!\left(-e^{-c}\right)-c\right],\qquad c=1+\frac{\beta A}{B}`} />
          Para os seus dados, T* = <strong>{numero(r.T_cont)} meses</strong>.
          {!interior && (
            <> Esse valor está fora do domínio, e como a função é monótona nele, o ótimo fica na fronteira,
            em T = <strong>{numero(r.T_otimo)} meses</strong>.</>
          )}
        </li>
        <li>
          <strong>2º critério.</strong> No ponto ótimo, ρ″ = {numero(r.g2_otimo, 3)}{" "}
          {r.g2_otimo > 0 ? "(positiva: é um mínimo)." : "(não positiva)."}
        </li>
        <li>
          <strong>Fronteira.</strong> ρ_min(6) = {brl(r.rho_tmin)}, ρ_min(120) = {brl(r.rho_tmax)} e
          ρ_min(T*) = {brl(r.rho_otimo)}; o ótimo é o menor dos valores.
        </li>
        <li>
          <strong>Concavidade.</strong> A menor ρ″ no domínio é {numero(r.g2_min, 3)}
          {r.g2_min > 0 ? ": a função é convexa em todo o domínio." : ": há trecho não convexo."}
        </li>
        <li>
          <strong>Comparação com o plano.</strong> O prazo de {numero(r.prazo, 0)} meses exige um potencial de{" "}
          {brl(r.rho_plano)}/mês, {numero(r.excesso * 100, 1)}% acima do ótimo.
        </li>
      </ol>
    </div>
  );
}
