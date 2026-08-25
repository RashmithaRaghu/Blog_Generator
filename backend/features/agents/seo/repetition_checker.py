"""
Ported from reference-blog-factory/src/utils/repetitionChecker.ts. Pure
rule-based logic, no LLM calls -- same as the TS original, including its
quirks (e.g. "3-4 word phrases" in the original comment but the actual
code only ever slices 3-word n-grams -- ported as written, not as
described).
"""

import re

from .blog_generator_models import KeywordChecklistItem, RepetitionIssue

_COMMON_STOP_PHRASES = {
    "in this section",
    "if you want",
    "there are many",
    "it is important",
    "when it comes",
    "as well as",
    "one of the",
    "for example if",
}

_STOP_NGRAMS = {
    "in order to",
    "one of the",
    "as well as",
    "at the same",
    "the end of",
    "on the other",
    "is one of",
    "to make sure",
    "it is a",
    "this is a",
    "be able to",
}


class RepetitionAnalysis:
    def __init__(
        self,
        primary_count: int,
        primary_density_percent: float,
        word_count: int,
        repetition_issues: list[RepetitionIssue],
        keyword_checklist: list[KeywordChecklistItem],
    ):
        self.primary_count = primary_count
        self.primary_density_percent = primary_density_percent
        self.word_count = word_count
        self.repetition_issues = repetition_issues
        self.keyword_checklist = keyword_checklist


def analyze_repetition_and_keywords(
    content: str, primary_keyword: str, secondary_keywords_str: str = ""
) -> RepetitionAnalysis:
    if not content:
        return RepetitionAnalysis(0, 0.0, 0, [], [])

    clean_text = re.sub(r"[#*`_~>\[\]()]", " ", content)
    clean_text = re.sub(r"\s+", " ", clean_text).strip()
    words = clean_text.lower().split()
    word_count = len(words)

    repetition_issues: list[RepetitionIssue] = []

    # 1. Primary Keyword Density Check
    primary_count = 0
    if primary_keyword and primary_keyword.strip():
        pk_clean = primary_keyword.strip().lower()
        pk_pattern = re.compile(r"\b" + re.escape(pk_clean) + r"\b", re.IGNORECASE)
        primary_count = len(pk_pattern.findall(clean_text))

    primary_density_percent = round((primary_count / word_count) * 100, 2) if word_count > 0 else 0.0

    if primary_count > 0 and primary_density_percent > 2.5:
        repetition_issues.append(
            RepetitionIssue(
                phrase=primary_keyword,
                count=primary_count,
                densityPercent=primary_density_percent,
                locations=["Multiple paragraphs throughout the article"],
                type="keyword_stuffing",
                suggestedAlternatives=[
                    f'Use synonyms or related concepts instead of repeating "{primary_keyword}".',
                    'Replace exact matches with pronouns ("it", "they", "these options").',
                    "Vary heading structure so the primary keyword isn't in every section header.",
                ],
            )
        )

    # 2. Sentence Starters Repetition
    sentences = re.split(r"(?<=[.!?])\s+", content)
    starters_map: dict[str, int] = {}
    for sentence in sentences:
        trimmed = re.sub(r"^[*#\-\s\d.]+", "", sentence.strip()).strip()
        if len(trimmed) > 10:
            first_words = " ".join(trimmed.split()[:3]).lower()
            if len(first_words) >= 6:
                starters_map[first_words] = starters_map.get(first_words, 0) + 1

    for phrase, count in starters_map.items():
        if count >= 3 and phrase not in _COMMON_STOP_PHRASES:
            repetition_issues.append(
                RepetitionIssue(
                    phrase=f'Sentences starting with "{phrase}"',
                    count=count,
                    densityPercent=0,
                    locations=[f"Appears {count} times as paragraph/sentence starters"],
                    type="sentence_starter",
                    suggestedAlternatives=[
                        "Vary sentence openings with active verbs, time references, or conditional clauses.",
                        "Combine short repetitive sentences into structured paragraphs.",
                    ],
                )
            )

    # 3. Repeated N-Grams (3-word phrases, matching the original's actual slice(i, i+3))
    ngram_map: dict[str, int] = {}
    for i in range(len(words) - 3):
        ngram = " ".join(words[i : i + 3])
        if ngram not in _STOP_NGRAMS:
            ngram_map[ngram] = ngram_map.get(ngram, 0) + 1

    for phrase, count in ngram_map.items():
        if count >= 4 and phrase != primary_keyword.lower():
            density = round((count * 3 / word_count) * 100, 2) if word_count > 0 else 0.0
            repetition_issues.append(
                RepetitionIssue(
                    phrase=f'"{phrase}"',
                    count=count,
                    densityPercent=density,
                    locations=[f"Repeated {count} times in the body text"],
                    type="duplicate_idea",
                    suggestedAlternatives=[
                        f'Replace "{phrase}" with concise synonyms or rephrase the sentence structure.'
                    ],
                )
            )

    # 4. Keyword checklist calculation
    secondary_list = (
        [s.strip() for s in re.split(r"[,;\n]+", secondary_keywords_str) if s.strip()]
        if secondary_keywords_str
        else []
    )

    target_pk_count = max(2, round(word_count / 300))
    keyword_checklist = [
        KeywordChecklistItem(
            keyword=primary_keyword or "Primary Keyword",
            count=primary_count,
            targetCount=target_pk_count,
            type="primary",
        )
    ]

    for sec in secondary_list[:5]:
        sec_pattern = re.compile(r"\b" + re.escape(sec.lower()) + r"\b", re.IGNORECASE)
        sec_count = len(sec_pattern.findall(clean_text))
        keyword_checklist.append(
            KeywordChecklistItem(
                keyword=sec,
                count=sec_count,
                targetCount=max(1, round(word_count / 500)),
                type="secondary",
            )
        )

    return RepetitionAnalysis(
        primary_count=primary_count,
        primary_density_percent=primary_density_percent,
        word_count=word_count,
        repetition_issues=repetition_issues,
        keyword_checklist=keyword_checklist,
    )
