// Realistic stubbed responses for VITE_MOCK_API=true -- shapes match the
// FastAPI backend's Outline / GenerateBlogResponse models exactly (see
// backend/features/agents/seo/blog_generator_models.py) so switching
// mock mode off requires no component changes.

export function mockGenerateOutline({ brief }) {
  const topic = brief?.topic || "Your Blog Topic";
  return {
    title: topic,
    sections: [
      {
        id: "sec-1",
        heading: `What Makes ${topic.split(" ").slice(0, 4).join(" ")} Worth It?`,
        checked: true,
        subheadings: [
          { id: "sub-1-1", text: "Key benefits at a glance", checked: true },
          { id: "sub-1-2", text: "Who this is actually for", checked: true },
        ],
      },
      {
        id: "sec-2",
        heading: "How Do You Choose the Right Option?",
        checked: true,
        subheadings: [
          { id: "sub-2-1", text: "Criteria that matter most", checked: true },
          { id: "sub-2-2", text: "Common mistakes to avoid", checked: true },
        ],
      },
      {
        id: "sec-3",
        heading: "What Are the Top Picks to Consider?",
        checked: true,
        subheadings: [
          { id: "sub-3-1", text: "Best overall", checked: true },
          { id: "sub-3-2", text: "Best budget option", checked: true },
        ],
      },
      {
        id: "sec-4",
        heading: "Frequently Asked Questions",
        checked: true,
        subheadings: [
          { id: "sub-4-1", text: "How much should you expect to spend?", checked: true },
          { id: "sub-4-2", text: "Is it worth upgrading from a basic option?", checked: true },
          { id: "sub-4-3", text: "What should you check before buying?", checked: true },
        ],
      },
    ],
  };
}

export function mockExpandOutlineItem() {
  return {
    newSubheadings: ["A new angle worth covering", "Another point readers ask about"],
  };
}

export function mockGenerateBlog({ brief, outline }) {
  const title = outline?.title || brief?.topic || "Untitled Article";
  const keyword = brief?.primaryKeyword || title;
  const location = brief?.targetCity ? `${brief.targetCity}, ${brief.targetCountry}` : brief?.targetCountry || "your area";

  const content = `# ${title}

This guide breaks down exactly what to look for, walks through the top options, and answers the questions readers ask most before making a decision on ${keyword}.

## What Makes This Worth It?

Understanding the core value proposition is the first step. Readers care about reliability, price, and fit for their specific situation.

1. Check reliability track record first.
2. Compare pricing across at least three options.
3. Confirm the fit for your specific use case.

| Option | Price | Best For |
|---|---|---|
| Option A | $$ | Most buyers |
| Option B | $ | Budget-conscious |
| Option C | $$$ | Power users |

## How Do You Choose the Right Option?

Start with your budget and non-negotiable requirements, then narrow down from there.

- Set a firm budget range before comparing.
- List your top three must-have features.
- Read verified reviews, not just star ratings.

## Frequently Asked Questions

### How much should you expect to spend?

Prices vary widely depending on features and brand, but most buyers in ${location} land in the mid-range tier for a solid balance of quality and cost. Entry-level options exist for tighter budgets, while premium tiers add extras that casual users may not need. Set your budget first, then compare within that range rather than starting from the most expensive option.

### Is it worth upgrading from a basic option?

It depends on how often you'll use it and what matters most to you. Frequent users typically notice the difference in build quality and features fast enough to justify the extra cost. Occasional users are often better served by a mid-range option, saving the upgrade budget for when their needs actually change. Consider your usage pattern honestly before deciding.

### What should you check before buying?

Always verify the return policy, warranty coverage, and whether the specific model has known reliability issues. Reading recent reviews (not just top-rated ones) helps surface real-world problems. Checking availability of support and replacement parts also matters if you plan to keep it for several years.
`;

  return {
    content,
    metaTitle: `${keyword} | ${location} | ${brief?.brandName || "Brand"}`.slice(0, 65),
    metaDescription: `Discover everything you need to know about ${keyword}. Compare top options, pricing, and expert tips for ${location}.`.slice(0, 160),
    slug: title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, ""),
    h1: title,
    canonicalUrl: `https://example.com/blog/${title.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`,
    openGraphTitle: title,
    openGraphDescription: `Everything you need to know about ${keyword}.`,
    socialImagePrompt: `A clean editorial banner image representing ${keyword}.`,
    faqSchema: "{}",
    articleSchema: "{}",
    keywordChecklist: [
      { keyword, targetCount: 4, type: "primary" },
    ],
    seoScore: 88,
    seoCritique: ["Mock response -- not scored by Gemini.", "Enable real API calls to see actual SEO critique."],
  };
}

// Deliberately a mix of pass/flag scores (not all green) so Stage 4's
// badge colors can actually be exercised in mock mode.
export function mockQualityReport({ content }) {
  const wordCount = (content || "").split(/\s+/).filter(Boolean).length;
  return {
    overallScore: 78,
    readinessStatus: "Needs Minor Review",
    categories: {
      languageQuality: 92,
      clarity: 74,
      repetition: 55,
      searchIntent: 100,
      seoMetadata: 81,
      factualSupport: 100,
      headingStructure: 88,
      accessibility: 100,
      formatting: 96,
      aeoCompliance: 62,
    },
    issues: [
      {
        id: "mock-issue-1",
        category: "Repetition",
        severity: "warning",
        affectedText: "packers and movers",
        reason: "Appears 9 times (mock data).",
        suggestedFix: "Vary the phrasing with synonyms.",
        canAutoFix: true,
      },
    ],
    claims: [],
    repetitionIssues: [
      {
        phrase: "packers and movers",
        count: 9,
        densityPercent: 1.4,
        locations: ["Repeated 9 times in the body text"],
        type: "duplicate_idea",
        suggestedAlternatives: ["Replace with concise synonyms."],
      },
    ],
    spellingIssues: [],
    aeoDetails: {
      fleschReadingEase: 58.2,
      fleschKincaidGrade: 8.4,
      avgSentenceLength: 14.2,
      readabilityCompliant: false,
      openingParagraphWordCount: 47,
      openingParagraphCompliant: true,
      h2Total: 3,
      h2QuestionCount: 3,
      h2QuestionPercent: 100,
      faqCount: 3,
      faqMinimumCompliant: false,
      faqPairs: [
        { question: "How much should you expect to spend?", wordCount: 78, compliant: true },
        { question: "Is it worth upgrading from a basic option?", wordCount: 82, compliant: true },
        { question: "What should you check before buying?", wordCount: 71, compliant: true },
      ],
      faqAnswerLengthCompliant: true,
    },
    wordCount,
  };
}

export function mockChat({ message, current_draft }) {
  const note = `\n\n**[Mock edit]** Requested: "${message}" -- enable real API calls to see an actual Gemini-applied edit.`;
  return {
    session_id: "mock-session-1",
    reply: `(Mock mode) I'd apply: "${message}". This is a stubbed response -- enable real API calls to see it actually edited.`,
    updated_draft: (current_draft || "") + note,
  };
}
