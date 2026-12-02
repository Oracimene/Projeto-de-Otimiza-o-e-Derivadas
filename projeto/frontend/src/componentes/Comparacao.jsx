import { useEffect, useMemo, useState } from "react";
import { listarReferencias, urlExportarReferencias } from "../api.js";
import { brl, numero } from "../formatar.js";

function moeda(valor, codigo) {
  if (valor == null) return "—";
  return new Intl.NumberFormat("pt-BR", { style: "currency", currency: codigo, maximumFractionDigits: 0 }).format(valor);
}

function faixa(row) {
  if (row.valor_min != null && row.valor_max != null) {
    return `${moeda(row.valor_min, row.moeda)} – ${moeda(row.valor_max, row.moeda)}`;
  }
  return moeda(row.valor, row.moeda);
}

export default function Comparacao({ analise }) {
  const [base, setBase] = useState(null);
  const [erro, setErro] = useState("");

  useEffect(() => {
    listarReferencias().then(setBase).catch((e) => setErro(e.message));
  }, []);

  const meta = analise?.resultado?.bruta_plano ?? base?.cenario_demo?.bruta_plano;
  const linhas = useMemo(() => (base?.dados ?? []).map((row) => {
    const comparavel = row.comparavel_com_modelo && row.base_valor.startsWith("bruta");
    const convertido = comparavel ? row.valor * row.taxa_brl : null;
    return {
      ...row,
      convertido,
      percentual: convertido != null && meta ? convertido / meta * 100 : null,
    };
  }), [base, meta]);

  return (
    <section className="painel comparacao">
      <div className="comparacao-cabecalho">
        <div>
          <h2>Comparação com jogos e mercado</h2>
          <p className="suave">Dados reportados por desenvolvedores e estimativas públicas, identificados separadamente.</p>
        </div>
        <div className="barra">
          <a className="botao-azul" href={urlExportarReferencias("csv", base?.modo_fallback)}>Baixar CSV</a>
          <a className="botao-azul" href={urlExportarReferencias("json", base?.modo_fallback)}>Baixar JSON</a>
        </div>
      </div>

      {erro && <p className="alerta">{erro}</p>}
      {!base && !erro && <p className="suave">Carregando a base de comparação...</p>}

      {base && (
        <>
          {base.modo_fallback && <p className="aviso">A API está indisponível ou ainda não reconhece a rota de comparação. A tela está usando os arquivos locais de demonstração; reinicie o backend para sincronizar a base SQLite.</p>}
          <div className="meta-modelo">
            <span className="rotulo">Receita bruta vitalícia mínima do cenário</span>
            <strong>{brl(meta)}</strong>
            <span className="suave">{analise ? "Cenário calculado na aba Calculadora" : "Cenário demonstrativo padrão; calcule um cenário para atualizar"}</span>
          </div>

          <h3>Receita bruta e estimada comparada à meta</h3>
          <div className="comparacao-barras">
            {linhas.filter((r) => r.percentual != null).map((row) => (
              <div className="barra-comparacao" key={row.id} title={`${row.jogo}: ${row.periodo}`}>
                <div className="barra-legenda">
                  <span>{row.jogo} <small>{row.tipo_fonte === "reportado" ? "reportado" : "estimativa"}</small></span>
                  <strong>{numero(row.percentual, 1)}% da meta</strong>
                </div>
                <div className="trilho"><span className={row.tipo_fonte} style={{ width: `${Math.min(row.percentual, 100)}%` }} /></div>
              </div>
            ))}
          </div>

          <p className="nota-comparacao">
            As barras mostram o valor bruto convertido para reais dividido pela meta vitalícia do modelo. A conversão usa a PTAX de venda de {base.cotacao.data_ptax} ({base.cotacao.taxas_brl_por_unidade.USD} BRL/USD; {base.cotacao.taxas_brl_por_unidade.EUR} BRL/EUR), apenas como referência visual. Os períodos e escopos variam; os percentuais não são uma previsão nem uma comparação controlada.
          </p>

          <div className="tabela-rolagem">
            <table>
              <thead>
                <tr><th>Jogo / referência</th><th>Tipo</th><th>Plataforma e período</th><th>Valor publicado</th><th>Equivalente</th><th>Relação com a meta</th><th>Fonte</th></tr>
              </thead>
              <tbody>
                {linhas.map((row) => (
                  <tr key={row.id}>
                    <td><strong>{row.jogo}</strong><br /><small>{row.base_valor.replaceAll("_", " ")}</small></td>
                    <td><span className={`selo ${row.tipo_fonte}`}>{row.tipo_fonte === "reportado" ? "Reportado" : "Estimativa"}</span></td>
                    <td>{row.plataforma}<br /><small>{row.periodo}</small></td>
                    <td>{faixa(row)}{row.unidades != null && <><br /><small>{numero(row.unidades, 0)} unidades</small></>}</td>
                    <td>{row.convertido != null ? brl(row.convertido) : "—"}</td>
                    <td>{row.percentual != null ? `${numero(row.percentual, 1)}%` : "Não comparável"}</td>
                    <td><a href={row.fonte_url} target="_blank" rel="noreferrer">{row.fonte_nome}</a><br /><small>{row.confianca}</small></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="aviso-dados">
            <strong>Como interpretar:</strong> valores estimados não são números oficiais da Valve. Dados líquidos, valores sem definição de bruto/líquido e estimativas com outra unidade ficam fora das barras para evitar comparações incompatíveis. Cada linha mantém período, método, fonte e observações.
          </div>
        </>
      )}
    </section>
  );
}
