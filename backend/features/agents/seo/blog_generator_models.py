"""
Pydantic models ported from reference-blog-factory/src/types.ts.

Field names are kept in camelCase (matching the TS source and the JSON the
frontend already speaks) rather than converted to snake_case, so payloads
round-trip without an alias layer.
"""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Outline
# ---------------------------------------------------------------------------


class Subheading(BaseModel):
    id: str
    text: str
    checked: bool
    notes: Optional[str] = None


class Section(BaseModel):
    id: str
    heading: str
    checked: bool
    subheadings: List[Subheading] = Field(default_factory=list)
    content: Optional[str] = None  # optional generated markdown for section-level regen


class Outline(BaseModel):
    title: str
    sections: List[Section] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Brand facts & content brief
# ---------------------------------------------------------------------------

EnglishVariant = Literal["American", "British", "Indian"]


class BrandFacts(BaseModel):
    companyName: str
    companyDescription: Optional[str] = None
    productsAndServices: Optional[str] = None
    location: Optional[str] = None
    shippingPolicy: Optional[str] = None
    returnPolicy: Optional[str] = None
    discountsAndOffers: Optional[str] = None
    websiteFeatures: Optional[str] = None
    appAvailability: Optional[str] = None
    verificationProcess: Optional[str] = None
    partnerBrands: Optional[str] = None
    awardsAndCertifications: Optional[str] = None
    customerSupportInfo: Optional[str] = None
    approvedClaims: Optional[List[str]] = None
    prohibitedClaims: Optional[List[str]] = None


SearchIntent = Literal["Informational", "Commercial", "Transactional", "Navigational"]
ArticleType = Literal[
    "How-To Guide",
    "Buyer's Guide",
    "Listicle",
    "Thought Leadership",
    "Educational / Definition",
    "Case Study",
]
DesiredWordCount = Literal["Short (~800 words)", "Medium (~1500 words)", "Deep (~2300 words)"]
PointOfView = Literal["first-person", "neutral-editorial"]


class ContentBrief(BaseModel):
    topic: str
    primaryKeyword: str
    secondaryKeywords: str
    targetAudience: str
    searchIntent: SearchIntent
    targetCountry: str
    targetCity: Optional[str] = None  # not in reference types.ts; added so title-tag "City, Country" isn't a literal placeholder
    language: str
    englishVariant: EnglishVariant
    toneOfVoice: str
    articleType: ArticleType
    desiredWordCount: DesiredWordCount
    brandName: str
    pointOfView: PointOfView
    callToAction: str
    productInfo: Optional[str] = None
    importantFacts: Optional[str] = None
    wordsToAvoid: Optional[str] = None
    competitorUrls: Optional[str] = None
    internalUrls: Optional[str] = None
    sourceUrls: Optional[str] = None
    customInstructions: Optional[str] = None


# ---------------------------------------------------------------------------
# Quality report shapes
# Ported now for shape parity; claimChecker/spellingChecker/repetitionChecker/
# readability logic that PRODUCES these is not implemented yet.
# ---------------------------------------------------------------------------

ClaimStatus = Literal["verified", "supported", "needs_review", "opinion"]


class ClaimItem(BaseModel):
    id: str
    text: str
    status: ClaimStatus
    sourceUrl: Optional[str] = None
    explanation: Optional[str] = None


RepetitionType = Literal["keyword_stuffing", "sentence_starter", "duplicate_idea"]


class RepetitionIssue(BaseModel):
    phrase: str
    count: int
    densityPercent: float
    locations: List[str]
    type: RepetitionType
    suggestedAlternatives: List[str]


SpellingIssueType = Literal["homophone", "spelling", "brand_lock", "variant_mismatch"]


class SpellingIssue(BaseModel):
    id: str
    originalWord: str
    suggestedWord: str
    context: str
    type: SpellingIssueType
    explanation: str


QualityCategory = Literal[
    "Language Quality",
    "Clarity",
    "Repetition",
    "Search Intent",
    "SEO Metadata",
    "Factual Support",
    "Heading Structure",
    "Accessibility",
    "Formatting",
    "spelling",
    "unsupportedClaim",
]
QualitySeverity = Literal["critical", "warning", "info"]


class QualityIssue(BaseModel):
    id: str
    category: QualityCategory
    severity: QualitySeverity
    affectedText: str
    reason: str
    suggestedFix: str
    canAutoFix: Optional[bool] = None


class QualityCategoryScores(BaseModel):
    languageQuality: int
    clarity: int
    repetition: int
    searchIntent: int
    seoMetadata: int
    factualSupport: int
    headingStructure: int
    accessibility: int
    formatting: int
    aeoCompliance: int  # not in reference types.ts -- new category for readability_checker's AEO checks


ReadinessStatus = Literal["Ready to Publish", "Needs Minor Review", "Critical Issues Remaining"]


class FaqPairCheck(BaseModel):
    """Not in reference types.ts -- per-FAQ-answer detail for readability_checker."""

    question: str
    wordCount: int
    compliant: bool  # 50-150 words


class AEOComplianceDetails(BaseModel):
    """Not in reference types.ts -- readability_checker's raw findings,
    surfaced alongside the rolled-up aeoCompliance category score so the
    underlying numbers (not just one score) are visible in the report."""

    fleschReadingEase: float
    fleschKincaidGrade: float
    avgSentenceLength: float
    readabilityCompliant: bool  # Flesch Reading Ease > 60 (~Grade 6-8)
    openingParagraphWordCount: int
    openingParagraphCompliant: bool  # 40-60 words
    h2Total: int
    h2QuestionCount: int
    h2QuestionPercent: float
    faqCount: int
    faqMinimumCompliant: bool  # >= 5 pairs
    faqPairs: List[FaqPairCheck]
    faqAnswerLengthCompliant: bool  # all answers 50-150 words


class QualityReport(BaseModel):
    overallScore: int
    readinessStatus: ReadinessStatus
    categories: QualityCategoryScores
    issues: List[QualityIssue]
    claims: List[ClaimItem]
    repetitionIssues: List[RepetitionIssue]
    spellingIssues: List[SpellingIssue]
    aeoDetails: Optional[AEOComplianceDetails] = None  # not in reference types.ts


# ---------------------------------------------------------------------------
# SEO
# ---------------------------------------------------------------------------


class SEOPrimaryKeyword(BaseModel):
    keyword: str
    volume: str
    difficulty: int
    justification: str


class SEOSecondaryKeyword(BaseModel):
    keyword: str
    volume: str
    difficulty: int
    reason: Optional[str] = None
    justification: Optional[str] = None


class SEOLsiKeyword(BaseModel):
    keyword: str
    relevance: str


class SEOInsights(BaseModel):
    primary: SEOPrimaryKeyword
    secondary: List[SEOSecondaryKeyword]
    lsi: List[SEOLsiKeyword]
    searchIntents: List[str]
    seoStrategyTip: str


class ImageAltText(BaseModel):
    placeholder: str
    altText: str


class SEOOutput(BaseModel):
    metaTitle: str
    metaDescription: str
    slug: str
    h1: str
    canonicalUrl: str
    openGraphTitle: str
    openGraphDescription: str
    socialImagePrompt: str
    suggestedInternalLinks: List[str]
    suggestedExternalRefs: List[str]
    imageAltTexts: List[ImageAltText]
    articleSchema: str
    faqSchema: str
    breadcrumbSchema: str


class KeywordChecklistItem(BaseModel):
    keyword: str
    targetCount: int
    type: str
    count: Optional[int] = None  # not in GeneratedBlog.keywordChecklist's TS shape, but
    # repetitionChecker.ts's own return type DOES include count -- added here (optional,
    # so GenerateBlogResponse's usage is unaffected) rather than a second near-duplicate model


class GeneratedBlog(BaseModel):
    content: str
    metaTitle: str
    metaDescription: str
    slug: Optional[str] = None
    h1: Optional[str] = None
    canonicalUrl: Optional[str] = None
    openGraphTitle: Optional[str] = None
    openGraphDescription: Optional[str] = None
    socialImagePrompt: Optional[str] = None
    faqSchema: Optional[str] = None
    articleSchema: Optional[str] = None
    breadcrumbSchema: Optional[str] = None
    keywordChecklist: List[KeywordChecklistItem]
    seoScore: int
    seoCritique: List[str]
    seoOutput: Optional[SEOOutput] = None
    qualityReport: Optional[QualityReport] = None


class VersionItem(BaseModel):
    id: str
    timestamp: str
    label: str
    content: str
    wordCount: int


class SavedBlogItem(BaseModel):
    id: str
    topic: str
    brief: Optional[ContentBrief] = None
    brandFacts: Optional[BrandFacts] = None
    outline: Outline
    blog: GeneratedBlog
    createdAt: str
    updatedAt: Optional[str] = None


# ---------------------------------------------------------------------------
# Endpoint request/response models
# (server.ts destructures these ad hoc from req.body; there is no matching
# named type in types.ts, so these are defined fresh from the route bodies.)
# ---------------------------------------------------------------------------


class GenerateKeywordsRequest(BaseModel):
    topic: str
    primaryKeyword: Optional[str] = None
    secondaryKeywords: Optional[str] = None
    targetAudience: Optional[str] = None
    articleType: Optional[str] = None
    searchIntent: Optional[str] = None


class GenerateOutlineRequest(BaseModel):
    brief: Optional[ContentBrief] = None
    brandFacts: Optional[BrandFacts] = None
    topic: Optional[str] = None  # fallback used when brief.topic is absent


class ExpandOutlineItemRequest(BaseModel):
    topic: str
    headingText: str
    currentSubheadings: Optional[List[str]] = None


class ExpandOutlineItemResponse(BaseModel):
    newSubheadings: List[str]


class RegenerateSectionRequest(BaseModel):
    topic: str
    headingText: str
    customFeedback: Optional[str] = None
    surroundingContext: Optional[str] = None


class RegenerateSectionResponse(BaseModel):
    sectionContent: str


class GenerateBlogRequest(BaseModel):
    brief: ContentBrief
    brandFacts: Optional[BrandFacts] = None
    outline: Outline


class GenerateBlogResponse(BaseModel):
    content: str
    metaTitle: str
    metaDescription: str
    slug: str
    h1: str
    canonicalUrl: str
    openGraphTitle: str
    openGraphDescription: str
    socialImagePrompt: str
    faqSchema: str
    articleSchema: str
    keywordChecklist: List[KeywordChecklistItem]
    seoScore: int
    seoCritique: List[str]


class EditorActionRequest(BaseModel):
    actionType: str
    selectedText: str
    fullContext: Optional[str] = None


class EditorActionResponse(BaseModel):
    replacementText: str


class NaturalizeKeywordsRequest(BaseModel):
    content: str
    primaryKeyword: Optional[str] = None
    secondaryKeywords: Optional[str] = None


class NaturalizeKeywordsResponse(BaseModel):
    naturalizedContent: str


class AutoFixIssueRequest(BaseModel):
    content: str
    issue: Optional[QualityIssue] = None
    issues: Optional[List[QualityIssue]] = None


class AutoFixIssueResponse(BaseModel):
    fixedContent: str


class QualityReportRequest(BaseModel):
    """Not in reference server.ts (no /quality-report route exists there).
    Takes the generated blog's content plus enough of its surrounding
    context (brief/brandFacts) for the rule-based checkers to work against
    -- claim_checker needs brand facts to judge claims, repetition_checker
    needs the primary/secondary keywords, spelling_checker needs the topic
    and English variant."""

    content: str
    metaTitle: Optional[str] = None
    metaDescription: Optional[str] = None
    brief: Optional[ContentBrief] = None
    brandFacts: Optional[BrandFacts] = None
    lockedTerms: Optional[List[str]] = None


class ChatRequest(BaseModel):
    """Not in reference server.ts. Field names are snake_case (not this
    file's usual camelCase) deliberately -- matching both the explicit
    instruction for this endpoint's shape and Blog Optimizer's own actual
    chat request ({ message, session_id }, per CONTEXT.md)."""

    message: str
    session_id: Optional[str] = None
    current_draft: str


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    updated_draft: str


class ChatEditResult(BaseModel):
    """Gemini's structured output shape for the chat endpoint -- session_id
    is resolved server-side, not something the model should generate, so
    this is deliberately narrower than ChatResponse."""

    reply: str
    updated_draft: str
