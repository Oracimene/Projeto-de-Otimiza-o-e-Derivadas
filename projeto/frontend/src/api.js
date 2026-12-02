// Todas as chamadas à API passam por aqui. Erros viram mensagens em português.

async function mensagemDeErro(resposta) {
  try {
    const { detail } = await resposta.json();
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail.map((d) => `${d.loc?.[d.loc.length - 1] ?? "campo"}: ${d.msg}`).join("; ");
    }
  } catch {
    /* corpo sem JSON */
  }
  return `Erro ${resposta.status} na API.`;
}

async function pedir(url, opcoes) {
  let resposta;
  try {
    resposta = await fetch(url, opcoes);
  } catch {
    throw new Error("Não foi possível falar com a API. Verifique se o back end está rodando.");
  }
  if (!resposta.ok) throw new Error(await mensagemDeErro(resposta));
  return resposta.status === 204 ? null : resposta.json();
}

const json = (corpo) => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(corpo),
});

export const saude = () => pedir("/api/saude");
export const criarAnalise = (entradas) => pedir("/api/analises", json(entradas));
export const listarAnalises = () => pedir("/api/analises");
export async function listarReferencias() {
  try {
    return await pedir("/api/referencias");
  } catch (erroApi) {
    // Permite abrir a demonstração mesmo com um backend antigo que ainda não tenha a rota nova.
    try {
      const resposta = await fetch("/referencias_mercado.json");
      if (!resposta.ok) throw erroApi;
      return { ...(await resposta.json()), modo_fallback: true };
    } catch {
      throw erroApi;
    }
  }
}
export const obterAnalise = (id) => pedir(`/api/analises/${id}`);
export const excluirAnalise = (id) => pedir(`/api/analises/${id}`, { method: "DELETE" });
export const importarAnalises = (formato, conteudo) => pedir("/api/analises/importar", json({ formato, conteudo }));
export const urlExportar = (formato) => `/api/analises/exportar?formato=${formato}`;
export const urlExportarReferencias = (formato, fallback = false) =>
  fallback ? `/referencias_mercado.${formato}` : `/api/referencias/exportar?formato=${formato}`;
