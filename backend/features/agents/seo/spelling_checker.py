"""
Ported from reference-blog-factory/src/utils/spellingChecker.ts. Pure
rule-based logic, no LLM calls -- same as the TS original.

One deliberate deviation: lockedTerms are regex-escaped here before being
compiled into a pattern. The TS original interpolates the raw term into
`new RegExp(...)` unescaped -- harmless for normal brand names, but a
term containing regex metacharacters (e.g. "Acme (Pro)") would silently
produce a broken or unexpectedly-behaving pattern in the original. Since
lockedTerms comes from user-entered brand data, escaping it is basic
input hygiene, not a logic change -- flagged here rather than done
silently.
"""

import re
from typing import Optional

from .blog_generator_models import EnglishVariant, SpellingIssue

_HOMOPHONE_RULES = [
    {
        "wrong": "stationary",
        "correct": "stationery",
        "contextKeywords": [
            "pen", "pens", "paper", "notebook", "office", "desk", "supplies", "card", "envelope", "writing", "store", "shop",
        ],
        "explanation": "'Stationary' means not moving. When referring to paper, pens, and writing materials, use 'stationery'.",
    },
    {
        "wrong": "compliment",
        "correct": "complement",
        "contextKeywords": ["feature", "tool", "outfit", "design", "product", "workflow", "add", "pair", "enhance"],
        "explanation": "'Compliment' is praise. 'Complement' means to complete or enhance something nicely.",
    },
    {
        "wrong": "principal",
        "correct": "principle",
        "contextKeywords": ["rule", "guideline", "concept", "law", "ethics", "foundation", "strategy"],
        "explanation": "'Principal' is a chief or capital sum. Use 'principle' for a fundamental rule or truth.",
    },
    {
        "wrong": "lead",
        "correct": "led",
        "contextKeywords": ["past", "history", "previously", "last year", "guided", "conducted"],
        "explanation": "The past tense of the verb 'to lead' is 'led' (not 'lead').",
    },
    {
        "wrong": "loose",
        "correct": "lose",
        "contextKeywords": ["money", "ranking", "customers", "weight", "traffic", "game", "lead"],
        "explanation": "'Loose' means not tight. Use 'lose' when you suffer a loss or fail to keep something.",
    },
]

_US_TO_UK = [
    ("optimize", "optimise"),
    ("organization", "organisation"),
    ("color", "colour"),
    ("flavor", "flavour"),
    ("center", "centre"),
    ("theater", "theatre"),
    ("analyzer", "analyser"),
]

_UK_TO_US = [
    ("optimise", "optimize"),
    ("organisation", "organization"),
    ("colour", "color"),
    ("flavour", "flavor"),
    ("centre", "center"),
]


def check_spelling_and_terminology(
    text: str,
    topic: str,
    variant: EnglishVariant = "American",
    locked_terms: Optional[list[str]] = None,
) -> list[SpellingIssue]:
    issues: list[SpellingIssue] = []
    if not text:
        return issues

    locked_terms = locked_terms or []
    lower_text = text.lower()
    lower_topic = (topic or "").lower()
    words_in_topic_and_text = f"{lower_topic} {lower_text}"

    # 1. Homophone and domain-specific check
    for rule in _HOMOPHONE_RULES:
        pattern = re.compile(r"\b" + rule["wrong"] + r"\b", re.IGNORECASE)
        for match in pattern.finditer(text):
            is_domain_match = any(kw in words_in_topic_and_text for kw in rule["contextKeywords"])
            if is_domain_match:
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                context = "..." + text[start:end].replace("\n", " ") + "..."
                issues.append(
                    SpellingIssue(
                        id=f"spelling-{match.start()}",
                        originalWord=match.group(0),
                        suggestedWord=rule["correct"],
                        context=context,
                        type="homophone",
                        explanation=rule["explanation"],
                    )
                )

    # 2. English variant check (American vs British/Indian)
    if variant in ("British", "Indian"):
        for us, uk in _US_TO_UK:
            pattern = re.compile(r"\b" + us + r"\b", re.IGNORECASE)
            for match in pattern.finditer(text):
                issues.append(
                    SpellingIssue(
                        id=f"variant-{match.start()}",
                        originalWord=match.group(0),
                        suggestedWord=uk,
                        context=text[max(0, match.start() - 20) : min(len(text), match.end() + 30)],
                        type="variant_mismatch",
                        explanation=f"In {variant} English, preferred spelling is '{uk}' instead of '{us}'.",
                    )
                )
    elif variant == "American":
        for uk, us in _UK_TO_US:
            pattern = re.compile(r"\b" + uk + r"\b", re.IGNORECASE)
            for match in pattern.finditer(text):
                issues.append(
                    SpellingIssue(
                        id=f"variant-{match.start()}",
                        originalWord=match.group(0),
                        suggestedWord=us,
                        context=text[max(0, match.start() - 20) : min(len(text), match.end() + 30)],
                        type="variant_mismatch",
                        explanation=f"In American English, preferred spelling is '{us}' instead of '{uk}'.",
                    )
                )

    # 3. Locked terms check (case-mismatch detection)
    for term in locked_terms:
        if not term or not term.strip():
            continue
        clean_term = term.strip()
        escaped = re.escape(clean_term)  # see module docstring: deviation from the TS original
        ci_pattern = re.compile(r"\b" + escaped + r"\b", re.IGNORECASE)
        exact_pattern = re.compile(r"\b" + escaped + r"\b")
        if ci_pattern.search(text) and not exact_pattern.search(text):
            for m in ci_pattern.findall(text):
                if m != clean_term:
                    issues.append(
                        SpellingIssue(
                            id=f"locked-{m}",
                            originalWord=m,
                            suggestedWord=clean_term,
                            context=f"Brand term '{clean_term}' should maintain exact capitalization.",
                            type="brand_lock",
                            explanation=f"Brand term '{clean_term}' should be written with exact casing as specified.",
                        )
                    )

    return issues
