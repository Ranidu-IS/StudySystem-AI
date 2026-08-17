# =====================================================
# FINAL WEIGHTED DECISION ENGINE
# =====================================================

WEIGHTS = {
    "rule_score": 0.30,
    "fuzzy_score": 0.40,
    "degree_relevance": 0.30
}


def clamp_score(value):
    """
    Keep all scores between 0 and 100.
    """
    value = float(value)

    if value < 0:
        return 0.0

    if value > 100:
        return 100.0

    return value


def calculate_final_score(
    rule_score,
    fuzzy_score,
    degree_relevance
):
    """
    Calculates final suitability score.

    Rule-Based Reasoning = 30%
    Fuzzy Logic          = 40%
    Degree Relevance     = 30%
    """

    rule_score = clamp_score(rule_score)
    fuzzy_score = clamp_score(fuzzy_score)
    degree_relevance = clamp_score(
        degree_relevance
    )

    weighted_rule = (
        rule_score
        * WEIGHTS["rule_score"]
    )

    weighted_fuzzy = (
        fuzzy_score
        * WEIGHTS["fuzzy_score"]
    )

    weighted_degree = (
        degree_relevance
        * WEIGHTS["degree_relevance"]
    )

    final_score = (
        weighted_rule
        + weighted_fuzzy
        + weighted_degree
    )

    return {
        "rule_score": round(rule_score, 2),

        "fuzzy_score": round(
            fuzzy_score,
            2
        ),

        "degree_relevance": round(
            degree_relevance,
            2
        ),

        "weighted_rule": round(
            weighted_rule,
            2
        ),

        "weighted_fuzzy": round(
            weighted_fuzzy,
            2
        ),

        "weighted_degree": round(
            weighted_degree,
            2
        ),

        "final_score": round(
            final_score,
            2
        )
    }


def rank_recommendations(items):
    """
    Sort recommendations from highest
    final suitability score to lowest.
    """

    ranked = sorted(
        items,
        key=lambda item: item["final_score"],
        reverse=True
    )

    for index, item in enumerate(
        ranked,
        start=1
    ):
        item["rank"] = index

    return ranked