"""Gera relatório PDF, apresentação HTML e notebook de modelagem."""
import json
import math
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Flowable, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "entrega"
S, FIX, A, BETA, K = 6000, 3000, 120000, 0.05, 0.10

def rho(t, n):
    b = n*S + FIX
    return K*(b*t+A)/(1-math.exp(-BETA*t))

def optimum(n):
    b=n*S+FIX; lo,hi=0.001,120
    for _ in range(90):
        t=(lo+hi)/2
        m=b*(1-math.exp(-BETA*t))-BETA*(b*t+A)*math.exp(-BETA*t)
        if m<0: lo=t
        else: hi=t
    t=min(120,max(6,(lo+hi)/2))
    return t,rho(t,n)

class TeamChart(Flowable):
    def __init__(self): super().__init__(); self.width=165*mm; self.height=75*mm
    def draw(self):
        c=self.canv; l,b,r,t=42,22,self.width-8,self.height-12; ymax=350000
        c.setStrokeColor(colors.HexColor("#667888")); c.line(l,b,l,t); c.line(l,b,r,b)
        c.setFont("Helvetica",8)
        for x in (6,12,18,24,30,36):
            px=l+(x-6)/30*(r-l); c.line(px,b,px,b-3); c.drawCentredString(px,7,str(x))
        for y in (0,100000,200000,300000):
            py=b+y/ymax*(t-b); c.setDash(1,2); c.line(l,py,r,py); c.setDash()
            c.drawRightString(l-4,py-3,f"{y//1000}k")
        for n,col in ((3,"#638D00"),(5,"#1484B8"),(10,"#D47900")):
            c.setStrokeColor(colors.HexColor(col)); c.setLineWidth(1.8); p=c.beginPath()
            for i in range(121):
                x=6+i*30/120; y=min(rho(x,n),ymax)
                point=(l+(x-6)/30*(r-l),b+y/ymax*(t-b))
                if i==0:p.moveTo(*point)
                else:p.lineTo(*point)
            c.drawPath(p)
        c.setFont("Helvetica",8)
        for i,(n,col) in enumerate(((3,"#638D00"),(5,"#1484B8"),(10,"#D47900"))):
            x=l+5+i*45;c.setFillColor(colors.HexColor(col));c.rect(x,t+4,8,3,fill=1,stroke=0)
            c.setFillColor(colors.HexColor("#263746"));c.drawString(x+11,t+2,f"N={n}")
        c.setFillColor(colors.HexColor("#465665"));c.drawCentredString((l+r)/2,0,"Prazo de desenvolvimento T (meses)")

def make_pdf():
    st=getSampleStyleSheet()
    st.add(ParagraphStyle(name="Cover",parent=st["Title"],fontSize=25,leading=32,alignment=TA_CENTER,textColor=colors.HexColor("#17364d"),spaceAfter=14))
    st.add(ParagraphStyle(name="H",parent=st["Heading1"],fontSize=17,leading=21,textColor=colors.HexColor("#164b69"),spaceAfter=8))
    st.add(ParagraphStyle(name="H2x",parent=st["Heading2"],fontSize=11,leading=14,textColor=colors.HexColor("#176889"),spaceBefore=6,spaceAfter=4))
    st.add(ParagraphStyle(name="Bodyx",parent=st["BodyText"],fontSize=9,leading=12.5,spaceAfter=6))
    st.add(ParagraphStyle(name="Smallx",parent=st["BodyText"],fontSize=7.2,leading=9,textColor=colors.HexColor("#536474"),spaceAfter=3))
    st.add(ParagraphStyle(name="Eq",parent=st["BodyText"],fontName="Courier",fontSize=8.5,leading=13,leftIndent=10,backColor=colors.HexColor("#eff4f7"),borderPadding=5,spaceAfter=7))
    P=lambda x,s="Bodyx":Paragraph(x,st[s]); story=[]
    story += [Spacer(1,34*mm),P("FATURAMENTO MÍNIMO<br/>DE UM JOGO INDIE","Cover"),
      P("Modelo de otimização por prazo e validação com dados públicos","Bodyx"),
      Spacer(1,14*mm),P("Relatório técnico","H"),P("Projeto do 2º bimestre · Resolução Diferencial de Problemas · CESUPA"),
      Spacer(1,9*mm),P("Autor: Ícaro Sousa Santos"),Spacer(1,45*mm),
      P("Entrega consolidada · 2 de dezembro de 2026","Smallx"),
      P("SQLite preservado: 20 análises e 10 referências; nenhuma análise foi apagada.","Smallx"),PageBreak()]

    story += [P("1. Problema, recorte e evidências","H"),
      P("O projeto apoia uma decisão de um pequeno estúdio: dado o custo mensal da equipe e os custos pontuais, qual o potencial mínimo de receita mensal na estreia necessário para recuperar os custos? Em que prazo esse potencial exigido é menor? O resultado é uma referência de planejamento, não previsão de vendas nem garantia de lucro."),
      P("A edição consultada do The Steam Revenue Report estima mediana vitalícia de US$ 3.352 para 107.482 jogos pagos com preço e ao menos uma avaliação; o 1% superior concentra 85,1% da receita estimada. A metodologia usa avaliações e preço atual e o relatório não é afiliado à Valve. Lin, Bezemer e Hassan analisaram 1.182 jogos Early Access e observam que o formato é dominado por jogos indie, mas não garante fundos suficientes para continuar o desenvolvimento. Whitson, Simon e Parker, a partir de 62 entrevistas e 120 pesquisas com desenvolvedores indie, descrevem a precariedade e os desafios de sustentabilidade na produção independente. Postmortems mostram que vendas brutas, repasses e valores recebidos pelo desenvolvedor podem divergir bastante."),
      P("Persona e hipótese","H2x"),
      P("Persona: equipe de 3 a 10 desenvolvedores. Hipótese: mais tempo aumenta o custo, enquanto a qualidade cresce com retorno decrescente; pode existir um prazo que minimiza o potencial financeiro exigido. Essa é uma hipótese de modelagem, não uma relação causal estimada a partir dos jogos observados."),
      P("Decisões de escopo","H2x"),
      P("PostgreSQL foi substituído por SQLite para remover o serviço Docker. FastAPI valida os dados; React/Vite apresenta os resultados; SymPy deriva e verifica as expressões. beta e k são parâmetros ilustrativos: as fontes públicas disponíveis não oferecem séries homogêneas de custos, qualidade e vendas para calibrá-los. Os jogos servem como estudos de caso, não como amostra representativa."),
      P("Fontes consultadas em 02/12/2026. USD 5,5501 e EUR 6,0391 pela PTAX de venda do BCB em 30/11/2026. Conversão apenas ilustrativa.","Smallx"),PageBreak()]

    story += [P("2. Sistema e decisões de implementação","H"),
      P("O sistema reúne formulário, API de cálculo, histórico persistido, importação/exportação CSV e JSON, gráficos e comparação com referências. A base exibe proveniência e separa receita reportada de estimativa de terceiros."),
      P("Decisões","H2x"),
      P("• SQLite local: menos pré-requisitos para executar e demonstrar.<br/>• FastAPI/Pydantic: validação de entrada e separação entre interface e cálculo.<br/>• SymPy: derivadas e identidades simbólicas conferíveis.<br/>• Gráfico de N=3, 5 e 10: muda só a equipe para isolar a sensibilidade da queima mensal.<br/>• Só valores brutos de vida útil com definição suficiente entram nas barras percentuais.<br/>• Câmbio com data explícita; não pretende reconstruir a taxa histórica de cada venda."),
      P("Arquitetura","H2x"),
      P("Navegador React → FastAPI → modelo Python/SymPy → SQLAlchemy/SQLite. CSV/JSON mantêm cópia demonstrativa, permitem download e documentam fontes."),
      P("Preservação do banco","H2x"),
      P("A sincronização atualizou somente as dez linhas da tabela referencias_mercado. As 20 análises existentes foram contadas antes e depois e permaneceram intactas. Nenhuma tabela foi apagada nem recriada."),
      P("O arquivo SQLite está versionado no repositório. A política de versionamento deve ser decidida antes de remover o banco do Git; não removi o arquivo nem seu conteúdo.","Bodyx"),PageBreak()]

    story += [P("3. Modelagem matemática","H"),
      P("T: prazo em meses; N: número de desenvolvedores; s: custo mensal por pessoa; F: custos fixos mensais; A: custos pontuais; Bp: custo mensal pós-lançamento por D meses; beta: velocidade de saturação; k: decaimento da receita; f: fração retida pela plataforma."),
      P("B = N·s + F<br/>A_tot = A + Bp·D<br/>C(T) = B·T + A_tot<br/>q(T) = 1 − exp(−beta·T)","Eq"),
      P("Função objetivo:","Bodyx"),
      P("rho_min(T) = k · (B·T + A_tot) / (1 − exp(−beta·T)),    6 ≤ T ≤ 120.","Eq"),
      P("rho_min(T) representa o potencial mensal mínimo de lançamento que o modelo exige considerando custos crescentes e qualidade normalizada q(T). Não é previsão de vendas. O faturamento bruto necessário para recuperar os custos com taxa f é C(T)/(1−f), mostrado separadamente."),
      P("Hipóteses","H2x"),
      P("Custos mensais e pontuais conhecidos; qualidade exponencial saturante; cauda de receita com decaimento exponencial. O modelo não inclui inflação, financiamento, impostos próprios, preço, descontos, reembolsos, editora, royalties, marketing variável, DLC, gênero, descoberta na loja ou probabilidade de sucesso. Os valores padrão são didáticos."),PageBreak()]

    story += [P("4. Derivação e escolha do ótimo","H"),
      P("Defina g(T)=(B·T+A_tot)/(1−exp(−beta·T)); como k>0, rho e g têm o mesmo mínimo."),
      P("g'(T) = [B(1−e^(−beta T)) − beta(BT+A_tot)e^(−beta T)] / (1−e^(−beta T))²","Eq"),
      P("Chame o numerador de M(T). M'(T)=beta²(BT+A_tot)e^(−beta T)>0. Para A_tot>0, M(0)=−beta A_tot<0 e M(T) tende a B>0. Portanto, existe uma única raiz positiva; g' muda de negativa para positiva. Se A_tot=0, a função cresce para T>0 e o mínimo restrito fica em T=6."),
      P("Forma fechada via Lambert W","H2x"),
      P("c = 1 + beta·A_tot/B<br/>T_cont = [−W₋₁(−exp(−c)) − c] / beta<br/>T* = min(120, max(6, T_cont))","Eq"),
      P("Convexidade estrita","H2x"),
      P("Com x=beta·T, g''=beta·e^x/(e^x−1)³ · [A_tot·beta(e^x+1)+B·h(x)], h(x)=x(e^x+1)−2(e^x−1). Como h(0)=h'(0)=0 e h''(x)=x·e^x>0 para x>0, h(x)>0. Para B>0 e A_tot≥0, g''>0 em T>0. Assim, o ponto crítico interior é um mínimo estrito. A verificação simbólica está no notebook entregue."),PageBreak()]

    tstar,rstar=optimum(3); rplan=rho(36,3)
    story += [P("5. Resultados e gráfico comparativo","H"),
      P("Cenário padrão: N=3, s=R$ 6.000/mês, F=R$ 3.000/mês, A=R$ 120.000, beta=0,05/mês, k=0,10/mês, f=30% e plano de 36 meses."),
      P(f"B=R$ 21.000/mês; custo acumulado + A em 36 meses = R$ {21000*36+120000:,.0f}; T*= {tstar:.2f} meses; rho(T*)=R$ {rstar:,.2f}/mês; rho(36)=R$ {rplan:,.2f}/mês, {((rplan/rstar)-1)*100:.1f}% acima do mínimo interno."),
      P("Receita bruta mínima para recuperar os custos do plano, com f=30%: R$ 1.251.428,57. A métrica de receita bruta não é a mesma que rho_min."),
      TeamChart(),
      P("Com os demais parâmetros fixos, equipes maiores elevam a queima mensal e deslocam o ótimo para prazos menores. Isso descreve a fórmula; não afirma que equipes maiores vendam menos. Curvas calculadas para N=3, 5 e 10.","Smallx"),PageBreak()]

    story += [P("6. Dados, validação e limites","H"),
      P("Casos reportados","H2x"),
      P("Dead In Bermuda: quase 10 mil unidades e cerca de €100 mil brutos em lojas de PC/Mac nos primeiros cinco meses; o estúdio recebeu menos de 50% após impostos, lojas, editora e financiador. Custos de produção reportados: €113.826 até o lançamento e €12.109 em patches. Mixolumia: 713 cópias e US$6.202 brutos na Steam até junho de 2021; o autor também reporta US$3.680 líquidos. Leaving Lyndow: cerca de US$10 mil em receita agregada nos primeiros três meses, sem definição de bruto/líquido. Starcom: Nexus: cerca de US$400 mil e 24 mil cópias em quase quatro meses após o lançamento completo; o autor explica que chamou de gross o valor recebido pela Valve antes da parte do estúdio."),
      P("Estimativas","H2x"),
      P("Markan, Games-Stats, Raijin, SteamStat e Steam Revenue Report são fontes de terceiros, não a Valve. A consulta atual de Raijin estima para Mixolumia cerca de 3,58 mil cópias e US$28,6 mil brutos (01/12/2026). SteamStat estima para Starcom: Nexus 150 mil cópias e US$2,2 milhões brutos até 23/11/2026. A interface mantém estes registros separados dos valores autodeclarados."),
      P("Validação e limites","H2x"),
      P("As fontes primárias confirmam os dados reportados. As estimativas foram rotuladas como estimativas, com datas e método quando disponível. Os relatos cobrem janelas parciais, escopos distintos e definições incompatíveis; são estudos de caso e verificações de plausibilidade, não calibração estatística nem cálculo de erro preditivo. Faltam séries homogêneas de custos, N, beta, vendas mensais, preços e repasses. Câmbio atual não reconstrói receita histórica. O conjunto não sustenta inferência causal ou generalização para todo o mercado indie."),
      P("Referências","H2x"),
      P("[1] LIN, Dayi; BEZEMER, Cor-Paul; HASSAN, Ahmed E. An empirical study of early access games on the Steam platform. Empirical Software Engineering, 23, 2018. DOI: <link href='https://doi.org/10.1007/s10664-017-9531-3'>10.1007/s10664-017-9531-3</link>.<br/>[2] WHITSON, Jennifer R.; SIMON, Bart; PARKER, Felan. The Missing Producer: Rethinking indie cultural production in terms of entrepreneurship, relational labour, and sustainability. European Journal of Cultural Studies, 24(2), 606–627, 2021. DOI: <link href='https://doi.org/10.1177/1367549418810082'>10.1177/1367549418810082</link>.<br/>[3] RICHEZ, Matthieu. Dead In Bermuda Post Mortem in Numbers – part 2. Game Developer, 08 fev. 2016. <link href='https://www.gamedeveloper.com/business/dead-in-bermuda-post-mortem-in-numbers-part-2'>Fonte</link>.<br/>[4] EASTSHADE STUDIOS. Leaving Lyndow Postmortem, 08 mai. 2017. <link href='https://eastshade.com/leaving-lyndow-postmortem/'>Fonte</link>.<br/>[5] DAVEMAKES. Mixolumia Postmortem, 22 jun. 2021. <link href='https://mixolumia.com/postmortem/'>Fonte</link>.<br/>[6] KEVIN (Wx3 Labs). Starcom: Nexus, An Indie Dev Story, 10 abr. 2020. <link href='https://www.starcomnexus.com/starcom-nexus-postmortem/'>Fonte</link>.<br/>[7] The Steam Revenue Report. WeLoveIt.io, consulta em 02 dez. 2026. <link href='https://weloveit.io/developers/steam-revenue-report/'>Fonte</link>.<br/>[8] BANCO CENTRAL DO BRASIL. Taxas de câmbio / PTAX. <link href='https://dadosabertos.bcb.gov.br/dataset/taxas-de-cambio-todos-os-boletins-diarios'>Fonte</link>.","Smallx"),
      P("Fontes com links e metadados completos: base referencias_mercado.csv/JSON e README do repositório.","Smallx")]

    def footer(c,doc):
        c.saveState();c.setStrokeColor(colors.HexColor("#D5DEE5"));c.line(18*mm,14*mm,192*mm,14*mm)
        c.setFont("Helvetica",7);c.setFillColor(colors.HexColor("#657684"))
        c.drawString(18*mm,9*mm,"Ícaro Sousa Santos · CESUPA · Projeto de Cálculo e Otimização")
        c.drawRightString(192*mm,9*mm,str(doc.page));c.restoreState()
    doc=SimpleDocTemplate(str(OUT/"relatorio_tecnico.pdf"),pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=16*mm,bottomMargin=19*mm,title="Relatório técnico — Faturamento mínimo de um jogo indie",author="Ícaro Sousa Santos")
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return OUT/"relatorio_tecnico.pdf"

def team_svg():
    W,H=800,350; L,R,T,B=65,780,34,310; ymax=350000
    a=['<svg viewBox="0 0 800 350" role="img" aria-label="Potencial mínimo por tamanho de equipe"><rect width="800" height="350" fill="#101c29"/>']
    for y in (0,100000,200000,300000):
        py=H-B-y/ymax*(H-B-T);a.append(f'<line x1="{L}" y1="{py}" x2="{R}" y2="{py}" stroke="#34485b"/><text x="8" y="{py+5}" fill="#9aafbf" font-size="12">{y//1000}k</text>')
    for x in (6,12,18,24,30,36):
        px=L+(x-6)/30*(R-L);a.append(f'<line x1="{px}" y1="{T}" x2="{px}" y2="{H-B}" stroke="#26394b"/><text x="{px-5}" y="338" fill="#9aafbf" font-size="12">{x}</text>')
    for n,col in ((3,"#a4d007"),(5,"#66c0f4"),(10,"#e8a33d")):
        pts=[]
        for i in range(121):
            x=6+i/4;y=min(rho(x,n),ymax);px=L+(x-6)/30*(R-L);py=H-B-y/ymax*(H-B-T);pts.append(f"{px:.1f},{py:.1f}")
        a.append(f'<polyline fill="none" stroke="{col}" stroke-width="3" points="{" ".join(pts)}"/>')
    for i,(n,col) in enumerate(((3,"#a4d007"),(5,"#66c0f4"),(10,"#e8a33d"))):
        x=540+i*76;a.append(f'<line x1="{x}" y1="18" x2="{x+18}" y2="18" stroke="{col}" stroke-width="3"/><text x="{x+23}" y="22" fill="#c7d5e0" font-size="12">N={n}</text>')
    a.append('<text x="330" y="349" fill="#c7d5e0" font-size="12">Prazo T (meses)</text></svg>')
    return ''.join(a)

def make_notebook():
    src=[
      ("markdown","# Modelagem e validação em SymPy\nAutor: Ícaro Sousa Santos. Execute com Python e SymPy."),
      ("code","import sympy as sp\nT,B,A,beta,k=sp.symbols('T B A beta k',positive=True)\nq=1-sp.exp(-beta*T)\ng=(B*T+A)/q\nrho=k*g\ng1=sp.diff(g,T)\ng2=sp.diff(g,T,2)\nsp.factor(g1),sp.factor(g2)"),
      ("markdown","## Unicidade do mínimo\nM(T)=B(1-e^(-beta T))-beta(BT+A)e^(-beta T), e g'=M/q². M'=beta²(BT+A)e^(-beta T)>0. Para A>0, M(0)<0 e M(T) tende a B>0; existe uma única raiz."),
      ("code","M=B*(1-sp.exp(-beta*T))-beta*(B*T+A)*sp.exp(-beta*T)\nsp.simplify(g1-M/q**2),sp.simplify(sp.diff(M,T)-beta**2*(B*T+A)*sp.exp(-beta*T)),sp.simplify(M.subs(T,0)+beta*A)"),
      ("markdown","## Convexidade\nCom x=beta T, h(x)=x(e^x+1)-2(e^x-1). h(0)=h'(0)=0 e h''(x)=xe^x>0, logo h(x)>0. A segunda derivada é positiva para B>0 e A>=0."),
      ("code","x=sp.symbols('x',positive=True)\nh=x*(sp.exp(x)+1)-2*(sp.exp(x)-1)\nsp.diff(h,x,2),sp.simplify(g2.subs(T,x/beta)-beta*sp.exp(x)/(sp.exp(x)-1)**3*(A*beta*(sp.exp(x)+1)+B*h))"),
      ("markdown","## Lambert W e equipe\nT_cont=(-W_-1(-exp(-c))-c)/beta, c=1+beta A/B. O produto limita T a [6,120]. A próxima célula varia somente N."),
      ("code","import math\nfor n in (3,5,10):\n    burn=n*6000+3000\n    sol=float(((-sp.LambertW(-sp.exp(-(1+0.05*120000/burn)),-1)-(1+0.05*120000/burn))/0.05).evalf())\n    t=min(120,max(6,sol))\n    f=lambda z:0.1*(burn*z+120000)/(1-math.exp(-0.05*z))\n    print(n,round(t,2),round(f(t),2),round(f(36),2))")]
    cells=[]
    for typ,text in src:
        if typ=="markdown":cells.append({"cell_type":"markdown","metadata":{},"source":text.splitlines(True)})
        else:cells.append({"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":text.splitlines(True)})
    nb={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python","version":"3.12"}},"nbformat":4,"nbformat_minor":5}
    p=OUT/"notebook_modelagem_validacao.ipynb";p.write_text(json.dumps(nb,ensure_ascii=False,indent=2),encoding="utf-8");return p

def make_slides():
    slides=[
      ("Faturamento mínimo de um jogo indie","Projeto de Cálculo e Otimização · CESUPA<br/>Ícaro Sousa Santos","Apresentação de 10–15 minutos."),
      ("A decisão do estúdio","Mais meses elevam custo; mais meses também melhoram a qualidade com retorno decrescente.<br/><br/><b>Qual prazo minimiza o potencial de receita exigido?</b>","Apresente a pergunta que guia o modelo."),
      ("Por que isso importa","Steam Revenue Report estima mediana vitalícia de US$ 3.352 em 107.482 jogos pagos medidos; o 1% superior concentra 85,1%.<br/>Estudos acadêmicos tratam dos limites do Early Access e da sustentabilidade do trabalho indie.","São estimativas por avaliações e preço atual, não números oficiais da Valve. Whitson et al. usam 62 entrevistas e 120 pesquisas; Lin et al. analisam 1.182 jogos."),
      ("Escopo e escolhas","Equipe de 3 a 10 devs.<br/>FastAPI + SymPy.<br/>React + Vite.<br/>SQLite local; Docker removido.","Destaque simplicidade, validação e reprodução."),
      ("Da equipe à função","B=N·s+F<br/>C(T)=B·T+A_tot<br/>q(T)=1−e^(−beta T)<br/><br/><b>rho_min(T)=k·C(T)/q(T)</b><br/>6≤T≤120","rho é potencial mensal exigido, não previsão."),
      ("Como escolhemos T*","g'=M/q²<br/>M'=beta²(BT+A_tot)e^(−beta T)&gt;0<br/><br/>M cruza zero uma vez quando A_tot&gt;0.","Apresente o sinal da derivada e as fronteiras."),
      ("Convexidade e Lambert W","g''(T)&gt;0 em T&gt;0.<br/><br/>T_cont=[−W₋₁(−e^(−c))−c]/beta<br/>c=1+beta·A_tot/B<br/>T*=clamp(T_cont,6,120)","Prova e verificação SymPy no notebook entregue."),
      ("Cenário padrão","N=3 · plano de 36 meses<br/><br/><b>T*=13,43 meses</b><br/>rho(T*)=R$ 82.204,90/mês<br/>rho(36)=R$ 104.947,75/mês<br/><br/>27,7% acima do mínimo do modelo.","Valores de entrada ilustrativos."),
      ("O efeito do tamanho da equipe",team_svg(),"Mantêm-se todos os parâmetros; só N muda. A curva descreve o custo dentro da hipótese."),
      ("O que foi reportado","Dead In Bermuda: ~€100 mil brutos em 5 meses; recebeu menos de 50%.<br/>Mixolumia: US$6.202 bruto e US$3.680 líquido Steam em 10 meses.<br/>Starcom: Nexus: US$400 mil e 24 mil cópias em quase 4 meses.","Janelas e definições não são iguais à receita vitalícia."),
      ("Estimativas de terceiros","Starcom: Nexus: SteamStat estima US$2,2 mi brutos e 150 mil cópias em nov/2026.<br/>Mixolumia: Raijin estima US$28,6 mil e 3,58 mil cópias em dez/2026.","Estimativas incertas, separadas dos valores autodeclarados."),
      ("Validação e limites","Os relatos mostram diferenças entre bruto, líquido e repasse.<br/><br/>Dados não permitem calibrar beta/k nem medir erro preditivo.","Usar como régua de custos e sensibilidade, não previsão."),
      ("Demonstração","Calcular cenário padrão → mostrar T*, derivadas e sensibilidade → variar equipe → comparar jogos → baixar CSV/JSON → mostrar histórico.","Demonstração sugerida de 2–3 minutos."),
      ("Fontes e encerramento","Lin, Bezemer & Hassan (2018), DOI 10.1007/s10664-017-9531-3.<br/>Whitson, Simon & Parker (2021), DOI 10.1177/1367549418810082.<br/>Postmortems: Dead In Bermuda, Leaving Lyndow, Mixolumia e Starcom: Nexus.<br/>Steam Revenue Report · BCB/PTAX.<br/><br/><b>Ícaro Sousa Santos · CESUPA</b>","URLs completas constam no relatório e nos dados CSV/JSON.")
    ]
    htmlslides=[]
    for i,(title,body,note) in enumerate(slides):
        htmlslides.append(f'<section class="slide"><small>{i+1:02d} / {len(slides):02d}</small><h1>{title}</h1><article>{body}</article><footer>CESUPA · Ícaro Sousa Santos · 10–15 min</footer><aside class="notes"><b>Fala:</b> {note}</aside></section>')
    doc='''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Faturamento mínimo de um jogo indie</title><style>
*{box-sizing:border-box}body{margin:0;background:#0e1722;color:#e8eef3;font-family:Arial,Helvetica,sans-serif}.slide{display:none;min-height:100vh;padding:7vh 9vw 5vh;background:radial-gradient(ellipse at 100% 0,#233b51,#152434 40%,#101923 100%)}.slide.active{display:flex;flex-direction:column}.slide small{color:#8fa6b8;letter-spacing:.14em}h1{font-size:clamp(34px,5vw,65px);line-height:1.05;max-width:1000px;margin:5vh 0 3vh;color:#f3f7fa}article{font-size:clamp(21px,2.45vw,35px);line-height:1.45;max-width:1100px}article b{color:#a4d007}article svg{max-width:820px;max-height:40vh;margin-top:8px}.slide footer{margin-top:auto;border-top:1px solid #34485b;padding-top:14px;color:#98aab7}.notes{display:none;background:#0d1721;border-left:3px solid #66c0f4;padding:12px}.notes.show{display:block}.nav{position:fixed;right:24px;bottom:18px}.nav button{background:#263c50;color:white;border:1px solid #55718a;padding:12px 16px}.tip{position:fixed;left:24px;bottom:26px;color:#8fa6b8;font-size:13px}@media print{.slide{display:flex!important;page-break-after:always}.nav,.tip{display:none}}</style><body>'''+''.join(htmlslides)+'''<div class="tip">← → navegar · N notas · F tela cheia</div><div class="nav"><button onclick="move(-1)">←</button><button onclick="move(1)">→</button></div><script>const s=[...document.querySelectorAll('.slide')];let i=0;function show(){s.forEach((x,n)=>x.classList.toggle('active',n===i))}function move(d){i=Math.min(s.length-1,Math.max(0,i+d));show()}document.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key===' '){move(1)}if(e.key==='ArrowLeft'){move(-1)}if(e.key.toLowerCase()==='n'){s[i].querySelector('.notes').classList.toggle('show')}if(e.key.toLowerCase()==='f'){document.documentElement.requestFullscreen?.()}});show()</script></body></html>'''
    p=OUT/"apresentacao.html";p.write_text(doc,encoding="utf-8");return p

def main():
    print(make_pdf());print(make_notebook());print(make_slides())

if __name__=="__main__":main()
