"""
Prompt builders for the Blog Generator's Gemini-backed endpoints.

Ported from reference-blog-factory/server.ts's inline prompt strings, with
the "Return JSON: {...}" blocks dropped -- google-genai's responseSchema
(see gemini_client.generate_json) enforces the output shape directly, so
server.ts's manual schema description in the prompt text is redundant here.
"""

from .blog_generator_models import BrandFacts, ContentBrief, Outline

# Rules 1-7 minus 5: qualitative/structural (AEO) rules. Kept as literal
# numbered rules per instruction -- not paraphrased into vaguer style
# guidance. Rule 5 (numbered steps) lives in NUMBERED_STEPS_RULE below,
# folded into build_blog_prompt's STRICT REQUIREMENTS block instead of
# here -- it was getting skipped consistently when listed alongside these
# softer structural rules. Numbering kept stable (skips straight from 4 to
# 6) so rule numbers referenced elsewhere don't need to shift.
AEO_STRUCTURAL_RULES = """--- AEO STRUCTURAL RULES (numeric limits are strict, not stylistic suggestions) ---
1. Immediately under the H1, write a 40-60 word paragraph that directly and completely answers the primary query. It must work as a standalone answer even if nothing else on the page is read.
2. Every H2 must be phrased as a natural question (How, What, Why, Best way, etc.).
3. The first sentence under every H2/H3 must directly answer that heading's question. Answer first, elaborate after.
4. Keep sentences under 20 words wherever possible.
6. FAQ section: minimum 5 Q&A pairs, each answer 50-150 words.
7. Target Grade 6-8 readability (Flesch Reading Ease above 60)."""

# Rule 5, isolated so build_blog_prompt can place it in the STRICT
# REQUIREMENTS block (near the end, alongside 8-9) instead of buried
# mid-prompt with the softer AEO rules above.
NUMBERED_STEPS_RULE = "5. Include numbered steps (a Markdown numbered list, e.g. \"1. 2. 3.\") for any process, comparison, or how-to content. This is required, not optional, whenever the article describes a sequence of steps -- do not describe steps only in prose."


def location_str(brief: ContentBrief | None) -> str:
    """'{targetCity}, {targetCountry}' when a city is given, else just the
    country -- avoids leaving a literal 'City' placeholder in title tags."""
    if brief is None:
        return "the target region"
    if brief.targetCity:
        return f"{brief.targetCity}, {brief.targetCountry}"
    return brief.targetCountry


def strict_length_requirements(location: str) -> str:
    """Rules 8-9: hard numeric length/count limits. Kept as a separate block
    (rather than folded into AEO_STRUCTURAL_RULES) so callers can place it
    wherever in the prompt gives it the most weight -- see build_blog_prompt,
    which puts it last since models tend to weight recency."""
    return f"""8. H1 max 60 characters. Title tag max 65 characters, format "Keyword | {location} | Brand". Meta description 150-160 characters. H2: 30-70 characters. H3: 25-60 characters.
9. Minimum word count: 1,200 words for the full article. This is a hard floor -- even if the desired word count above implies fewer words, never produce fewer than 1,200 words."""


def build_keywords_prompt(
    topic: str,
    primary_keyword: str | None,
    secondary_keywords: str | None,
    target_audience: str | None,
    article_type: str | None,
    search_intent: str | None,
) -> str:
    return f"""Analyze the blog topic: "{topic}"
Primary Keyword: "{primary_keyword or 'None'}"
Secondary Keywords: "{secondary_keywords or 'None'}"
Target Audience: "{target_audience or 'General Reader'}"
Article Type: "{article_type or 'Informative'}"
Search Intent: "{search_intent or 'Informational'}"

Suggest an optimized set of SEO keywords and search intents for human searchers: a primary keyword
with volume/difficulty/justification, secondary keywords with volume/difficulty/reason, LSI keywords
with relevance, likely searcher questions, and one concise SEO strategy tip."""


def build_outline_prompt(topic: str, brief: ContentBrief | None, brand_facts: BrandFacts | None) -> str:
    brand_name = (brand_facts.companyName if brand_facts else "") or (brief.brandName if brief else "")
    location = location_str(brief)
    return f"""You are a senior SEO editor. Generate a logical, highly structured article outline for:
Topic: "{topic}"
Primary Keyword: "{brief.primaryKeyword if brief else ''}"
Secondary Keywords: "{brief.secondaryKeywords if brief else ''}"
Target Audience: "{brief.targetAudience if brief else 'General Reader'}"
Article Type: "{brief.articleType if brief else "Buyer's Guide"}"
Desired Word Count: "{brief.desiredWordCount if brief else 'Medium (~1500 words)'}"
Point of View: "{brief.pointOfView if brief else 'neutral-editorial'}"
Brand Name: "{brand_name}"

STRUCTURAL MANDATES:
- Each section MUST answer a distinct reader question. Do not repeat the same point across headings.
- H1: title must be clickable, natural, and include the primary keyword naturally.
- H2 sections: logical progression (e.g. Overview, Key Selection Criteria, Comparison/Steps, FAQs).
- Conclude with a dedicated "Frequently Asked Questions" (H2) section.

{AEO_STRUCTURAL_RULES}
{strict_length_requirements(location)}

At the OUTLINE stage, only rules 2, 6, and 8 are checkable and must be applied now:
- Rule 2: every H2 heading's "heading" text must be phrased as a natural question.
- Rule 6: the FAQ section must have a minimum of 5 subheadings (the Q&A answers themselves are written later; for now, generate at least 5 distinct FAQ subheading questions).
- Rule 8: the title (H1) must be at most 60 characters; H2 headings 30-70 characters; H3 subheadings 25-60 characters. (The title-tag/meta-description part of rule 8 applies later, at the full-draft stage.)
Rules 1, 3, 4, 7, 9 govern the full article draft and do not apply at the outline stage."""


def build_blog_prompt(brief: ContentBrief, brand_facts: BrandFacts | None, outline: Outline) -> str:
    active_sections = "\n\n".join(
        f"## {section.heading}\n"
        + "\n".join(f"  - {sub.text}" for sub in section.subheadings if sub.checked)
        for section in outline.sections
        if section.checked
    )

    approved_claims = "; ".join((brand_facts.approvedClaims or [])) if brand_facts else ""
    prohibited_claims = brief.wordsToAvoid or (
        "; ".join((brand_facts.prohibitedClaims or [])) if brand_facts else ""
    )
    location = location_str(brief)

    return f"""You are an expert publication copywriter and SEO content engineer.
Write a publication-ready blog post for:

--- CONTENT BRIEF ---
Title: "{outline.title}"
Topic: "{brief.topic}"
Primary Keyword: "{brief.primaryKeyword}"
Secondary Keywords: "{brief.secondaryKeywords}"
Search Intent: "{brief.searchIntent}"
Target Audience: "{brief.targetAudience}"
Target Location: "{location}"
Language & Variant: "{brief.language} ({brief.englishVariant})"
Tone of Voice: "{brief.toneOfVoice}"
Point of View: "{brief.pointOfView}"
Desired Word Count: "{brief.desiredWordCount}"
CTA: "{brief.callToAction}"
Custom Instructions: "{brief.customInstructions or ''}"

--- STRICT ZERO-FABRICATION & BRAND FACT MANDATES ---
Company/Brand Name: "{(brand_facts.companyName if brand_facts else '') or brief.brandName}"
Company Description: "{brand_facts.companyDescription if brand_facts else ''}"
Products & Services: "{brand_facts.productsAndServices if brand_facts else ''}"
Shipping Policy: "{brand_facts.shippingPolicy if brand_facts else ''}"
Return Policy: "{brand_facts.returnPolicy if brand_facts else ''}"
Discounts/Offers: "{brand_facts.discountsAndOffers if brand_facts else ''}"
Approved Claims: "{approved_claims}"
Prohibited Claims / Words to Avoid: "{prohibited_claims}"

RULES:
1. NEVER invent company facts, product details, prices, discounts, statistics, partnerships, certifications, policies, customer reviews, app features, or business capabilities. When info is unavailable, write neutrally or mark details like "[Verify price]".
2. Do NOT use "we", "our", or "us" unless Point of View is explicitly "first-person" AND sufficient brand facts are supplied above.
3. Write for human readers. Avoid exact keyword forcing / keyword stuffing. Use natural synonyms.
4. Do NOT use exaggerated unverified claims ("best in the world", "guaranteed", "number one").
5. Include at least ONE rich Markdown comparison table (| Header | Header |) when comparing options, specs, or steps.
6. Conclude with a dedicated "## Frequently Asked Questions" section.

{AEO_STRUCTURAL_RULES}

--- APPROVED OUTLINE STRUCTURE ---
{active_sections}

Populate: content (the full Markdown article), metaTitle, metaDescription, slug, h1, canonicalUrl,
openGraphTitle, openGraphDescription, socialImagePrompt, faqSchema (a valid JSON-LD string),
articleSchema (a valid JSON-LD string), keywordChecklist (keyword/targetCount/type), seoScore (0-100),
and seoCritique (a list of critique points).

--- STRICT REQUIREMENTS - DO NOT SKIP ---
Everything above matters, but these are the most commonly violated. Check the article against
them before finalizing your answer:
{NUMBERED_STEPS_RULE}
{strict_length_requirements(location)}"""


def build_chat_edit_prompt(message: str, current_draft: str) -> str:
    """Single-turn edit request -- no tool-calling loop, no chat history
    threading (the frontend resends current_draft fresh each turn, per
    the ephemeral-session scope for this step)."""
    return f"""You are a helpful blog editor assistant collaborating with a human editor on a blog article draft.

--- CURRENT DRAFT (Markdown) ---
{current_draft}

--- EDITOR'S REQUEST ---
{message}

Apply the requested edit to the draft above. Preserve everything not related to the request -- do
not rewrite sections, tone, or formatting that weren't asked about. Keep the same Markdown
structure (headings, tables, lists) unless the request specifically asks to change structure.

Populate: reply (a one-sentence summary of what you changed, addressed to the editor) and
updated_draft (the complete revised article in Markdown, not just the changed portion)."""
