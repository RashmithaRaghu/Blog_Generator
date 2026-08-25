import { FileCheck2, RotateCcw } from "lucide-react";
import { renderMarkdown } from "../utils/markdown.jsx";

export function DraftView({ isGenerating, draft, onBackToOutline }) {
  if (isGenerating) {
    return (
      <div
        className="glass-card-static page-enter flex flex-col items-center justify-center text-center"
        style={{ padding: "4rem 2rem" }}
      >
        <span className="spinner spinner-dark" style={{ width: "2.5rem", height: "2.5rem", marginBottom: "1.25rem" }} />
        <h2 style={{ fontSize: "1.1rem", fontWeight: 700, color: "var(--text-primary)" }}>Generating your article...</h2>
        <p style={{ fontSize: "0.875rem", color: "var(--text-muted)", marginTop: "0.4rem", maxWidth: "26rem" }}>
          This calls Gemini with the full outline and brand facts -- it's the slow step, usually 20-60 seconds depending on
          article length.
        </p>
      </div>
    );
  }

  if (!draft) {
    return (
      <div className="glass-card-static page-enter text-center" style={{ padding: "4rem 2rem" }}>
        <p style={{ fontSize: "0.875rem", color: "var(--text-muted)" }}>
          No draft yet -- approve an outline in Step 2 to generate one.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-5 page-enter">
      <div className="glass-card-static" style={{ padding: "1.5rem" }}>
        <div className="flex items-start justify-between gap-4 flex-wrap">
          <div>
            <span className="badge" style={{ background: "var(--accent-primary-soft)", color: "var(--accent-section)" }}>
              Step 3: Draft
            </span>
            <h2
              className="flex items-center gap-2"
              style={{ fontSize: "1.25rem", fontWeight: 800, color: "var(--text-primary)", marginTop: "0.5rem" }}
            >
              <FileCheck2 className="w-5 h-5" style={{ color: "var(--status-success)" }} />
              Draft Generated
            </h2>
          </div>
          <button onClick={onBackToOutline} className="btn btn-secondary" style={{ padding: "0.55rem 1rem", fontSize: "0.8125rem" }}>
            <RotateCcw className="w-4 h-4" />
            Back to Outline
          </button>
        </div>

        <dl className="grid grid-cols-1 sm:grid-cols-2 gap-4" style={{ marginTop: "1.25rem" }}>
          <div>
            <dt className="field-label">Meta Title ({draft.metaTitle?.length ?? 0} chars)</dt>
            <dd style={{ fontSize: "0.875rem", color: "var(--text-secondary)" }}>{draft.metaTitle}</dd>
          </div>
          <div>
            <dt className="field-label">Meta Description ({draft.metaDescription?.length ?? 0} chars)</dt>
            <dd style={{ fontSize: "0.875rem", color: "var(--text-secondary)" }}>{draft.metaDescription}</dd>
          </div>
        </dl>

        {draft.seoCritique?.length > 0 && (
          <div style={{ marginTop: "1.25rem" }}>
            <dt className="field-label">SEO Score: {draft.seoScore}/100</dt>
            <ul style={{ fontSize: "0.8125rem", color: "var(--text-muted)", paddingLeft: "1.1rem" }}>
              {draft.seoCritique.map((c, i) => (
                <li key={i}>{c}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <div className="glass-card-static draft-prose" style={{ padding: "2rem" }}>
        {renderMarkdown(draft.content)}
      </div>
    </div>
  );
}
