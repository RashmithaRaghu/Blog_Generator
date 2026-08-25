// Hand-rolled fetch wrapper, matching the Blog Optimizer pattern documented
// in CONTEXT.md (frontend/src/api/client.js there) -- no axios.

import { mockGenerateOutline, mockGenerateBlog, mockExpandOutlineItem, mockQualityReport, mockChat } from "./mockData.js";

const API_BASE = import.meta.env.VITE_API_URL ?? "";
const AGENT_PATH = "/api/agents/seo/blog-generator";
export const MOCK_MODE = import.meta.env.VITE_MOCK_API === "true";

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function realRequest(path, body) {
  const response = await fetch(`${API_BASE}${AGENT_PATH}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const contentType = response.headers.get("content-type") || "";

  if (!response.ok) {
    let message = `Server error (status ${response.status})`;
    if (contentType.includes("application/json")) {
      try {
        const data = await response.json();
        message = data.detail || data.error || message;
      } catch {
        // ignore parse failure, keep default message
      }
    }
    throw new Error(message);
  }

  if (contentType.includes("application/json")) {
    return response.json();
  }
  throw new Error("Expected a JSON response from the server.");
}

// Mock latency approximates the real endpoints so loading states can
// actually be seen/tested: generate-blog is the slow one.
function mockRequest(path, body) {
  switch (path) {
    case "/generate-outline":
      return delay(700).then(() => mockGenerateOutline(body));
    case "/generate-blog":
      return delay(1800).then(() => mockGenerateBlog(body));
    case "/expand-outline-item":
      return delay(500).then(() => mockExpandOutlineItem(body));
    case "/quality-report":
      return delay(400).then(() => mockQualityReport(body));
    case "/chat":
      return delay(900).then(() => mockChat(body));
    default:
      return Promise.reject(new Error(`No mock handler registered for ${path}`));
  }
}

function request(path, body) {
  return MOCK_MODE ? mockRequest(path, body) : realRequest(path, body);
}

export const api = {
  generateOutline: (brief, brandFacts) => request("/generate-outline", { brief, brandFacts }),
  generateBlog: (brief, brandFacts, outline) => request("/generate-blog", { brief, brandFacts, outline }),
  expandOutlineItem: (topic, headingText, currentSubheadings) =>
    request("/expand-outline-item", { topic, headingText, currentSubheadings }),
  qualityReport: (content, metaTitle, metaDescription, brief, brandFacts) =>
    request("/quality-report", { content, metaTitle, metaDescription, brief, brandFacts }),
  // Field names match the backend's ChatRequest exactly (snake_case,
  // mirroring Blog Optimizer's own chat request shape per CONTEXT.md).
  chat: (message, sessionId, currentDraft) =>
    request("/chat", { message, session_id: sessionId, current_draft: currentDraft }),
};
