"""
Modelo matemático: faturamento mínimo necessário em função do prazo de desenvolvimento T.

Biblioteca usada: apenas SymPy (pip install sympy). Nenhuma outra é necessária.
Para testar:  python modelo_matematico.py

Modelo (R$ e meses):
    B = N*s + F                    queima mensal
    A_tot = A + B_pos*D            custos pontuais totais
    C(T) = B*T + A_tot             custo total a recuperar
    q(T) = 1 - exp(-beta*T)        qualidade
    rho_min(T) = k*C(T)/q(T)       função objetivo (minimizar em T)
"""
import sympy as sp

T_MIN, T_MAX = 6, 120  # domínio de T, em meses

# ---------------------------------------------------------------------------
# 1. O modelo em forma simbólica (SymPy)
# ---------------------------------------------------------------------------
T, B, A, beta, k = sp.symbols("T B A beta k", positive=True)

q = 1 - sp.exp(-beta * T)                       # qualidade q(T)
g = (B * T + A) / q                             # g(T) = C(T)/q(T)
rho = k * g                                     # função objetivo rho_min(T)
g1 = sp.diff(g, T)                              # 1ª derivada
g2 = sp.diff(g, T, 2)                           # 2ª derivada
N = B * (1 - sp.exp(-beta * T)) - beta * (B * T + A) * sp.exp(-beta * T)
F = B * (sp.exp(beta * T) - 1) - beta * (B * T + A)   # F = 0 equivale a N = 0

# T* em forma fechada (ramo -1 da função W de Lambert)
c = 1 + beta * A / B
T_estrela = (-sp.LambertW(-sp.exp(-c), -1) - c) / beta

# Sensibilidade de T* por derivação implícita de F(T, p) = 0:  dT*/dp = -F_p / F_T
dT_dp = {p: -sp.diff(F, p) / sp.diff(F, T) for p in (beta, A, B)}

# Versão numérica rápida de g'' para varrer o domínio
g2_numerica = sp.lambdify((T, B, A, beta), g2)


def verificar_identidades():
    """Confere no SymPy as identidades usadas na demonstração de T*."""
    e = sp.exp(-beta * T)
    return {
        "g'(T) = N(T) / (1 - e^(-beta T))^2": sp.simplify(g1 - N / q**2) == 0,
        "N'(T) = beta^2 (B T + A) e^(-beta T)": sp.simplify(sp.diff(N, T) - beta**2 * (B * T + A) * e) == 0,
        "N(0) = -beta A": sp.simplify(N.subs(T, 0) + beta * A) == 0,
    }


# ---------------------------------------------------------------------------
# 2. Análise de um cenário
# ---------------------------------------------------------------------------
def analisar(n_devs, custo_dev, custos_fixos, custos_pontuais, beta_v, k_v, taxa,
             custo_pos, meses_pos, prazo):
    """Devolve um dicionário com todos os resultados do modelo."""
    # Restrições do modelo
    if n_devs != int(n_devs) or not 3 <= n_devs <= 10:
        raise ValueError("N deve ser um inteiro entre 3 e 10.")
    if custo_dev <= 0:
        raise ValueError("s deve ser maior que zero.")
    if min(custos_fixos, custos_pontuais, custo_pos, meses_pos) < 0:
        raise ValueError("F, A, B_pos e D não podem ser negativos.")
    if beta_v <= 0 or k_v <= 0:
        raise ValueError("beta e k devem ser maiores que zero.")
    if not 0 <= taxa < 1:
        raise ValueError("a taxa da plataforma f deve estar em [0, 1).")
    if not T_MIN <= prazo <= T_MAX:
        raise ValueError(f"o prazo T deve estar entre {T_MIN} e {T_MAX} meses.")

    Bv = n_devs * custo_dev + custos_fixos
    Av = custos_pontuais + custo_pos * meses_pos
    v = {B: Bv, A: Av, beta: beta_v, k: k_v}

    def em(expr, t):                       # avalia uma expressão em T = t
        return float(expr.subs({**v, T: t}))

    # Ponto crítico (sem custos pontuais não há mínimo interno: o ótimo vai para T_MIN)
    t_cont = float(sp.re(T_estrela.subs(v).evalf(30))) if Av > 0 else 0.0
    t_otimo = min(max(t_cont, T_MIN), T_MAX)
    posicao = "interior" if T_MIN <= t_cont <= T_MAX else (
        "fronteira inferior" if t_cont < T_MIN else "fronteira superior")

    # Concavidade em todo o domínio (grade de 0,5 mês)
    grade = [T_MIN + 0.5 * i for i in range(int((T_MAX - T_MIN) / 0.5) + 1)]
    g2_min = k_v * min(g2_numerica(t, Bv, Av, beta_v) for t in grade)

    r = {
        "B": Bv, "A_tot": Av, "prazo": prazo,
        "C_plano": Bv * prazo + Av,
        "q_plano": em(q, prazo),
        "R0_plano": k_v * (Bv * prazo + Av),
        "bruta_plano": (Bv * prazo + Av) / (1 - taxa),
        "rho_plano": em(rho, prazo),
        "T_cont": t_cont, "T_otimo": t_otimo, "posicao": posicao,
        "C_otimo": Bv * t_otimo + Av,
        "R0_otimo": k_v * (Bv * t_otimo + Av),
        "bruta_otima": (Bv * t_otimo + Av) / (1 - taxa),
        "rho_otimo": em(rho, t_otimo),
        "g1_otimo": k_v * em(g1, t_otimo),
        "g2_otimo": k_v * em(g2, t_otimo),
        "rho_tmin": em(rho, T_MIN), "rho_tmax": em(rho, T_MAX),
        "g2_min": g2_min,
        "sens": {},
    }
    r["excesso"] = r["rho_plano"] / r["rho_otimo"] - 1

    # Sensibilidade de T* (analítica), no T* contínuo
    if Av > 0:
        dB = float(dT_dp[B].subs({**v, T: t_cont}))
        d = {
            "beta": float(dT_dp[beta].subs({**v, T: t_cont})),
            "A": float(dT_dp[A].subs({**v, T: t_cont})),
            "s": n_devs * dB, "N": custo_dev * dB, "F": dB,
        }
        valores = {"beta": beta_v, "A": custos_pontuais, "s": custo_dev, "N": n_devs, "F": custos_fixos}
        r["sens"] = {nome: (d[nome], d[nome] * valores[nome] / t_cont) for nome in d}

    # Curva L_min(t): capital acumulado a recuperar (A pontual diluído até T)
    def lucro_minimo(t):
        if t <= prazo:
            return (Bv + custos_pontuais / prazo) * t
        return Bv * prazo + custos_pontuais + custo_pos * min(t - prazo, meses_pos)

    instantes = [0, prazo / 4, prazo / 2, 3 * prazo / 4, prazo]
    if meses_pos > 0:
        instantes.append(prazo + meses_pos)
    r["curva"] = [(t, lucro_minimo(t)) for t in instantes]
    return r


# ---------------------------------------------------------------------------
# 3. Terminal simples para testar
# ---------------------------------------------------------------------------
def brl(x):
    return "R$ " + f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mostrar(r):
    print("\n--- PLANO (T = %g meses) ---" % r["prazo"])
    print("Queima mensal B:                       ", brl(r["B"]), "/mês")
    print("Custo total C(T):                      ", brl(r["C_plano"]))
    print("Qualidade q(T):                        ", f"{r['q_plano'] * 100:.1f}%")
    print("Faturamento líquido mínimo no lançam.: ", brl(r["R0_plano"]), "/mês")
    print("Receita bruta vitalícia mínima:        ", brl(r["bruta_plano"]))
    print("Potencial mínimo rho_min(T):           ", brl(r["rho_plano"]), "/mês")
    print("\n--- ÓTIMO ---")
    print(f"T* contínuo = {r['T_cont']:.2f} meses | T* no domínio = {r['T_otimo']:.2f} ({r['posicao']})")
    print("Faturamento líquido mínimo no lançam.: ", brl(r["R0_otimo"]), "/mês")
    print("Receita bruta vitalícia mínima:        ", brl(r["bruta_otima"]))
    print("Potencial mínimo rho_min(T*):          ", brl(r["rho_otimo"]), "/mês")
    print(f"O plano exige {r['excesso'] * 100:.1f}% mais potencial de mercado que o ótimo.")
    print("\n--- 1º e 2º CRITÉRIOS ---")
    print(f"rho'(T*)  = {r['g1_otimo']:.3g}" + ("  (≈ 0 no ponto crítico interior)" if r["posicao"] == "interior"
          else "  (ótimo na fronteira: a derivada não precisa ser zero)"))
    print(f"rho''(T*) = {r['g2_otimo']:.4g}  ({'> 0: mínimo' if r['g2_otimo'] > 0 else '<= 0'})")
    print(f"Fronteira: rho_min({T_MIN}) = {brl(r['rho_tmin'])} | rho_min({T_MAX}) = {brl(r['rho_tmax'])}")
    print(f"Concavidade: rho'' mínima no domínio = {r['g2_min']:.4g} "
          f"({'convexa em todo o domínio' if r['g2_min'] > 0 else 'há trecho não convexo'})")
    if r["sens"]:
        print("\n--- SENSIBILIDADE DE T* (derivada em meses por unidade | elasticidade) ---")
        for nome, (derivada, elast) in r["sens"].items():
            print(f"  {nome:<5} {derivada:+.4g} | {elast:+.3f}")
        print("  k e f não alteram T*.")
    print("\n--- L_min(t): capital acumulado a recuperar ---")
    for t, valor in r["curva"]:
        print(f"  t = {t:6.2f} meses: {brl(valor)}")


CAMPOS = [  # (nome no prompt, tipo, valor padrão)
    ("N, número de devs (3 a 10)", float, 3),
    ("s, custo mensal por dev (R$)", float, 6000),
    ("F, custos fixos mensais (R$)", float, 3000),
    ("A, custos pontuais (R$)", float, 120000),
    ("beta, saturação da qualidade (1/mês)", float, 0.05),
    ("k, decaimento da receita (1/mês)", float, 0.10),
    ("f, taxa da plataforma (0 a 1)", float, 0.30),
    ("B_pos, custo mensal pós-lançamento (R$)", float, 0),
    ("D, meses de custo pós-lançamento", float, 0),
    (f"T, prazo planejado ({T_MIN} a {T_MAX} meses)", float, 36),
]


def terminal():
    print("Teste do modelo. Digite os valores (vírgula ou ponto) ou tecle Enter para o padrão.")
    while True:
        try:
            entradas = []
            for nome, tipo, padrao in CAMPOS:
                texto = input(f"{nome} [{padrao}]: ").strip().replace(",", ".")
                entradas.append(tipo(texto) if texto else padrao)
            mostrar(analisar(*entradas))
        except ValueError as erro:
            print("Entrada inválida:", erro)
        if input("\nTestar outro cenário? (s/n) ").strip().lower() != "s":
            break


if __name__ == "__main__":
    print("Conferência simbólica:")
    for descricao, ok in verificar_identidades().items():
        print(f"  [{'OK' if ok else 'FALHA'}] {descricao}")
    print()
    terminal()
