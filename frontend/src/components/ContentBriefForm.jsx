import { useState } from "react";
import {
  Sparkles,
  FileText,
  Search,
  Building2,
  Link2,
  ShieldCheck,
  ChevronRight,
  ChevronLeft,
} from "lucide-react";

const STEPS = [
  { id: 1, title: "Topic & Audience", icon: FileText },
  { id: 2, title: "Keywords & SEO", icon: Search },
  { id: 3, title: "Brand & Voice", icon: Building2 },
  { id: 4, title: "Sources & URLs", icon: Link2 },
  { id: 5, title: "Approved Claims", icon: ShieldCheck },
];

function Field({ label, hint, required, children }) {
  return (
    <div>
      <label className="field-label">
        {label} {required && <span style={{ color: "var(--status-danger)" }}>*</span>}
      </label>
      {children}
      {hint && <p className="field-hint">{hint}</p>}
    </div>
  );
}

export function ContentBriefForm({ brief, brandFacts, onUpdateBrief, onUpdateBrandFacts, onGenerateOutline, isGenerating }) {
  const [activeStep, setActiveStep] = useState(1);

  const updateBrief = (field, value) => onUpdateBrief({ ...brief, [field]: value });
  const updateBrandFact = (field, value) => onUpdateBrandFacts({ ...brandFacts, [field]: value });

  const listToText = (list) => (list || []).join("\n");
  const textToList = (text) =>
    text
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean);

  return (
    <div className="glass-card-static page-enter" style={{ overflow: "hidden" }}>
      {/* Header */}
      <div
        style={{
          padding: "1.5rem",
          borderBottom: "1px solid var(--border-subtle)",
          background: "var(--surface-card-header)",
        }}
      >
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <h2
              className="flex items-center gap-2"
              style={{ fontSize: "1.25rem", fontWeight: 800, color: "var(--text-primary)" }}
            >
              <Sparkles className="w-5 h-5" style={{ color: "var(--accent-primary)" }} />
              Content Brief &amp; Strategy Setup
            </h2>
            <p style={{ fontSize: "0.875rem", color: "var(--text-secondary)" }}>
              Define target audience, keywords, brand facts, and approved claims before generating.
            </p>
          </div>
          <button
            onClick={onGenerateOutline}
            disabled={isGenerating || !brief.topic.trim()}
            className="btn btn-primary"
            style={{ padding: "0.65rem 1.25rem", fontSize: "0.875rem" }}
          >
            {isGenerating ? (
              <>
                <span className="spinner" />
                Analyzing Strategy...
              </>
            ) : (
              <>
                <Sparkles className="w-4 h-4" />
                Generate Outline
              </>
            )}
          </button>
        </div>

        {/* Step tabs */}
        <div className="segmented-track">
          {STEPS.map((step) => {
            const Icon = step.icon;
            const isActive = activeStep === step.id;
            return (
              <button
                key={step.id}
                onClick={() => setActiveStep(step.id)}
                className={`segmented-chip${isActive ? " active" : ""}`}
              >
                <div className="flex items-center gap-2">
                  <span
                    style={{
                      width: "1.25rem",
                      height: "1.25rem",
                      borderRadius: "9999px",
                      fontSize: "0.7rem",
                      fontWeight: 700,
                      display: "inline-flex",
                      alignItems: "center",
                      justifyContent: "center",
                      background: isActive ? "var(--accent-primary)" : "var(--surface-hover)",
                      color: isActive ? "#fff" : "var(--text-muted)",
                    }}
                  >
                    {step.id}
                  </span>
                  <Icon className="w-4 h-4" />
                  <span style={{ fontSize: "0.75rem", fontWeight: 600 }}>{step.title}</span>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Body */}
      <div style={{ padding: "1.75rem" }}>
        {activeStep === 1 && (
          <div className="space-y-5 page-enter">
            <Field label="Blog Topic / Headline Idea" required>
              <input
                type="text"
                className="glass-input"
                value={brief.topic}
                onChange={(e) => updateBrief("topic", e.target.value)}
                placeholder="e.g., Best Noise-Cancelling Headphones for Remote Work"
              />
            </Field>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Target Audience">
                <input
                  type="text"
                  className="glass-input"
                  value={brief.targetAudience}
                  onChange={(e) => updateBrief("targetAudience", e.target.value)}
                  placeholder="e.g., Remote workers, commuters"
                />
              </Field>
              <Field label="Article Type">
                <select
                  className="glass-select"
                  value={brief.articleType}
                  onChange={(e) => updateBrief("articleType", e.target.value)}
                >
                  <option value="Buyer's Guide">Buyer's Guide / Product Comparison</option>
                  <option value="How-To Guide">How-To / Step-by-Step Execution</option>
                  <option value="Listicle">Listicle / Resource Roundup</option>
                  <option value="Educational / Definition">Educational / Concept Deep Dive</option>
                  <option value="Thought Leadership">Thought Leadership / Industry Trends</option>
                  <option value="Case Study">Case Study</option>
                </select>
              </Field>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Target Word Count">
                <select
                  className="glass-select"
                  value={brief.desiredWordCount}
                  onChange={(e) => updateBrief("desiredWordCount", e.target.value)}
                >
                  <option value="Short (~800 words)">Short (~800 words)</option>
                  <option value="Medium (~1500 words)">Medium (~1500 words)</option>
                  <option value="Deep (~2300 words)">Deep (~2300 words)</option>
                </select>
              </Field>
              <Field label="Language & Variant">
                <div className="flex gap-2">
                  <select
                    className="glass-select"
                    style={{ width: "50%" }}
                    value={brief.language}
                    onChange={(e) => updateBrief("language", e.target.value)}
                  >
                    <option value="English">English</option>
                    <option value="Spanish">Spanish</option>
                    <option value="French">French</option>
                    <option value="German">German</option>
                  </select>
                  <select
                    className="glass-select"
                    style={{ width: "50%" }}
                    value={brief.englishVariant}
                    onChange={(e) => updateBrief("englishVariant", e.target.value)}
                  >
                    <option value="American">American US</option>
                    <option value="British">British UK</option>
                    <option value="Indian">Indian IN</option>
                  </select>
                </div>
              </Field>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Target Country">
                <input
                  type="text"
                  className="glass-input"
                  value={brief.targetCountry}
                  onChange={(e) => updateBrief("targetCountry", e.target.value)}
                  placeholder="e.g. United States, India, Global"
                />
              </Field>
              <Field label="Target City" hint="Optional -- used for local SEO (title tag format).">
                <input
                  type="text"
                  className="glass-input"
                  value={brief.targetCity || ""}
                  onChange={(e) => updateBrief("targetCity", e.target.value)}
                  placeholder="e.g. Pune, Austin"
                />
              </Field>
            </div>
          </div>
        )}

        {activeStep === 2 && (
          <div className="space-y-5 page-enter">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Primary Keyword" hint="The main search query you want to rank for.">
                <input
                  type="text"
                  className="glass-input"
                  value={brief.primaryKeyword}
                  onChange={(e) => updateBrief("primaryKeyword", e.target.value)}
                  placeholder="e.g. best noise cancelling headphones"
                />
              </Field>
              <Field label="Search Intent">
                <select
                  className="glass-select"
                  value={brief.searchIntent}
                  onChange={(e) => updateBrief("searchIntent", e.target.value)}
                >
                  <option value="Informational">Informational (Learning & Answers)</option>
                  <option value="Commercial">Commercial (Comparing Options)</option>
                  <option value="Transactional">Transactional (Ready to Buy)</option>
                  <option value="Navigational">Navigational (Specific Brand)</option>
                </select>
              </Field>
            </div>

            <Field label="Secondary & LSI Keywords" hint="Comma-separated; will be woven in naturally, not stuffed.">
              <textarea
                rows={3}
                className="glass-textarea"
                value={brief.secondaryKeywords}
                onChange={(e) => updateBrief("secondaryKeywords", e.target.value)}
                placeholder="e.g., wireless anc headphones, travel headphones"
              />
            </Field>
          </div>
        )}

        {activeStep === 3 && (
          <div className="space-y-5 page-enter">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Brand / Company Name">
                <input
                  type="text"
                  className="glass-input"
                  value={brief.brandName}
                  onChange={(e) => {
                    updateBrief("brandName", e.target.value);
                    updateBrandFact("companyName", e.target.value);
                  }}
                  placeholder="e.g. Acme Audio"
                />
              </Field>
              <Field label="Point of View">
                <select
                  className="glass-select"
                  value={brief.pointOfView}
                  onChange={(e) => updateBrief("pointOfView", e.target.value)}
                >
                  <option value="neutral-editorial">Neutral Editorial (3rd person)</option>
                  <option value="first-person">First-Person Brand Voice ("We")</option>
                </select>
              </Field>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Tone of Voice">
                <input
                  type="text"
                  className="glass-input"
                  value={brief.toneOfVoice}
                  onChange={(e) => updateBrief("toneOfVoice", e.target.value)}
                  placeholder="e.g., Authoritative, warm, practical"
                />
              </Field>
              <Field label="Call to Action (CTA)">
                <input
                  type="text"
                  className="glass-input"
                  value={brief.callToAction}
                  onChange={(e) => updateBrief("callToAction", e.target.value)}
                  placeholder="e.g., Shop the 2026 collection"
                />
              </Field>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Product / Service Details">
                <textarea
                  rows={2}
                  className="glass-textarea"
                  value={brief.productInfo || ""}
                  onChange={(e) => updateBrief("productInfo", e.target.value)}
                  placeholder="Details regarding products mentioned in the post..."
                />
              </Field>
              <Field label="Words or Claims to Avoid">
                <textarea
                  rows={2}
                  className="glass-textarea"
                  value={brief.wordsToAvoid || ""}
                  onChange={(e) => updateBrief("wordsToAvoid", e.target.value)}
                  placeholder="e.g., 'cheapest', 'guaranteed', 'best in world'"
                />
              </Field>
            </div>
          </div>
        )}

        {activeStep === 4 && (
          <div className="space-y-5 page-enter">
            <Field label="Source URLs & Reference Materials">
              <textarea
                rows={2}
                className="glass-textarea"
                value={brief.sourceUrls || ""}
                onChange={(e) => updateBrief("sourceUrls", e.target.value)}
                placeholder="Paste reference links, study URLs, or data sources for factual citation..."
              />
            </Field>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Internal URLs to Link">
                <textarea
                  rows={2}
                  className="glass-textarea"
                  value={brief.internalUrls || ""}
                  onChange={(e) => updateBrief("internalUrls", e.target.value)}
                  placeholder={"https://example.com/shop\nhttps://example.com/guides"}
                />
              </Field>
              <Field label="Competitor or Reference URLs">
                <textarea
                  rows={2}
                  className="glass-textarea"
                  value={brief.competitorUrls || ""}
                  onChange={(e) => updateBrief("competitorUrls", e.target.value)}
                  placeholder="Paste competitor links to analyze and outperform..."
                />
              </Field>
            </div>

            <Field label="Custom Generation Instructions">
              <textarea
                rows={2}
                className="glass-textarea"
                value={brief.customInstructions || ""}
                onChange={(e) => updateBrief("customInstructions", e.target.value)}
                placeholder="Any special editorial guidelines or structure instructions..."
              />
            </Field>
          </div>
        )}

        {activeStep === 5 && (
          <div className="space-y-5 page-enter">
            <div
              className="flex items-start gap-2.5"
              style={{
                background: "rgba(245, 158, 11, 0.08)",
                border: "1px solid rgba(245, 158, 11, 0.3)",
                borderRadius: "0.875rem",
                padding: "1rem",
                fontSize: "0.75rem",
                color: "#92400e",
              }}
            >
              <ShieldCheck className="w-5 h-5 shrink-0" style={{ color: "var(--status-warning)" }} />
              <div>
                <strong style={{ display: "block", marginBottom: "0.15rem" }}>Strict Zero-Fabrication Mandate</strong>
                Gemini will only make company-specific claims supported by these approved facts. It will never invent
                prices, discounts, policies, or certifications.
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Company Description">
                <textarea
                  rows={2}
                  className="glass-textarea"
                  value={brandFacts.companyDescription || ""}
                  onChange={(e) => updateBrandFact("companyDescription", e.target.value)}
                  placeholder="Verified summary of what your business does..."
                />
              </Field>
              <Field label="Products & Services">
                <textarea
                  rows={2}
                  className="glass-textarea"
                  value={brandFacts.productsAndServices || ""}
                  onChange={(e) => updateBrandFact("productsAndServices", e.target.value)}
                  placeholder="Exact product names, features, and offerings..."
                />
              </Field>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <Field label="Shipping Policy">
                <input
                  type="text"
                  className="glass-input"
                  value={brandFacts.shippingPolicy || ""}
                  onChange={(e) => updateBrandFact("shippingPolicy", e.target.value)}
                  placeholder="e.g. Free shipping over $50"
                />
              </Field>
              <Field label="Return Policy">
                <input
                  type="text"
                  className="glass-input"
                  value={brandFacts.returnPolicy || ""}
                  onChange={(e) => updateBrandFact("returnPolicy", e.target.value)}
                  placeholder="e.g. 30-day hassle-free returns"
                />
              </Field>
              <Field label="Active Discounts">
                <input
                  type="text"
                  className="glass-input"
                  value={brandFacts.discountsAndOffers || ""}
                  onChange={(e) => updateBrandFact("discountsAndOffers", e.target.value)}
                  placeholder="e.g. 15% off with code SAVE15"
                />
              </Field>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <Field label="Approved Claims" hint="One per line -- verified facts Gemini is allowed to state as claims.">
                <textarea
                  rows={3}
                  className="glass-textarea"
                  value={listToText(brandFacts.approvedClaims)}
                  onChange={(e) => updateBrandFact("approvedClaims", textToList(e.target.value))}
                  placeholder={"FSC-certified materials\nOver 50,000 satisfied customers"}
                />
              </Field>
              <Field label="Prohibited Claims" hint="One per line -- phrases Gemini must never use.">
                <textarea
                  rows={3}
                  className="glass-textarea"
                  value={listToText(brandFacts.prohibitedClaims)}
                  onChange={(e) => updateBrandFact("prohibitedClaims", textToList(e.target.value))}
                  placeholder={"cheapest on the internet\nguaranteed results"}
                />
              </Field>
            </div>
          </div>
        )}

        {/* Footer nav */}
        <div
          className="flex items-center justify-between"
          style={{ marginTop: "2rem", paddingTop: "1.25rem", borderTop: "1px solid var(--border-subtle)" }}
        >
          <button
            disabled={activeStep === 1}
            onClick={() => setActiveStep((s) => Math.max(1, s - 1))}
            className="btn btn-secondary"
            style={{ padding: "0.55rem 1rem", fontSize: "0.8125rem" }}
          >
            <ChevronLeft className="w-4 h-4" />
            Previous
          </button>

          {activeStep < 5 ? (
            <button
              onClick={() => setActiveStep((s) => Math.min(5, s + 1))}
              className="btn btn-secondary"
              style={{ padding: "0.65rem 1.1rem", fontSize: "0.8125rem" }}
            >
              Next Step
              <ChevronRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              onClick={onGenerateOutline}
              disabled={isGenerating || !brief.topic.trim()}
              className="btn btn-primary"
              style={{ padding: "0.7rem 1.35rem", fontSize: "0.875rem" }}
            >
              <Sparkles className="w-4 h-4" />
              Generate Outline
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
