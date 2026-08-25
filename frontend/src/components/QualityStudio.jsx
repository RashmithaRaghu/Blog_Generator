import { ShieldCheck, CheckCircle2, AlertTriangle, RotateCcw } from "lucide-react";
import { renderMarkdown } from "../utils/markdown.jsx";
import { ChatSidebar } from "./ChatSidebar.jsx";

// The 5 badges asked for: readability, AEO compliance, heading structure,
// repetition, factual support. "Readability" uses the direct Flesch-based
// boolean from aeoDetails (a real signal) rather than the blended
// `clarity` category score, since the two are meant to read as distinct.
function badgeSpecsFor(report) {
  const pass = (score) => score >= 70; // threshold not specified by the task; 70 chosen to match backend's own "Needs Minor Review" cutoff area
  return [
    { label: "Readability", pass: report.aeoDetails?.readabilityCompliant ?? false },
    { label: "AEO Compliance", pass: pass(report.categories.aeoCompliance) },
    { label: "Heading Structure", pass: pass(report.categories.headingStructure) },
    { label: "Repetition", pass: pass(report.categories.repetition) },
    { label: "Factual Support", pass: pass(report.categories.factualSupport) },
  ];
}

function ComplianceBadge({ label, pass }) {
  return (
    <span
      className="badge"
      style={{
        background: pass ? "rgba(16,185,129,0.12)" : "rgba(245,158,11,0.12)",
        color: pass ? "var(--status-success)" : "var(--status-warning)",
      }}
    >
      {pass ? <CheckCircle2 className="w-3 h-3" /> : <AlertTriangle className="w-3 h-3" />}
      {label}
    </span>
  );
}

function readinessLabel(overallScore) {
  if (overallScore >= 85) return { text: "Ready to publish", color: "var(--status-success)" };
  if (overallScore >= 65) return { text: "Minor review", color: "var(--status-warning)" };
  return { text: "Needs revision", color: "var(--status-danger)" };
}

function ScoreCard({ label, value, accent }) {
  return (
    <div className="glass-card-static" style={{ padding: "1.1rem 1.25rem", flex: 1 }}>
      <div className="field-label" style={{ textTransform: "uppercase", letterSpacing: "0.06em", fontSize: "0.68rem" }}>
        {label}
      </div>
      <div style={{ fontSize: "1.6rem", fontWeight: 800, color: accent || "var(--text-primary)", marginTop: "0.2rem" }}>
        {value}
      </div>
    </div>
  );
}

export function QualityStudio({ draft, qualityReport, isLoadingReport, onRunQualityCheck, onDraftUpdated }) {
  const wordCount = (draft?.content || "").split(/\s+/).filter(Boolean).length;

  return (
    <div className="space-y-5 page-enter">
      <div className="glass-card-static flex items-center justify-between flex-wrap gap-3" style={{ padding: "1.25rem 1.5rem" }}>
        <div>
          <span className="badge" style={{ background: "var(--accent-primary-soft)", color: "var(--accent-section)" }}>
            Step 4: Quality Studio
          </span>
          <h2
            className="flex items-center gap-2"
            style={{ fontSize: "1.25rem", fontWeight: 800, color: "var(--text-primary)", marginTop: "0.5rem" }}
          >
            <ShieldCheck className="w-5 h-5" style={{ color: "var(--accent-primary)" }} />
            Review &amp; Refine
          </h2>
        </div>
        <button onClick={onRunQualityCheck} disabled={isLoadingReport} className="btn btn-secondary" style={{ padding: "0.6rem 1rem", fontSize: "0.8125rem" }}>
          {isLoadingReport ? <span className="spinner spinner-dark" /> : <RotateCcw className="w-4 h-4" />}
          Re-run Quality Check
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5" style={{ alignItems: "stretch" }}>
        {/* Left panel: draft preview + AEO badges */}
        <div className="lg:col-span-2 glass-card-static draft-prose" style={{ padding: "1.75rem" }}>
          {qualityReport && (
            <div className="flex flex-wrap gap-2" style={{ marginBottom: "1.25rem" }}>
              {badgeSpecsFor(qualityReport).map((b) => (
                <ComplianceBadge key={b.label} {...b} />
              ))}
            </div>
          )}
          {isLoadingReport && !qualityReport && (
            <div className="flex items-center gap-2" style={{ fontSize: "0.8125rem", color: "var(--text-muted)", marginBottom: "1.25rem" }}>
              <span className="spinner spinner-dark" />
              Running quality checks...
            </div>
          )}
          {draft ? renderMarkdown(draft.content) : <p style={{ color: "var(--text-muted)" }}>No draft available.</p>}
        </div>

        {/* Right panel: chat sidebar */}
        <div className="lg:col-span-1">
          <ChatSidebar currentDraft={draft?.content || ""} onDraftUpdated={onDraftUpdated} />
        </div>
      </div>

      {/* Score cards */}
      <div className="flex flex-col sm:flex-row gap-4">
        <ScoreCard label="Overall Score" value={qualityReport ? `${qualityReport.overallScore}/100` : "--"} />
        <ScoreCard label="Word Count" value={wordCount.toLocaleString()} />
        <ScoreCard
          label="Readiness"
          value={qualityReport ? readinessLabel(qualityReport.overallScore).text : "--"}
          accent={qualityReport ? readinessLabel(qualityReport.overallScore).color : undefined}
        />
      </div>
    </div>
  );
}
