# Faturamento mínimo de um jogo indie

Sistema que responde, para um estúdio indie de 3 a 10 devs: **"com T meses de desenvolvimento, quanto preciso faturar para me pagar, e T é o melhor prazo?"**

O modelo matemático minimiza o potencial de mercado mínimo exigido, ρ_min(T), em função do prazo de desenvolvimento T. A matemática (derivadas, ponto crítico por Lambert W e sensibilidade) é feita com **SymPy**. A API calcula e guarda cada análise; o front mostra a resposta, os gráficos e a seção **"Como a solução foi escolhida"**, com o ponto ótimo e a justificativa matemática.

**Projeto do 2º bimestre — Resolução Diferencial de Problemas (CESUPA).**

## Estrutura

```
projeto/
  LICENSE
  README.md
  backend/
    modelo_matematico.py # modelo matemático (SymPy)
    api.py               # rotas FastAPI e chamada ao modelo
    schemas.py           # validação das entradas (Pydantic)
    db.py                # SQLite local com SQLAlchemy
    analises.db          # criado automaticamente ao usar a API
    dados/
      referencias_mercado.json # semente com valores reportados e estimativas
      referencias_mercado.csv  # cópia em CSV para demonstração
    requirements.txt
    pytest.ini
    tests/test_api.py
  frontend/              # Vite + React
    src/
      App.jsx, api.js, validar.js, formatar.js, estilos.css
      componentes/       # inclui Comparacao, além de Formulario, Resultado, Graficos etc.
```

## Requisitos

- CPython 3.12 (recomendado: 3.12.14)
- Node.js 18 ou superior (com npm)

No Windows, use a distribuição oficial do CPython. O Python 3.14 instalado pelo MSYS/MinGW não é compatível com os wheels binários do `pydantic-core` usados pelo back end.

## Instalação e execução

**1. Back end.** A partir da raiz do repositório:

```
cd projeto\backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1     # PowerShell; no macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn api:app --reload
```

Se `py -3.12` não encontrar o interpretador, instale o CPython 3.12 oficial e repita o comando. Neste diretório, o ambiente `.venv` já está configurado com CPython 3.12.14; no PowerShell, ele pode ser usado sem ativação com `\.venv\Scripts\python.exe -m uvicorn api:app --reload`.

A API fica em http://localhost:8000 e a documentação interativa em http://localhost:8000/docs. Na primeira requisição, a tabela é criada e o SQLite salva os dados em `projeto/backend/analises.db`.

**2. Front end.** Em outro terminal, também a partir da raiz do repositório:

```
cd projeto\frontend
npm install
npm run dev
```

Abra http://localhost:5173. O Vite encaminha as chamadas `/api` para a porta 8000, então não é preciso configurar CORS.

## Exemplos de uso

**Pela interface:** deixe os valores padrão (persona: 3 devs, plano de 36 meses) e clique em **Calcular**. A resposta esperada é:

- caixa necessário no ciclo de R$ 876.000,00 e faturamento mínimo de R$ 87.600,00 por mês no lançamento;
- receita bruta vitalícia mínima de R$ 1.251.428,57;
- prazo ótimo de 13,43 meses, com potencial mínimo de R$ 82.204,90 por mês (o plano exige 27,7% mais).

**Pela API:**

```
curl -X POST http://localhost:8000/api/analises \
  -H "Content-Type: application/json" \
  -d '{"n_devs": 5, "prazo": 24}'
```

Os campos omitidos assumem os valores padrão.

## Entradas

| Campo | Significado | Unidade | Restrição | Padrão |
|---|---|---|---|---|
| `n_devs` | Número de devs (N) | pessoas | inteiro de 3 a 10 | 3 |
| `custo_dev` | Custo mensal por dev (s) | R$/mês | maior que 0 | 6000 |
| `custos_fixos` | Custos fixos mensais (F) | R$/mês | 0 ou mais | 3000 |
| `custos_pontuais` | Arte, música e licenças (A) | R$ | 0 ou mais | 120000 |
| `beta` | Saturação da qualidade (β) | 1/mês | maior que 0 | 0.05 |
| `k` | Decaimento da receita (k) | 1/mês | maior que 0 | 0.10 |
| `taxa_plataforma` | Taxa da plataforma (f) | fração | de 0 a menos de 1 | 0.30 |
| `custo_pos` | Custo mensal pós-lançamento (B_pós) | R$/mês | 0 ou mais | 0 |
| `meses_pos` | Duração do custo pós-lançamento (D) | meses | 0 ou mais | 0 |
| `prazo` | Prazo planejado (T) | meses | de 6 a 120 | 36 |

## Rotas da API

| Método e rota | O que faz |
|---|---|
| `GET /api/saude` | Informa se a API e o banco estão ativos |
| `GET /api/referencias` | Lista dados reportados e estimativas, com fonte, período e cenário demonstrativo |
| `GET /api/referencias/exportar?formato=csv` ou `json` | Baixa a base de comparação do SQLite |
| `POST /api/analises` | Valida, calcula com o modelo, salva e devolve a análise |
| `GET /api/analises` | Lista as análises salvas (resumo) |
| `GET /api/analises/{id}` | Devolve uma análise completa |
| `DELETE /api/analises/{id}` | Exclui uma análise |
| `GET /api/analises/exportar?formato=csv` ou `json` | Baixa todas as análises |
| `POST /api/analises/importar` | Importa análises (corpo: `{"formato": "csv" ou "json", "conteudo": "..."}`) |

## Banco de dados

O sistema usa SQLite local, sem servidor de banco ou Docker. O arquivo `projeto/backend/analises.db` é criado automaticamente quando a API recebe a primeira requisição e mantém as análises entre reinicializações. Para preservar o histórico, mantenha esse arquivo no local.

Opcionalmente, a variável `DATABASE_URL` pode apontar para outro arquivo SQLite. O valor padrão é `sqlite:///./analises.db`, relativo à pasta de onde o comando `uvicorn` é executado.

O banco contém `analises` e `referencias_mercado`:

| Coluna | Tipo | Conteúdo |
|---|---|---|
| `id` | inteiro, chave primária | Identificador |
| `criado_em` | data e hora com fuso | Momento do cálculo |
| `entradas` | JSON | Os parâmetros digitados |
| `resultado` | JSON | Tudo o que o modelo devolveu, incluindo as curvas dos gráficos |

A tabela `referencias_mercado` guarda cada referência em JSON junto com sua proveniência. Na primeira requisição, os registros de projeto/backend/dados/referencias_mercado.json são inseridos ou sincronizados por identificador. A sincronização preserva as análises já salvas.

## Comparação com jogos e estimativas

A aba **Comparação** confronta a receita bruta vitalícia mínima do cenário atual (ou o cenário padrão demonstrativo) com referências monetárias. A tela mostra separadamente valores reportados por desenvolvedores e estimativas de terceiros, com período, plataforma, método, confiança e fonte. Valores líquidos ou sem definição de bruto/líquido aparecem na tabela, mas ficam fora da comparação percentual com o faturamento bruto do modelo.

Os valores em USD e EUR são convertidos com a PTAX de venda de 30/11/2026 para uma comparação visual em reais. Essa conversão é uma referência comum, não o câmbio histórico de cada venda. Os períodos e plataformas das fontes diferem; os percentuais não representam previsão nem comparação controlada.

Os arquivos de demonstração estão em `projeto/backend/dados/referencias_mercado.csv` e `projeto/backend/dados/referencias_mercado.json`. Também podem ser baixados pela própria aba. A tabela do SQLite é alimentada pelo JSON na inicialização; o CSV serve para apresentar, inspecionar e reutilizar a base fora do sistema. Se o frontend encontrar uma API antiga ou indisponível, carrega a cópia demonstrativa em `projeto/frontend/public` e avisa que a comparação está em modo estático. Reinicie o back end atualizado para usar a base SQLite. A estimativa de vendas na Steam vem de serviços independentes que usam sinais públicos, como avaliações; não é dado oficial publicado pela Valve.

## Importar e exportar dados

Na aba **Histórico** há os botões **Exportar CSV**, **Exportar JSON** e **Importar arquivo**.

- O CSV exportado tem as colunas `id, criado_em`, os 10 campos de entrada e três resultados (`T_otimo, rho_otimo, rho_plano`).
- Na importação, só as colunas de entrada são usadas: **cada linha vira uma nova análise e o modelo recalcula o resultado**. Colunas ausentes assumem o valor padrão.
- O JSON aceita tanto o arquivo exportado pelo sistema quanto uma lista simples de objetos de entrada.
- Linhas inválidas não impedem as demais: a resposta informa quantas foram importadas e quais linhas falharam, com o motivo.
- Um arquivo malformado é recusado com uma mensagem clara.

Exemplo de CSV mínimo para importar:

```
n_devs,beta,prazo
3,0.05,36
5,0.04,24
```

## Como reproduzir os experimentos com SymPy

O `modelo_matematico.py` tem um terminal próprio para testar a função:

```
cd projeto\backend
python modelo_matematico.py
```

Ele confere as identidades simbólicas, pede os 10 valores de entrada (Enter usa o padrão) e imprime o ponto ótimo, os critérios de 1ª e 2ª derivada, a fronteira, a concavidade, a sensibilidade e a curva L_min(t). Os mesmos números aparecem na interface.

Para explorar as expressões simbólicas direto no Python:

```python
import modelo_matematico as m
print(m.g1)                       # primeira derivada de g(T)
print(m.g2)                       # segunda derivada
print(m.verificar_identidades())  # g' = N/(1-e^(-βT))², N' > 0, N(0) < 0
```

Os 7 cenários de referência (persona base, equipes de 5 e 10 devs, jogo ambicioso, custo pós-lançamento e os dois casos de fronteira) estão em `projeto/backend/tests/test_api.py`, com os valores esperados.

## Testes

```
cd projeto\backend
python -m pytest            # API e modelo, com SQLite em memória

cd projeto\frontend
npm test                    # validação e formulário
```

## Erros e logs

- Entradas fora dos limites recebem erro 422 da API, e o formulário também valida antes de enviar, com mensagens em português.
- API fora do ar, banco indisponível (erro 503), arquivo de importação malformado e análise inexistente (404) mostram mensagens claras na tela.
- A API registra no terminal cada análise criada, exclusão, importação, exportação e falha de banco.

## Limitações

- Os valores padrão são ilustrativos. A calibração com dados reais (salários, custos, curva de vendas) é uma etapa à parte.
- O resultado é uma régua do que o projeto exige, e não uma previsão de lucro.
- A comparação de mercado é educacional e usa um conjunto inicial pequeno, com períodos e escopos diferentes; não é amostra representativa.
- O parâmetro β (velocidade de saturação da qualidade) não tem fonte pública direta e deve ser analisado por sensibilidade.

## Materiais finais

- [Relatório técnico PDF](projeto/entrega/relatorio_tecnico.pdf) — 7 páginas.
- [Apresentação navegável](projeto/entrega/apresentacao.html) — 14 slides; use as setas para navegar, N para notas de fala e F para tela cheia.
- [Notebook SymPy reproduzível](projeto/entrega/notebook_modelagem_validacao.ipynb) — derivadas, convexidade, Lambert W e cenários para equipes de 3, 5 e 10 pessoas.
- Para regenerar os materiais após editar o conteúdo: python projeto/entrega/gerar_materiais.py.

## Licença

MIT. Veja `projeto/LICENSE`; autor: Ícaro Sousa Santos.
