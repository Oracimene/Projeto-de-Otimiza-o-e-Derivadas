import katex from "katex";
import "katex/dist/katex.min.css";

// Renderiza uma equação LaTeX. O texto vem sempre de modelos fixos do próprio sistema.
export default function Formula({ latex }) {
  const html = katex.renderToString(latex, { displayMode: true, throwOnError: false });
  return <div className="formula" dangerouslySetInnerHTML={{ __html: html }} />;
}
