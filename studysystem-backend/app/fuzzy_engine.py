def clamp(value, minimum=0.0, maximum=100.0):
    return max(minimum, min(maximum, float(value)))


# =====================================================
# FUZZY MEMBERSHIP FUNCTIONS
# =====================================================

def low_membership(x):
    x = clamp(x)

    if x <= 25:
        return 1.0
    elif x >= 50:
        return 0.0

    return (50 - x) / 25


def medium_membership(x):
    x = clamp(x)

    if x <= 25 or x >= 75:
        return 0.0

    if x == 50:
        return 1.0

    if x < 50:
        return (x - 25) / 25

    return (75 - x) / 25


def high_membership(x):
    x = clamp(x)

    if x <= 50:
        return 0.0
    elif x >= 75:
        return 1.0

    return (x - 50) / 25


def fuzzify(value):
    """
    Convert a 0-100 numerical value into
    LOW / MEDIUM / HIGH fuzzy memberships.
    """

    return {
        "low": round(low_membership(value), 4),
        "medium": round(medium_membership(value), 4),
        "high": round(high_membership(value), 4)
    }


# =====================================================
# FUZZY RULE ENGINE
# =====================================================

def evaluate_fuzzy_suitability(
    interest_match,
    skill_match,
    experience,
    degree_relevance,
    career_alignment
):
    """
    Mamdani-style fuzzy inference system.

    Inputs:
        interest_match      0-100
        skill_match         0-100
        experience          0-100
        degree_relevance    0-100
        career_alignment    0-100

    Output:
        project suitability score 0-100
    """

    interest = fuzzify(interest_match)
    skill = fuzzify(skill_match)
    exp = fuzzify(experience)
    degree = fuzzify(degree_relevance)
    career = fuzzify(career_alignment)

    # Output activation strengths
    output_low = 0.0
    output_medium = 0.0
    output_high = 0.0

    fired_rules = []

    # =================================================
    # RULE 1
    # IF interest HIGH AND skill HIGH
    # AND degree relevance HIGH
    # THEN suitability HIGH
    # =================================================

    activation = min(
        interest["high"],
        skill["high"],
        degree["high"]
    )

    if activation > 0:
        output_high = max(output_high, activation)

        fired_rules.append({
            "rule":
                "High interest + high skill + high degree relevance",
            "result": "HIGH",
            "strength": round(activation, 4)
        })


    # =================================================
    # RULE 2
    # HIGH interest + MEDIUM skill + HIGH degree
    # → HIGH suitability
    # =================================================

    activation = min(
        interest["high"],
        skill["medium"],
        degree["high"]
    )

    if activation > 0:
        output_high = max(output_high, activation)

        fired_rules.append({
            "rule":
                "High interest + medium skill + high degree relevance",
            "result": "HIGH",
            "strength": round(activation, 4)
        })


    # =================================================
    # RULE 3
    # HIGH interest + LOW skill + HIGH degree
    # → MEDIUM
    # =================================================

    activation = min(
        interest["high"],
        skill["low"],
        degree["high"]
    )

    if activation > 0:
        output_medium = max(
            output_medium,
            activation
        )

        fired_rules.append({
            "rule":
                "High interest + low skill + high degree relevance",
            "result": "MEDIUM",
            "strength": round(activation, 4)
        })


    # =================================================
    # RULE 4
    # MEDIUM interest + HIGH skill + HIGH degree
    # → HIGH
    # =================================================

    activation = min(
        interest["medium"],
        skill["high"],
        degree["high"]
    )

    if activation > 0:
        output_high = max(
            output_high,
            activation
        )

        fired_rules.append({
            "rule":
                "Medium interest + high skill + high degree relevance",
            "result": "HIGH",
            "strength": round(activation, 4)
        })


    # =================================================
    # RULE 5
    # MEDIUM interest + MEDIUM skill + HIGH degree
    # → MEDIUM
    # =================================================

    activation = min(
        interest["medium"],
        skill["medium"],
        degree["high"]
    )

    if activation > 0:
        output_medium = max(
            output_medium,
            activation
        )

        fired_rules.append({
            "rule":
                "Medium interest + medium skill + high degree relevance",
            "result": "MEDIUM",
            "strength": round(activation, 4)
        })


    # =================================================
    # RULE 6
    # HIGH career alignment + HIGH degree relevance
    # + HIGH interest
    # → HIGH
    # =================================================

    activation = min(
        career["high"],
        degree["high"],
        interest["high"]
    )

    if activation > 0:
        output_high = max(
            output_high,
            activation
        )

        fired_rules.append({
            "rule":
                "High career alignment + high degree relevance + high interest",
            "result": "HIGH",
            "strength": round(activation, 4)
        })


    # =================================================
    # RULE 7
    # HIGH interest + LOW experience + HIGH degree
    # → MEDIUM
    # =================================================

    activation = min(
        interest["high"],
        exp["low"],
        degree["high"]
    )

    if activation > 0:
        output_medium = max(
            output_medium,
            activation
        )

        fired_rules.append({
            "rule":
                "High interest + low experience + high degree relevance",
            "result": "MEDIUM",
            "strength": round(activation, 4)
        })


    # =================================================
    # RULE 8
    # LOW interest + LOW skill
    # → LOW
    # =================================================

    activation = min(
        interest["low"],
        skill["low"]
    )

    if activation > 0:
        output_low = max(
            output_low,
            activation
        )

        fired_rules.append({
            "rule":
                "Low interest + low skill",
            "result": "LOW",
            "strength": round(activation, 4)
        })


    # =================================================
    # RULE 9
    # LOW degree relevance
    # → LOW
    # =================================================

    activation = degree["low"]

    if activation > 0:
        output_low = max(
            output_low,
            activation
        )

        fired_rules.append({
            "rule":
                "Low degree relevance",
            "result": "LOW",
            "strength": round(activation, 4)
        })


    # =================================================
    # RULE 10
    # MEDIUM career + MEDIUM interest + MEDIUM skill
    # → MEDIUM
    # =================================================

    activation = min(
        career["medium"],
        interest["medium"],
        skill["medium"]
    )

    if activation > 0:
        output_medium = max(
            output_medium,
            activation
        )

        fired_rules.append({
            "rule":
                "Medium career alignment + medium interest + medium skill",
            "result": "MEDIUM",
            "strength": round(activation, 4)
        })


    # =====================================================
    # CENTROID DEFUZZIFICATION
    # =====================================================

    numerator = 0.0
    denominator = 0.0

    for x in range(0, 101):

        low_value = min(
            output_low,
            low_membership(x)
        )

        medium_value = min(
            output_medium,
            medium_membership(x)
        )

        high_value = min(
            output_high,
            high_membership(x)
        )

        aggregated = max(
            low_value,
            medium_value,
            high_value
        )

        numerator += x * aggregated
        denominator += aggregated

    if denominator == 0:
        fuzzy_score = 50.0
    else:
        fuzzy_score = numerator / denominator

    return {
        "fuzzy_score": round(fuzzy_score, 2),

        "input_memberships": {
            "interest": interest,
            "skill": skill,
            "experience": exp,
            "degree_relevance": degree,
            "career_alignment": career
        },

        "output_memberships": {
            "low": round(output_low, 4),
            "medium": round(output_medium, 4),
            "high": round(output_high, 4)
        },

        "fired_rules": fired_rules
    }