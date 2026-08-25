"""
Ported from reference-blog-factory/src/utils/claimChecker.ts. Pure
rule-based regex logic, no LLM calls -- same as the TS original, with one
deliberate deviation: the superlative-claim check (#1 below) exempts a
sentence if its only superlative trigger is the exact primary-keyword
phrase itself (e.g. target keyword "best packers and movers in Pune"
shouldn't flag every sentence that naturally uses that SEO phrase). Any
other superlative word in the same sentence still triggers normally. The
TS original has no such exemption -- added per explicit instruction, not
silently.
"""

import re
from typing import Optional

from .blog_generator_models import BrandFacts, ClaimItem, ContentBrief

_SUPERLATIVE_RE = re.compile(
    r"\b(best|guaranteed|#1|number one|cheapest|fastest|100%|unmatched|world's best|top-rated)\b",
    re.IGNORECASE,
)
_NUMBER_OR_PRICE_RE = re.compile(
    r"\b(\$\d+|\d+%\s*|\d+\s*percent|\d{4}\s*users|growth of \d+)\b", re.IGNORECASE
)
_POLICY_OR_BRAND_RE = re.compile(
    r"\b(our policy|we offer|free shipping|money-back|discount|our team|our app|seller verification)\b",
    re.IGNORECASE,
)
_OPINION_RE = re.compile(
    r"\b(we recommend|in our opinion|it is suggested|readers should|a great choice)\b", re.IGNORECASE
)


def _without_target_keyword(text: str, primary_keyword: Optional[str]) -> str:
    """Removes exact occurrences of the primary keyword phrase before the
    superlative check runs, so a sentence that only contains a superlative
    word as part of that phrase doesn't trigger -- see module docstring."""
    if not primary_keyword or not primary_keyword.strip():
        return text
    pattern = re.compile(re.escape(primary_keyword.strip()), re.IGNORECASE)
    return pattern.sub(" ", text)


def analyze_claims_and_facts(
    content: str,
    brand_facts: Optional[BrandFacts] = None,
    brief: Optional[ContentBrief] = None,
) -> list[ClaimItem]:
    if not content:
        return []

    claims: list[ClaimItem] = []
    sentences = re.split(r"(?<=[.!?])\s+", content)

    approved_facts_parts = [
        brand_facts.companyDescription if brand_facts else None,
        brand_facts.productsAndServices if brand_facts else None,
        brand_facts.shippingPolicy if brand_facts else None,
        brand_facts.returnPolicy if brand_facts else None,
        brand_facts.discountsAndOffers if brand_facts else None,
        brand_facts.websiteFeatures if brand_facts else None,
        brand_facts.appAvailability if brand_facts else None,
        brand_facts.verificationProcess if brand_facts else None,
        brand_facts.awardsAndCertifications if brand_facts else None,
        *(brand_facts.approvedClaims or [] if brand_facts else []),
        brief.importantFacts if brief else None,
        brief.productInfo if brief else None,
    ]
    approved_facts_str = " ".join(p for p in approved_facts_parts if p).lower()
    approved_claims_list = (brand_facts.approvedClaims or []) if brand_facts else []
    source_urls_str = (brief.sourceUrls if brief else "") or ""
    source_urls_str = source_urls_str.lower()
    primary_keyword = brief.primaryKeyword if brief else None

    for idx, sentence in enumerate(sentences):
        text = sentence.strip()
        if len(text) < 15:
            continue

        lower_text = text.lower()

        # 1. Exaggerated / Superlative claims without proof
        if _SUPERLATIVE_RE.search(text):
            if not _SUPERLATIVE_RE.search(_without_target_keyword(text, primary_keyword)):
                # Only trigger was inside the target keyword phrase itself -- exempt.
                continue
            is_approved = approved_facts_str.find(lower_text) != -1 or any(
                lower_text.find(c.lower()) != -1 for c in approved_claims_list
            )
            claims.append(
                ClaimItem(
                    id=f"claim-{idx}",
                    text=text,
                    status="verified" if is_approved else "needs_review",
                    explanation=(
                        "Supported by approved company claims."
                        if is_approved
                        else "Exaggerated claim (e.g. 'best', 'guaranteed', '100%') requires verified proof or backing data."
                    ),
                )
            )
            continue

        # 2. Specific statistics or numeric data
        if _NUMBER_OR_PRICE_RE.search(text):
            is_supported = bool(approved_facts_str) and (
                approved_facts_str.find(lower_text[:15]) != -1 or bool(source_urls_str)
            )
            claims.append(
                ClaimItem(
                    id=f"claim-{idx}",
                    text=text,
                    status="supported" if is_supported else "needs_review",
                    explanation=(
                        "Statistic supported by provided sources/facts."
                        if is_supported
                        else "Contains specific numeric statistic or price. Verify against current official figures or sources."
                    ),
                )
            )
            continue

        # 3. Brand or Policy assertions ("our shipping policy", "our return policy", "we offer")
        if _POLICY_OR_BRAND_RE.search(text):
            matches_brand_fact = bool(approved_facts_str) and (
                (bool(brand_facts and brand_facts.companyName) and lower_text.find(brand_facts.companyName.lower()) != -1)
                or (bool(brand_facts and brand_facts.shippingPolicy) and "shipping" in lower_text)
                or (bool(brand_facts and brand_facts.returnPolicy) and "return" in lower_text)
            )
            claims.append(
                ClaimItem(
                    id=f"claim-{idx}",
                    text=text,
                    status="verified" if matches_brand_fact else "needs_review",
                    explanation=(
                        "Matches company policy defined in Brand Facts."
                        if matches_brand_fact
                        else "Company capability or policy statement. Confirm against verified business details."
                    ),
                )
            )
            continue

        # 4. Opinion / Recommendation statements
        if _OPINION_RE.search(text):
            claims.append(
                ClaimItem(
                    id=f"claim-{idx}",
                    text=text,
                    status="opinion",
                    explanation="Editorial opinion or recommendation.",
                )
            )

    return claims
