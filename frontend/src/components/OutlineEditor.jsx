import { useState } from "react";
import { ListTree, Plus, Trash2, ArrowUp, ArrowDown, Sparkles, CheckCircle2, Edit3 } from "lucide-react";

export function OutlineEditor({ outline, onChangeOutline, onApproveOutline, onExpandSection, isGeneratingBlog, isExpandingSectionId }) {
  const [editingTitle, setEditingTitle] = useState(false);
  const [titleText, setTitleText] = useState(outline.title || "");
  const [newSectionHeading, setNewSectionHeading] = useState("");

  const saveTitle = () => {
    onChangeOutline({ ...outline, title: titleText });
    setEditingTitle(false);
  };

  const toggleSectionChecked = (sectionId) => {
    onChangeOutline({
      ...outline,
      sections: outline.sections.map((s) => (s.id === sectionId ? { ...s, checked: !s.checked } : s)),
    });
  };

  const toggleSubheadingChecked = (sectionId, subId) => {
    onChangeOutline({
      ...outline,
      sections: outline.sections.map((s) =>
        s.id === sectionId
          ? { ...s, subheadings: s.subheadings.map((sub) => (sub.id === subId ? { ...sub, checked: !sub.checked } : sub)) }
          : s
      ),
    });
  };

  const updateSectionHeading = (sectionId, heading) => {
    onChangeOutline({
      ...outline,
      sections: outline.sections.map((s) => (s.id === sectionId ? { ...s, heading } : s)),
    });
  };

  const updateSubheadingText = (sectionId, subId, text) => {
    onChangeOutline({
      ...outline,
      sections: outline.sections.map((s) =>
        s.id === sectionId ? { ...s, subheadings: s.subheadings.map((sub) => (sub.id === subId ? { ...sub, text } : sub)) } : s
      ),
    });
  };

  const moveSection = (index, direction) => {
    const targetIdx = direction === "up" ? index - 1 : index + 1;
    if (targetIdx < 0 || targetIdx >= outline.sections.length) return;
    const sections = [...outline.sections];
    [sections[index], sections[targetIdx]] = [sections[targetIdx], sections[index]];
    onChangeOutline({ ...outline, sections });
  };

  const deleteSection = (sectionId) => {
    onChangeOutline({ ...outline, sections: outline.sections.filter((s) => s.id !== sectionId) });
  };

  const addSection = () => {
    if (!newSectionHeading.trim()) return;
    onChangeOutline({
      ...outline,
      sections: [...outline.sections, { id: `sec-${Date.now()}`, heading: newSectionHeading.trim(), checked: true, subheadings: [] }],
    });
    setNewSectionHeading("");
  };

  const addSubheading = (sectionId, text) => {
    if (!text.trim()) return;
    onChangeOutline({
      ...outline,
      sections: outline.sections.map((s) =>
        s.id === sectionId
          ? { ...s, subheadings: [...s.subheadings, { id: `sub-${Date.now()}`, text: text.trim(), checked: true }] }
          : s
      ),
    });
  };

  const deleteSubheading = (sectionId, subId) => {
    onChangeOutline({
      ...outline,
      sections: outline.sections.map((s) => (s.id === sectionId ? { ...s, subheadings: s.subheadings.filter((sub) => sub.id !== subId) } : s)),
    });
  };

  const approvedCount = outline.sections.filter((s) => s.checked).length;

  return (
    <div className="glass-card-static page-enter" style={{ overflow: "hidden" }}>
      {/* Header */}
      <div
        className="flex flex-wrap items-center justify-between gap-4"
        style={{ padding: "1.5rem", borderBottom: "1px solid var(--border-subtle)", background: "var(--surface-card-header)" }}
      >
        <div>
          <span className="badge" style={{ background: "var(--accent-primary-soft)", color: "var(--accent-section)" }}>
            Step 2: Review &amp; Customize Outline
          </span>
          <h2
            className="flex items-center gap-2"
            style={{ fontSize: "1.25rem", fontWeight: 800, color: "var(--text-primary)", marginTop: "0.5rem" }}
          >
            <ListTree className="w-5 h-5" style={{ color: "var(--accent-primary)" }} />
            Article Structure &amp; Headings
          </h2>
          <p style={{ fontSize: "0.875rem", color: "var(--text-secondary)" }}>
            Edit, reorder, add, or delete sections. Each section should answer a distinct reader question.
          </p>
        </div>

        <button
          onClick={onApproveOutline}
          disabled={isGeneratingBlog || approvedCount === 0}
          className="btn"
          style={{
            padding: "0.75rem 1.35rem",
            fontSize: "0.875rem",
            fontWeight: 700,
            borderRadius: "0.875rem",
            background: "var(--status-success)",
            color: "#fff",
            boxShadow: "0 2px 8px rgba(16,185,129,0.35)",
          }}
        >
          {isGeneratingBlog ? (
            <>
              <span className="spinner" />
              Generating Full Article...
            </>
          ) : (
            <>
              <CheckCircle2 className="w-5 h-5" />
              Approve Outline &amp; Generate Article
            </>
          )}
        </button>
      </div>

      <div className="space-y-6" style={{ padding: "1.75rem" }}>
        {/* Title */}
        <div
          style={{
            padding: "1rem",
            borderRadius: "0.875rem",
            border: "1px solid var(--border-subtle)",
            background: "var(--accent-primary-soft)",
          }}
        >
          <label
            className="field-label"
            style={{ textTransform: "uppercase", letterSpacing: "0.06em", fontSize: "0.68rem", color: "var(--accent-section)" }}
          >
            H1 Article Title
          </label>
          {editingTitle ? (
            <div className="flex gap-2">
              <input
                type="text"
                className="glass-input"
                value={titleText}
                onChange={(e) => setTitleText(e.target.value)}
                style={{ fontWeight: 700 }}
              />
              <button onClick={saveTitle} className="btn btn-primary" style={{ padding: "0.5rem 1rem", fontSize: "0.8125rem" }}>
                Save
              </button>
            </div>
          ) : (
            <div className="flex items-center justify-between gap-3">
              <h3 style={{ fontSize: "1.1rem", fontWeight: 700, color: "var(--text-primary)" }}>{outline.title}</h3>
              <button
                onClick={() => {
                  setTitleText(outline.title);
                  setEditingTitle(true);
                }}
                className="btn-icon"
                style={{ color: "var(--accent-primary)", padding: "0.4rem", borderRadius: "0.625rem" }}
                title="Edit Title"
              >
                <Edit3 className="w-4 h-4" />
              </button>
            </div>
          )}
        </div>

        {/* Sections */}
        <div className="space-y-4">
          {outline.sections.map((sec, idx) => (
            <div
              key={sec.id}
              style={{
                padding: "1.1rem",
                borderRadius: "1rem",
                border: "1px solid var(--border-subtle)",
                background: sec.checked ? "var(--surface-card)" : "var(--surface-hover)",
                opacity: sec.checked ? 1 : 0.6,
              }}
            >
              <div className="flex items-center justify-between gap-3 mb-3">
                <div className="flex items-center gap-3 flex-1">
                  <input type="checkbox" checked={sec.checked} onChange={() => toggleSectionChecked(sec.id)} className="w-4 h-4" />
                  <span className="badge" style={{ background: "var(--surface-hover)", color: "var(--text-secondary)" }}>
                    H2 #{idx + 1}
                  </span>
                  <input
                    type="text"
                    value={sec.heading}
                    onChange={(e) => updateSectionHeading(sec.id, e.target.value)}
                    style={{
                      flex: 1,
                      padding: "0.35rem 0.5rem",
                      borderRadius: "0.5rem",
                      border: "1px solid transparent",
                      fontWeight: 700,
                      fontSize: "1rem",
                      color: "var(--text-primary)",
                      background: "transparent",
                    }}
                    onFocus={(e) => (e.target.style.border = "1px solid var(--accent-primary)")}
                    onBlur={(e) => (e.target.style.border = "1px solid transparent")}
                  />
                </div>

                <div className="flex items-center gap-1">
                  <button onClick={() => moveSection(idx, "up")} disabled={idx === 0} className="btn-icon" title="Move up">
                    <ArrowUp className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => moveSection(idx, "down")}
                    disabled={idx === outline.sections.length - 1}
                    className="btn-icon"
                    title="Move down"
                  >
                    <ArrowDown className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => onExpandSection(sec.id, sec.heading)}
                    disabled={isExpandingSectionId === sec.id}
                    className="badge"
                    style={{
                      background: "var(--accent-primary-soft)",
                      color: "var(--accent-section)",
                      cursor: "pointer",
                      border: "none",
                    }}
                    title="Expand section with AI suggestions"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    {isExpandingSectionId === sec.id ? "Expanding..." : "+ AI Points"}
                  </button>
                  <button
                    onClick={() => deleteSection(sec.id)}
                    className="btn-icon"
                    style={{ color: "var(--status-danger)" }}
                    title="Delete section"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>

              <div className="space-y-2" style={{ paddingLeft: "1.9rem" }}>
                {sec.subheadings.map((sub) => (
                  <div key={sub.id} className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2 flex-1">
                      <input
                        type="checkbox"
                        checked={sub.checked}
                        onChange={() => toggleSubheadingChecked(sec.id, sub.id)}
                        className="w-3.5 h-3.5"
                      />
                      <span style={{ fontSize: "0.65rem", fontWeight: 700, color: "var(--text-muted)" }}>H3</span>
                      <input
                        type="text"
                        value={sub.text}
                        onChange={(e) => updateSubheadingText(sec.id, sub.id, e.target.value)}
                        style={{
                          flex: 1,
                          padding: "0.15rem 0.4rem",
                          borderRadius: "0.4rem",
                          border: "1px solid transparent",
                          fontSize: "0.8125rem",
                          color: "var(--text-secondary)",
                          background: "transparent",
                        }}
                      />
                    </div>
                    <button
                      onClick={() => deleteSubheading(sec.id, sub.id)}
                      style={{ color: "var(--text-muted)", padding: "0.2rem" }}
                      title="Delete subheading"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}

                <input
                  type="text"
                  placeholder="+ Add custom subheading point..."
                  className="glass-input"
                  style={{ width: "16rem", fontSize: "0.75rem", padding: "0.35rem 0.6rem" }}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      addSubheading(sec.id, e.target.value);
                      e.target.value = "";
                    }
                  }}
                />
              </div>
            </div>
          ))}
        </div>

        {/* Add section */}
        <div className="flex gap-2" style={{ padding: "1rem", borderRadius: "0.875rem", border: "1px dashed var(--border-default)" }}>
          <input
            type="text"
            value={newSectionHeading}
            onChange={(e) => setNewSectionHeading(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && addSection()}
            placeholder="Type a new section heading (H2)..."
            className="glass-input"
          />
          <button onClick={addSection} className="btn btn-secondary" style={{ padding: "0.6rem 1rem", fontSize: "0.8125rem" }}>
            <Plus className="w-4 h-4" />
            Add Section
          </button>
        </div>
      </div>
    </div>
  );
}
