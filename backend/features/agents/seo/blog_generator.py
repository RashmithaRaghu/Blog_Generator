"""
FastAPI router porting reference-blog-factory/server.ts's 8 Express routes,
plus two new endpoints (quality-report, chat) with no server.ts equivalent.

generate-keywords, generate-outline, generate-blog, and chat call Gemini
for real (via gemini_client.generate_json). generate-keywords/
generate-outline use the default model (gemini-3.5-flash-lite);
generate-blog and chat use the stronger gemini-2.5-flash (chat edits
operate on full-article-scale content, same reasoning as generate-blog).
quality-report is rule-based only, no LLM calls (see
blog_generator_quality.py). expand-outline-item, regenerate-section,
editor-action, naturalize-keywords, and auto-fix-issue still return
placeholder/mock data -- out of scope for this step.

Route prefix follows the Blog Optimizer namespacing pattern documented in
CONTEXT.md: /api/agents/seo/<agent-slug>/<action>.
"""

import uuid

from fastapi import APIRouter, HTTPException

from .blog_generator_models import (
    AutoFixIssueRequest,
    AutoFixIssueResponse,
    ChatEditResult,
    ChatRequest,
    ChatResponse,
    EditorActionRequest,
    EditorActionResponse,
    ExpandOutlineItemRequest,
    ExpandOutlineItemResponse,
    GenerateBlogRequest,
    GenerateBlogResponse,
    GenerateKeywordsRequest,
    GenerateOutlineRequest,
    NaturalizeKeywordsRequest,
    NaturalizeKeywordsResponse,
    Outline,
    QualityReport,
    QualityReportRequest,
    RegenerateSectionRequest,
    RegenerateSectionResponse,
    SEOInsights,
)
from .blog_generator_prompts import (
    build_blog_prompt,
    build_chat_edit_prompt,
    build_keywords_prompt,
    build_outline_prompt,
)
from .blog_generator_quality import build_quality_report
from .gemini_client import GEMINI_MODEL_BLOG, generate_json

router = APIRouter(prefix="/api/agents/seo/blog-generator", tags=["seo-agents"])


# 1. Generate SEO Keywords & Insights  (server.ts: POST /api/generate-keywords)
@router.post("/generate-keywords", response_model=SEOInsights)
async def generate_keywords(payload: GenerateKeywordsRequest) -> SEOInsights:
    prompt = build_keywords_prompt(
        topic=payload.topic,
        primary_keyword=payload.primaryKeyword,
        secondary_keywords=payload.secondaryKeywords,
        target_audience=payload.targetAudience,
        article_type=payload.articleType,
        search_intent=payload.searchIntent,
    )
    try:
        return generate_json(prompt, SEOInsights)
    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


# 2. Generate Article Outline  (server.ts: POST /api/generate-outline)
@router.post("/generate-outline", response_model=Outline)
async def generate_outline(payload: GenerateOutlineRequest) -> Outline:
    topic = (payload.brief.topic if payload.brief else None) or payload.topic
    if not topic:
        raise HTTPException(status_code=400, detail="Topic is required")

    prompt = build_outline_prompt(topic=topic, brief=payload.brief, brand_facts=payload.brandFacts)
    try:
        return generate_json(prompt, Outline)
    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


# 3. Expand Outline Item  (server.ts: POST /api/expand-outline-item)
@router.post("/expand-outline-item", response_model=ExpandOutlineItemResponse)
async def expand_outline_item(payload: ExpandOutlineItemRequest) -> ExpandOutlineItemResponse:
    return ExpandOutlineItemResponse(
        newSubheadings=["Placeholder new subheading 1", "Placeholder new subheading 2"]
    )


# 4. Regenerate Single Section  (server.ts: POST /api/regenerate-section)
@router.post("/regenerate-section", response_model=RegenerateSectionResponse)
async def regenerate_section(payload: RegenerateSectionRequest) -> RegenerateSectionResponse:
    return RegenerateSectionResponse(
        sectionContent=f"Placeholder regenerated content for '{payload.headingText}'."
    )


# 5. Generate Full Article  (server.ts: POST /api/generate-blog) -- the slow one.
# See blog_generator_tasks.py for the (unwired) Celery task skeleton.
@router.post("/generate-blog", response_model=GenerateBlogResponse)
async def generate_blog(payload: GenerateBlogRequest) -> GenerateBlogResponse:
    prompt = build_blog_prompt(brief=payload.brief, brand_facts=payload.brandFacts, outline=payload.outline)
    try:
        return generate_json(prompt, GenerateBlogResponse, model=GEMINI_MODEL_BLOG)
    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


# 6. Selection-based Editor Action  (server.ts: POST /api/editor-action)
@router.post("/editor-action", response_model=EditorActionResponse)
async def editor_action(payload: EditorActionRequest) -> EditorActionResponse:
    return EditorActionResponse(replacementText=payload.selectedText)


# 7. Naturalize Keywords  (server.ts: POST /api/naturalize-keywords)
@router.post("/naturalize-keywords", response_model=NaturalizeKeywordsResponse)
async def naturalize_keywords(payload: NaturalizeKeywordsRequest) -> NaturalizeKeywordsResponse:
    return NaturalizeKeywordsResponse(naturalizedContent=payload.content)


# 8. Auto-Fix Content Quality Issues  (server.ts: POST /api/auto-fix-issue)
@router.post("/auto-fix-issue", response_model=AutoFixIssueResponse)
async def auto_fix_issue(payload: AutoFixIssueRequest) -> AutoFixIssueResponse:
    if not payload.issue and not payload.issues:
        raise HTTPException(status_code=400, detail="No issue or issues provided")
    return AutoFixIssueResponse(fixedContent=payload.content)


# 9. Quality Report  -- NEW, no server.ts equivalent. Rule-based only (no
# LLM calls): wires claim_checker, repetition_checker, spelling_checker,
# and readability_checker together. See blog_generator_quality.py.
@router.post("/quality-report", response_model=QualityReport)
async def quality_report(payload: QualityReportRequest) -> QualityReport:
    if not payload.content:
        raise HTTPException(status_code=400, detail="Content is required")
    return build_quality_report(payload)


# 10. Chat  -- NEW, no server.ts equivalent. Single-turn edit request, same
# non-streaming request/response pattern as Blog Optimizer's /chat route
# (one JSON in, one JSON out -- see CONTEXT.md). Not a tool-calling loop
# like Blog Optimizer's own agent: just "here's the draft, here's the
# edit request, return the edited draft." No session persistence -- the
# frontend resends current_draft fresh every turn, so there's nothing to
# store server-side yet.
@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest) -> ChatResponse:
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message is required")
    if not payload.current_draft.strip():
        raise HTTPException(status_code=400, detail="current_draft is required")

    prompt = build_chat_edit_prompt(payload.message, payload.current_draft)
    try:
        result = generate_json(prompt, ChatEditResult, model=GEMINI_MODEL_BLOG)
    except RuntimeError as error:
        raise HTTPException(status_code=500, detail=str(error)) from error

    session_id = payload.session_id or str(uuid.uuid4())
    return ChatResponse(session_id=session_id, reply=result.reply, updated_draft=result.updated_draft)
