"""
NEW checker -- no equivalent in reference-blog-factory/src/utils/. Validates
the AEO (answer-engine-optimization) hard constraints from
blog_generator_prompts.py's HARD_CONSTRAINTS_BLOCK / STRICT REQUIREMENTS
(opening-paragraph word count, H2 question-phrasing, FAQ count/length),
plus general readability via the textstat package (Flesch Reading Ease,
Flesch-Kincaid Grade).

Assumes Markdown content ("# H1", "## H2", "### H3") -- the schema's
documented format for GenerateBlogResponse.content. Live testing has
shown Gemini occasionally returns HTML instead despite the prompt
instruction; this checker does not attempt to parse that case -- an H1/H2
count of 0 on genuinely non-empty content is the signal that happened.
The FAQ-section-split approach (H2 "Frequently Asked Questions" followed
by H3 questions, falling back to bold "**Q1: ...**" / "A1: ..." pairs if
no H3s are found) ports both options from
reference-blog-factory/src/utils/faqParser.ts's parseFaqsFromContentAndSchema
-- live testing showed Gemini uses either style depending on the run, so
both are needed, not just the H3 style our prompts ask for.
"""

import re

import textstat

from .blog_generator_models import AEOComplianceDetails, FaqPairCheck

H1_PATTERN = re.compile(r"^#(?!#)\s+(.+)$", re.MULTILINE)
H2_PATTERN = re.compile(r"^##(?!#)\s+(.+)$", re.MULTILINE)
H3_PATTERN = re.compile(r"^###(?!#)\s+(.+)$", re.MULTILINE)
ANY_HEADING_PATTERN = re.compile(r"^#{1,6}\s", re.MULTILINE)
FAQ_HEADING_PATTERN = re.compile(
    r"^##\s+(Frequently Asked Questions|FAQs?|Questions\s*&\s*Answers|Common Questions).*$",
    re.MULTILINE | re.IGNORECASE,
)
# Ported from faqParser.ts's Option B (boldQRegex). No 'm' flag in the TS
# original -- '^' there only anchors the string start; '(?:^|\n)' does the
# actual per-line anchoring, so MULTILINE is deliberately omitted here too.
FAQ_BOLD_QA_PATTERN = re.compile(r"(?:^|\n)\*\*(?:Q:?|Question:?|FAQ:?)?\s*(.+?)\*\*", re.IGNORECASE)
_ANSWER_PREFIX_PATTERN = re.compile(r"^\s*A:?\s*", re.IGNORECASE)


def _word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9']+", text))


def _sentence_count(text: str) -> int:
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    return max(1, len(sentences))


def check_opening_paragraph(content: str) -> tuple[int, bool]:
    """Word count of the paragraph immediately under the H1, and whether it
    falls in the 40-60 word AEO range (HARD_CONSTRAINTS_BLOCK rule 1)."""
    h1_match = H1_PATTERN.search(content)
    start = h1_match.end() if h1_match else 0
    remainder = content[start:].lstrip("\n")
    next_heading = ANY_HEADING_PATTERN.search(remainder)
    paragraph = remainder[: next_heading.start()] if next_heading else remainder
    wc = _word_count(paragraph.strip())
    return wc, 40 <= wc <= 60


def check_h2_questions(content: str) -> tuple[int, int, float]:
    """Count of H2s, how many are phrased as questions, and the percent
    (HARD_CONSTRAINTS_BLOCK rule 2)."""
    h2s = H2_PATTERN.findall(content)
    total = len(h2s)
    question_count = sum(1 for h in h2s if h.strip().endswith("?"))
    percent = round((question_count / total) * 100, 1) if total else 0.0
    return total, question_count, percent


def _answer_span(match: re.Match, all_matches: list[re.Match], index: int, section: str) -> str:
    start = match.end()
    end = all_matches[index + 1].start() if index + 1 < len(all_matches) else len(section)
    return section[start:end].strip()


def _parse_faq_h3(faq_section: str) -> list[FaqPairCheck]:
    """Option A: H3 'Question' headings under the FAQ H2."""
    matches = list(H3_PATTERN.finditer(faq_section))
    pairs: list[FaqPairCheck] = []
    for i, m in enumerate(matches):
        question = m.group(1).strip()
        if not question:
            continue
        answer = _answer_span(m, matches, i, faq_section)
        wc = _word_count(answer)
        pairs.append(FaqPairCheck(question=question, wordCount=wc, compliant=50 <= wc <= 150))
    return pairs


def _parse_faq_bold_qa(faq_section: str) -> list[FaqPairCheck]:
    """Option B: bold '**Q1: ...**' lines, answer text starting with an
    optional 'A:'/'A1:'-style prefix that gets stripped -- ported from
    faqParser.ts's boldQRegex branch, including its exact (imperfect)
    prefix-stripping behavior: 'A1:' only has the 'A' stripped, leaving a
    stray '1:' in the answer, same as the TS original."""
    matches = list(FAQ_BOLD_QA_PATTERN.finditer(faq_section))
    pairs: list[FaqPairCheck] = []
    for i, m in enumerate(matches):
        question = m.group(1).strip()
        if not question:
            continue
        answer_raw = _answer_span(m, matches, i, faq_section)
        answer = _ANSWER_PREFIX_PATTERN.sub("", answer_raw).strip()
        wc = _word_count(answer)
        pairs.append(FaqPairCheck(question=question, wordCount=wc, compliant=50 <= wc <= 150))
    return pairs


def check_faqs(content: str) -> list[FaqPairCheck]:
    """Extract Q&A pairs from the FAQ section (H2 'Frequently Asked
    Questions'), trying H3-heading style first and falling back to bold
    '**Q1: ...**' / 'A1: ...' style if no H3s are found -- mirrors
    faqParser.ts trying its Option A then Option B. Validates each
    answer's word count (HARD_CONSTRAINTS_BLOCK rule 6: >=5 pairs,
    50-150 words each)."""
    faq_match = FAQ_HEADING_PATTERN.search(content)
    if not faq_match:
        return []

    faq_section = content[faq_match.end() :]
    pairs = _parse_faq_h3(faq_section)
    if not pairs:
        pairs = _parse_faq_bold_qa(faq_section)
    return pairs


def analyze_aeo_compliance(content: str) -> AEOComplianceDetails:
    if not content:
        return AEOComplianceDetails(
            fleschReadingEase=0.0,
            fleschKincaidGrade=0.0,
            avgSentenceLength=0.0,
            readabilityCompliant=False,
            openingParagraphWordCount=0,
            openingParagraphCompliant=False,
            h2Total=0,
            h2QuestionCount=0,
            h2QuestionPercent=0.0,
            faqCount=0,
            faqMinimumCompliant=False,
            faqPairs=[],
            faqAnswerLengthCompliant=False,
        )

    # Strip markdown syntax before feeding textstat -- '#', '*', '|' etc.
    # would otherwise be counted as syllables/words and skew the scores.
    plain_text = re.sub(r"[#*`_~>|\[\]()]", " ", content)
    plain_text = re.sub(r"\s+", " ", plain_text).strip()

    flesch = textstat.flesch_reading_ease(plain_text)
    grade = textstat.flesch_kincaid_grade(plain_text)
    words = _word_count(plain_text)
    sentences = _sentence_count(plain_text)
    avg_sentence_length = round(words / sentences, 1) if sentences else 0.0

    opening_wc, opening_ok = check_opening_paragraph(content)
    h2_total, h2_q_count, h2_q_percent = check_h2_questions(content)
    faq_pairs = check_faqs(content)

    return AEOComplianceDetails(
        fleschReadingEase=round(flesch, 1),
        fleschKincaidGrade=round(grade, 1),
        avgSentenceLength=avg_sentence_length,
        readabilityCompliant=flesch > 60,
        openingParagraphWordCount=opening_wc,
        openingParagraphCompliant=opening_ok,
        h2Total=h2_total,
        h2QuestionCount=h2_q_count,
        h2QuestionPercent=h2_q_percent,
        faqCount=len(faq_pairs),
        faqMinimumCompliant=len(faq_pairs) >= 5,
        faqPairs=faq_pairs,
        faqAnswerLengthCompliant=bool(faq_pairs) and all(p.compliant for p in faq_pairs),
    )
