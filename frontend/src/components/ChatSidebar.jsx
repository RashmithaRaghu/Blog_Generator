import { useState } from "react";
import { Send, MessageSquare } from "lucide-react";
import { api } from "../api/client.js";

// Same non-streaming request/response pattern as Blog Optimizer's own
// send() (CONTEXT.md): one fetch, one JSON reply per turn, no SSE/
// WebSocket. Local useState only for messages/input/busy/sessionId --
// no new state library.
export function ChatSidebar({ currentDraft, onDraftUpdated }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [sessionId, setSessionId] = useState(null);

  const send = async (text) => {
    const msg = (text ?? input).trim();
    if (!msg || busy) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", content: msg }]);
    setBusy(true);
    try {
      const res = await api.chat(msg, sessionId, currentDraft);
      setSessionId(res.session_id);
      setMessages((m) => [...m, { role: "assistant", content: res.reply || "..." }]);
      if (res.updated_draft) {
        onDraftUpdated(res.updated_draft);
      }
    } catch (err) {
      setMessages((m) => [...m, { role: "assistant", content: `Error: ${err.message}` }]);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="glass-card-static flex flex-col" style={{ height: "100%", minHeight: "28rem" }}>
      <div
        className="flex items-center gap-2"
        style={{ padding: "1rem 1.25rem", borderBottom: "1px solid var(--border-subtle)" }}
      >
        <MessageSquare className="w-4 h-4" style={{ color: "var(--accent-primary)" }} />
        <h3 style={{ fontSize: "0.9rem", fontWeight: 700, color: "var(--text-primary)" }}>Ask for edits</h3>
      </div>

      <div className="flex-1 space-y-3" style={{ padding: "1rem 1.25rem", overflowY: "auto" }}>
        {messages.length === 0 && (
          <p style={{ fontSize: "0.8125rem", color: "var(--text-muted)" }}>
            Ask for changes in plain language, e.g. "shorten the intro" or "add a paragraph about pricing."
          </p>
        )}
        {messages.map((m, i) => (
          <div
            key={i}
            style={{
              maxWidth: "90%",
              marginLeft: m.role === "user" ? "auto" : 0,
              padding: "0.6rem 0.85rem",
              borderRadius: "0.875rem",
              fontSize: "0.8125rem",
              lineHeight: 1.5,
              background: m.role === "user" ? "var(--accent-primary)" : "var(--surface-hover)",
              color: m.role === "user" ? "#fff" : "var(--text-secondary)",
            }}
          >
            {m.content}
          </div>
        ))}
        {busy && (
          <div
            style={{
              maxWidth: "90%",
              padding: "0.6rem 0.85rem",
              borderRadius: "0.875rem",
              fontSize: "0.8125rem",
              background: "var(--surface-hover)",
              color: "var(--text-muted)",
            }}
            className="flex items-center gap-2"
          >
            <span className="spinner spinner-dark" style={{ width: "0.85rem", height: "0.85rem" }} />
            Applying edit...
          </div>
        )}
      </div>

      <div className="flex gap-2" style={{ padding: "1rem 1.25rem", borderTop: "1px solid var(--border-subtle)" }}>
        <input
          type="text"
          className="glass-input"
          placeholder="Describe the edit you want..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          disabled={busy}
        />
        <button onClick={() => send()} disabled={busy || !input.trim()} className="btn btn-primary" style={{ padding: "0.6rem 0.85rem" }}>
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
