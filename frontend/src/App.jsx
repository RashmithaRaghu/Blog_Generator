import { useState } from "react";
import { Sparkles, FileText, ListTree, FileCheck2, ShieldCheck, AlertTriangle, FlaskConical } from "lucide-react";
import { ContentBriefForm } from "./components/ContentBriefForm.jsx";
import { OutlineEditor } from "./components/OutlineEditor.jsx";
import { DraftView } from "./components/DraftView.jsx";
import { QualityStudio } from "./components/QualityStudio.jsx";
import { api, MOCK_MODE } from "./api/client.js";

const DEFAULT_BRIEF = {
  topic: "Best Noise-Cancelling Headphones for Remote Work",
  primaryKeyword: "best noise cancelling headphones",
  secondaryKeywords: "wireless anc headphones, travel headphones",
  targetAudience: "Remote workers and frequent commuters",
  searchIntent: "Commercial",
  targetCountry: "United States",
  targetCity: "",
  language: "English",
  englishVariant: "American",
  toneOfVoice: "Authoritative, practical, engaging",
  articleType: "Buyer's Guide",
  desiredWordCount: "Medium (~1500 words)",
  brandName: "",
  pointOfView: "neutral-editorial",
  callToAction: "",
  productInfo: "",
  importantFacts: "",
  wordsToAvoid: "",
  competitorUrls: "",
  internalUrls: "",
  sourceUrls: "",
  customInstructions: "",
};

const DEFAULT_BRAND_FACTS = {
  companyName: "",
  companyDescription: "",
  productsAndServices: "",
  shippingPolicy: "",
  returnPolicy: "",
  discountsAndOffers: "",
  approvedClaims: [],
  prohibitedClaims: [],
};

const STAGES = [
  { id: "brief", label: "1. Content Brief", icon: FileText },
  { id: "outline", label: "2. Outline Approval", icon: ListTree },
  { id: "draft", label: "3. Draft", icon: FileCheck2 },
  { id: "quality", label: "4. Quality Studio", icon: ShieldCheck },
];

export default function App() {
  const [currentStage, setCurrentStage] = useState("brief");

  const [brief, setBrief] = useState(DEFAULT_BRIEF);
  const [brandFacts, setBrandFacts] = useState(DEFAULT_BRAND_FACTS);
  const [outline, setOutline] = useState(null);
  const [draft, setDraft] = useState(null);
  const [qualityReport, setQualityReport] = useState(null);

  const [isGeneratingOutline, setIsGeneratingOutline] = useState(false);
  const [isGeneratingBlog, setIsGeneratingBlog] = useState(false);
  const [isExpandingSectionId, setIsExpandingSectionId] = useState(null);
  const [isLoadingReport, setIsLoadingReport] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);

  const handleGenerateOutline = async () => {
    setErrorMsg(null);
    setIsGeneratingOutline(true);
    try {
      const data = await api.generateOutline(brief, brandFacts);
      if (data.sections && data.sections.length > 0) {
        setOutline(data);
        setCurrentStage("outline");
      } else {
        throw new Error("Invalid outline generated.");
      }
    } catch (err) {
      setErrorMsg(err.message || "Failed to generate outline.");
    } finally {
      setIsGeneratingOutline(false);
    }
  };

  const handleExpandSection = async (sectionId, heading) => {
    setIsExpandingSectionId(sectionId);
    try {
      const targetSec = outline.sections.find((s) => s.id === sectionId);
      const data = await api.expandOutlineItem(brief.topic, heading, targetSec?.subheadings.map((s) => s.text) || []);
      if (data.newSubheadings && Array.isArray(data.newSubheadings)) {
        setOutline({
          ...outline,
          sections: outline.sections.map((s) =>
            s.id === sectionId
              ? {
                  ...s,
                  subheadings: [
                    ...s.subheadings,
                    ...data.newSubheadings.map((text, i) => ({ id: `sub-exp-${Date.now()}-${i}`, text, checked: true })),
                  ],
                }
              : s
          ),
        });
      }
    } catch (err) {
      setErrorMsg(`Failed to expand section: ${err.message}`);
    } finally {
      setIsExpandingSectionId(null);
    }
  };

  const handleApproveOutline = async () => {
    setErrorMsg(null);
    setCurrentStage("draft");
    setIsGeneratingBlog(true);
    try {
      const data = await api.generateBlog(brief, brandFacts, outline);
      if (data.content) {
        setDraft(data);
      } else {
        throw new Error("No content returned from generate-blog.");
      }
    } catch (err) {
      setErrorMsg(err.message || "Failed to generate the article.");
    } finally {
      setIsGeneratingBlog(false);
    }
  };

  const handleRunQualityCheck = async () => {
    if (!draft) return;
    setErrorMsg(null);
    setIsLoadingReport(true);
    try {
      const report = await api.qualityReport(draft.content, draft.metaTitle, draft.metaDescription, brief, brandFacts);
      setQualityReport(report);
    } catch (err) {
      setErrorMsg(err.message || "Failed to run quality check.");
    } finally {
      setIsLoadingReport(false);
    }
  };

  const handleEnterQualityStudio = () => {
    setCurrentStage("quality");
    if (!qualityReport) handleRunQualityCheck();
  };

  const handleDraftUpdatedFromChat = (updatedContent) => {
    setDraft((prev) => (prev ? { ...prev, content: updatedContent } : prev));
    setQualityReport(null); // stale after an edit -- re-run to see updated scores
  };

  return (
    <div style={{ minHeight: "100vh" }}>
      <div className="atmosphere" />

      <header
        className="glass-panel"
        style={{ position: "sticky", top: 0, zIndex: 40, borderRadius: 0 }}
      >
        <div
          className="flex items-center justify-between flex-wrap gap-3"
          style={{ maxWidth: "72rem", margin: "0 auto", padding: "0 1.5rem", height: "var(--topbar-height)" }}
        >
          <div className="flex items-center gap-3">
            <div
              className="flex items-center justify-center"
              style={{
                width: "2.5rem",
                height: "2.5rem",
                borderRadius: "0.875rem",
                background: "linear-gradient(135deg, #6366f1, #7c3aed)",
                color: "#fff",
              }}
            >
              <Sparkles className="w-5 h-5" />
            </div>
            <div>
              <h1 style={{ fontSize: "0.95rem", fontWeight: 800, color: "var(--text-primary)", letterSpacing: "-0.01em" }}>
                Blog Generator
              </h1>
              {MOCK_MODE && (
                <span
                  className="badge flex items-center gap-1"
                  style={{ background: "rgba(245,158,11,0.12)", color: "var(--status-warning)", marginTop: "0.1rem" }}
                >
                  <FlaskConical className="w-3 h-3" />
                  Mock mode
                </span>
              )}
            </div>
          </div>

          <nav className="segmented-track" style={{ background: "transparent", padding: 0, gap: "0.5rem" }}>
            {STAGES.map((stage) => {
              const Icon = stage.icon;
              const isActive = currentStage === stage.id;
              const isDisabled =
                (stage.id === "draft" && !draft && !isGeneratingBlog) || (stage.id === "quality" && !draft);
              return (
                <button
                  key={stage.id}
                  disabled={isDisabled}
                  onClick={() => {
                    if (isDisabled) return;
                    if (stage.id === "quality") handleEnterQualityStudio();
                    else setCurrentStage(stage.id);
                  }}
                  className={`segmented-chip${isActive ? " active" : ""}`}
                  style={{ flex: "0 0 auto" }}
                >
                  <span className="flex items-center gap-1.5" style={{ fontSize: "0.75rem", fontWeight: 600 }}>
                    <Icon className="w-3.5 h-3.5" />
                    {stage.label}
                  </span>
                </button>
              );
            })}
          </nav>
        </div>
      </header>

      <main className="space-y-5" style={{ maxWidth: "72rem", margin: "0 auto", padding: "2rem 1.5rem" }}>
        {errorMsg && (
          <div
            className="flex items-start justify-between gap-3 page-enter"
            style={{
              padding: "1rem",
              borderRadius: "0.875rem",
              background: "rgba(220,38,38,0.08)",
              border: "1px solid rgba(220,38,38,0.25)",
              color: "var(--status-danger)",
              fontSize: "0.8125rem",
              fontWeight: 600,
            }}
          >
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0" />
              <span>{errorMsg}</span>
            </div>
            <button onClick={() => setErrorMsg(null)} style={{ fontWeight: 700 }}>
              Dismiss
            </button>
          </div>
        )}

        {currentStage === "brief" && (
          <ContentBriefForm
            brief={brief}
            brandFacts={brandFacts}
            onUpdateBrief={setBrief}
            onUpdateBrandFacts={setBrandFacts}
            onGenerateOutline={handleGenerateOutline}
            isGenerating={isGeneratingOutline}
          />
        )}

        {currentStage === "outline" && outline && (
          <OutlineEditor
            outline={outline}
            onChangeOutline={setOutline}
            onApproveOutline={handleApproveOutline}
            onExpandSection={handleExpandSection}
            isGeneratingBlog={isGeneratingBlog}
            isExpandingSectionId={isExpandingSectionId}
          />
        )}

        {currentStage === "draft" && (
          <DraftView isGenerating={isGeneratingBlog} draft={draft} onBackToOutline={() => setCurrentStage("outline")} />
        )}

        {currentStage === "quality" && (
          <QualityStudio
            draft={draft}
            qualityReport={qualityReport}
            isLoadingReport={isLoadingReport}
            onRunQualityCheck={handleRunQualityCheck}
            onDraftUpdated={handleDraftUpdatedFromChat}
          />
        )}
      </main>
    </div>
  );
}
