"""
Wires claim_checker, repetition_checker, spelling_checker, and
readability_checker into one QualityReport. No LLM calls -- everything
here is deterministic rule-based aggregation of the four checkers' output.

There is no reference implementation for this aggregation layer: the TS
app's QualityReport type exists in types.ts, but nothing in
reference-blog-factory actually builds one (its category scores/
overallScore/seoScore came from the LLM directly, inside generate-blog's
own prompt). The category-score formulas and severity assignments below
are therefore an original design, not a port -- reasonable starting
points, not tuned/validated thresholds. Expect to adjust weights once
there's more real report output to look at.
"""

import re

from .blog_generator_models import (
    BrandFacts,
    ContentBrief,
    QualityCategoryScores,
    QualityIssue,
    QualityReport,
    QualityReportRequest,
)
from .claim_checker import analyze_claims_and_facts
from .readability_checker import H2_PATTERN, H3_PATTERN, analyze_aeo_compliance
from .repetition_checker import analyze_repetition_and_keywords
from .spelling_checker import check_spelling_and_terminology

_TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$", re.MULTILINE)


def _clamp(value: float, low: float = 0, high: float = 100) -> int:
    return int(round(max(low, min(high, value))))


def _score_language_quality(spelling_issue_count: int) -> int:
    return _clamp(100 - spelling_issue_count * 10)


def _score_clarity(grade: float, avg_sentence_length: float) -> int:
    score = 100.0
    if grade > 8:
        score -= (grade - 8) * 8
    if avg_sentence_length > 20:
        score -= (avg_sentence_length - 20) * 3
    return _clamp(score)


def _score_repetition(repetition_issue_count: int) -> int:
    return _clamp(100 - repetition_issue_count * 15)


def _score_factual_support(needs_review_count: int, total_claims: int) -> int:
    if total_claims == 0:
        return 100
    return _clamp(100 * (total_claims - needs_review_count) / total_claims)


def _score_seo_metadata(
    meta_title: str | None, meta_description: str | None, primary_count: int, target_count: int
) -> int:
    """Averages whichever of the three checks have data to judge -- a
    field that wasn't supplied isn't penalized, just excluded."""
    scores: list[float] = []
    if meta_title is not None:
        scores.append(100.0 if len(meta_title) <= 65 else max(0, 100 - (len(meta_title) - 65) * 5))
    if meta_description is not None:
        in_range = 150 <= len(meta_description) <= 160
        scores.append(100.0 if in_range else max(0, 100 - abs(155 - len(meta_description)) * 3))
    if target_count > 0:
        scores.append(min(100.0, (primary_count / target_count) * 100))
    return _clamp(sum(scores) / len(scores)) if scores else 100


def _check_markdown_tables(content: str) -> list[str]:
    """Flags table rows whose pipe count doesn't match their table's header
    row -- e.g. the stray trailing '||' seen in a couple of live-test runs."""
    problems: list[str] = []
    lines = content.split("\n")
    i = 0
    while i < len(lines):
        if _TABLE_ROW_RE.match(lines[i]):
            header_pipes = lines[i].count("|")
            j = i + 1
            while j < len(lines) and _TABLE_ROW_RE.match(lines[j]):
                if lines[j].count("|") != header_pipes:
                    problems.append(f"Table row {j + 1} has {lines[j].count('|')} pipes, header has {header_pipes}.")
                j += 1
            i = j
        else:
            i += 1
    return problems


def _score_heading_structure(h2_q_percent: float, faq_min_ok: bool, h2_len_ok_pct: float, h3_len_ok_pct: float) -> int:
    parts = [h2_q_percent, 100.0 if faq_min_ok else 40.0, h2_len_ok_pct, h3_len_ok_pct]
    return _clamp(sum(parts) / len(parts))


def _score_aeo_compliance(
    readability_ok: bool, opening_ok: bool, h2_q_percent: float, faq_min_ok: bool, faq_len_ok: bool
) -> int:
    parts = [
        100.0 if readability_ok else 40.0,
        100.0 if opening_ok else 40.0,
        h2_q_percent,
        100.0 if faq_min_ok else 40.0,
        100.0 if faq_len_ok else 40.0,
    ]
    return _clamp(sum(parts) / len(parts))


def _heading_length_compliance(content: str) -> tuple[float, float]:
    h2s = H2_PATTERN.findall(content)
    h3s = H3_PATTERN.findall(content)
    h2_ok_pct = (sum(1 for h in h2s if 30 <= len(h) <= 70) / len(h2s) * 100) if h2s else 100.0
    h3_ok_pct = (sum(1 for h in h3s if 25 <= len(h) <= 60) / len(h3s) * 100) if h3s else 100.0
    return h2_ok_pct, h3_ok_pct


def build_quality_report(request: QualityReportRequest) -> QualityReport:
    content = request.content
    brief: ContentBrief | None = request.brief
    brand_facts: BrandFacts | None = request.brandFacts

    primary_keyword = brief.primaryKeyword if brief else ""
    secondary_keywords = brief.secondaryKeywords if brief else ""
    topic = brief.topic if brief else ""
    variant = brief.englishVariant if brief else "American"

    locked_terms = list(request.lockedTerms or [])
    if brand_facts and brand_facts.companyName and brand_facts.companyName not in locked_terms:
        locked_terms.append(brand_facts.companyName)

    claims = analyze_claims_and_facts(content, brand_facts, brief)
    repetition = analyze_repetition_and_keywords(content, primary_keyword, secondary_keywords)
    spelling_issues = check_spelling_and_terminology(content, topic, variant, locked_terms)
    aeo = analyze_aeo_compliance(content)
    table_problems = _check_markdown_tables(content)
    h2_len_ok_pct, h3_len_ok_pct = _heading_length_compliance(content)

    needs_review_claims = [c for c in claims if c.status == "needs_review"]
    primary_target = repetition.keyword_checklist[0].targetCount if repetition.keyword_checklist else 0

    categories = QualityCategoryScores(
        languageQuality=_score_language_quality(len(spelling_issues)),
        clarity=_score_clarity(aeo.fleschKincaidGrade, aeo.avgSentenceLength),
        repetition=_score_repetition(len(repetition.repetition_issues)),
        searchIntent=100,  # no rule-based signal available without semantic/LLM judgment
        seoMetadata=_score_seo_metadata(request.metaTitle, request.metaDescription, repetition.primary_count, primary_target),
        factualSupport=_score_factual_support(len(needs_review_claims), len(claims)),
        headingStructure=_score_heading_structure(aeo.h2QuestionPercent, aeo.faqMinimumCompliant, h2_len_ok_pct, h3_len_ok_pct),
        accessibility=100,  # no rule-based signal available (no image/alt-text data in plain content)
        formatting=_clamp(100 - len(table_problems) * 20),
        aeoCompliance=_score_aeo_compliance(
            aeo.readabilityCompliant, aeo.openingParagraphCompliant, aeo.h2QuestionPercent, aeo.faqMinimumCompliant, aeo.faqAnswerLengthCompliant
        ),
    )

    issues: list[QualityIssue] = []
    issue_n = 0

    def next_id() -> str:
        nonlocal issue_n
        issue_n += 1
        return f"issue-{issue_n}"

    for r in repetition.repetition_issues:
        issues.append(
            QualityIssue(
                id=next_id(),
                category="Repetition",
                severity="critical" if r.type == "keyword_stuffing" else "warning",
                affectedText=r.phrase[:120],
                reason=f"Appears {r.count} times ({r.densityPercent}% density).",
                suggestedFix=r.suggestedAlternatives[0] if r.suggestedAlternatives else "Vary the phrasing.",
                canAutoFix=True,
            )
        )

    for s in spelling_issues:
        issues.append(
            QualityIssue(
                id=next_id(),
                category="spelling",
                severity="warning",
                affectedText=s.originalWord,
                reason=s.explanation,
                suggestedFix=f"Use '{s.suggestedWord}' instead.",
                canAutoFix=True,
            )
        )

    for c in needs_review_claims:
        issues.append(
            QualityIssue(
                id=next_id(),
                category="Factual Support",
                severity="critical",
                affectedText=c.text[:120],
                reason=c.explanation or "Unverified claim.",
                suggestedFix="Verify against source data, remove, or mark as [Verify].",
                canAutoFix=False,
            )
        )

    if not aeo.openingParagraphCompliant:
        issues.append(
            QualityIssue(
                id=next_id(),
                category="Clarity",
                severity="warning",
                affectedText="(opening paragraph)",
                reason=f"Opening paragraph is {aeo.openingParagraphWordCount} words; AEO target is 40-60.",
                suggestedFix="Rewrite the opening paragraph to fall within 40-60 words.",
                canAutoFix=True,
            )
        )

    if aeo.h2Total > 0 and aeo.h2QuestionCount < aeo.h2Total:
        issues.append(
            QualityIssue(
                id=next_id(),
                category="Heading Structure",
                severity="warning",
                affectedText=f"{aeo.h2Total - aeo.h2QuestionCount} of {aeo.h2Total} H2 headings",
                reason="Not phrased as a natural question.",
                suggestedFix="Rephrase remaining H2s as questions (How/What/Why/Best way).",
                canAutoFix=True,
            )
        )

    if not aeo.faqMinimumCompliant:
        issues.append(
            QualityIssue(
                id=next_id(),
                category="Heading Structure",
                severity="critical",
                affectedText="FAQ section",
                reason=f"Only {aeo.faqCount} FAQ pairs found; minimum is 5.",
                suggestedFix="Add more FAQ question/answer pairs.",
                canAutoFix=False,
            )
        )
    elif not aeo.faqAnswerLengthCompliant:
        bad = [p.question for p in aeo.faqPairs if not p.compliant]
        issues.append(
            QualityIssue(
                id=next_id(),
                category="Heading Structure",
                severity="warning",
                affectedText="; ".join(bad)[:120],
                reason="One or more FAQ answers fall outside the 50-150 word target.",
                suggestedFix="Expand or trim the flagged answers to 50-150 words.",
                canAutoFix=True,
            )
        )

    if not aeo.readabilityCompliant:
        issues.append(
            QualityIssue(
                id=next_id(),
                category="Clarity",
                severity="warning",
                affectedText="(overall content)",
                reason=f"Flesch Reading Ease is {aeo.fleschReadingEase} (target >60); Grade level {aeo.fleschKincaidGrade}.",
                suggestedFix="Shorten sentences and simplify word choice.",
                canAutoFix=True,
            )
        )

    for problem in table_problems:
        issues.append(
            QualityIssue(
                id=next_id(),
                category="Formatting",
                severity="warning",
                affectedText="(markdown table)",
                reason=problem,
                suggestedFix="Ensure every row in a table has the same number of '|' as the header row.",
                canAutoFix=True,
            )
        )

    category_values = [
        categories.languageQuality,
        categories.clarity,
        categories.repetition,
        categories.searchIntent,
        categories.seoMetadata,
        categories.factualSupport,
        categories.headingStructure,
        categories.accessibility,
        categories.formatting,
        categories.aeoCompliance,
    ]
    overall_score = _clamp(sum(category_values) / len(category_values))

    has_critical = any(i.severity == "critical" for i in issues)
    if has_critical:
        readiness = "Critical Issues Remaining"
    elif overall_score >= 85:
        readiness = "Ready to Publish"
    else:
        readiness = "Needs Minor Review"

    return QualityReport(
        overallScore=overall_score,
        readinessStatus=readiness,
        categories=categories,
        issues=issues,
        claims=claims,
        repetitionIssues=repetition.repetition_issues,
        spellingIssues=spelling_issues,
        aeoDetails=aeo,
    )
