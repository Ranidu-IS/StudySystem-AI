from app.rule_engine import (
    evaluate_domains,
    DOMAIN_RULES,
    LEVEL_VALUES
)

from app.fuzzy_engine import (
    evaluate_fuzzy_suitability
)

from app.decision_engine import (
    calculate_final_score,
    rank_recommendations
)


# =====================================================
# EXPERIENCE SCORES
# =====================================================

EXPERIENCE_SCORES = {
    "none": 10,
    "unknown": 30,
    "beginner": 40,
    "intermediate": 65,
    "advanced": 90,
    "expert": 100
}


def normalize(value):
    return str(value).strip().lower()


def text_matches(text, keywords):
    text = normalize(text)

    if not text:
        return False

    for keyword in keywords:
        keyword = normalize(keyword)

        if not keyword:
            continue

        if keyword in text or text in keyword:
            return True

    return False


# =====================================================
# INTEREST SCORE
# =====================================================

def calculate_interest_score(profile, domain):

    rules = DOMAIN_RULES[domain]

    interests = profile.get(
        "interests",
        []
    )

    preferred_domains = profile.get(
        "preferred_domains",
        []
    )

    # Small baseline
    score = 20


    # -----------------------------------------
    # General interest match
    # -----------------------------------------

    for interest in interests:

        if text_matches(
            interest,
            rules["interest_keywords"]
        ):

            score = max(
                score,
                80
            )


    # -----------------------------------------
    # Explicit preferred domain
    # -----------------------------------------

    for preferred in preferred_domains:

        if text_matches(
            preferred,
            rules["interest_keywords"]
        ):

            score = max(
                score,
                95
            )


    return min(
        score,
        100
    )


# =====================================================
# SKILL SCORE
# =====================================================

def calculate_skill_score(profile, domain):

    rules = DOMAIN_RULES[domain]

    skills = profile.get(
        "skills",
        []
    )

    technologies = profile.get(
        "technologies",
        []
    )

    best_skill_score = 20


    # -----------------------------------------
    # Find strongest relevant skill
    # -----------------------------------------

    for skill in skills:

        skill_name = normalize(
            skill.get(
                "name",
                ""
            )
        )

        skill_level = normalize(
            skill.get(
                "level",
                "unknown"
            )
        )


        for keyword in rules["skill_keywords"]:

            if text_matches(
                skill_name,
                [keyword]
            ):

                level_score = (
                    LEVEL_VALUES.get(
                        skill_level,
                        20
                    )
                )

                best_skill_score = max(
                    best_skill_score,
                    level_score
                )


    # -----------------------------------------
    # Relevant technology bonus
    # -----------------------------------------

    technology_match = False

    for technology in technologies:

        if text_matches(
            technology,
            rules["technology_keywords"]
        ):

            technology_match = True
            break


    if technology_match:

        best_skill_score += 10


    return min(
        best_skill_score,
        100
    )


# =====================================================
# EXPERIENCE
# =====================================================

def calculate_experience_score(profile):

    level = normalize(
        profile.get(
            "experience_level",
            "unknown"
        )
    )

    return EXPERIENCE_SCORES.get(
        level,
        30
    )


# =====================================================
# CAREER ALIGNMENT
# =====================================================

def calculate_career_alignment(
    profile,
    domain
):

    rules = DOMAIN_RULES[domain]

    career_goals = profile.get(
        "career_goals",
        []
    )

    preferred_domains = profile.get(
        "preferred_domains",
        []
    )


    if (
        not career_goals
        and not preferred_domains
    ):
        return 50


    # -----------------------------------------
    # Career goal matches domain
    # -----------------------------------------

    for goal in career_goals:

        if text_matches(
            goal,
            rules["interest_keywords"]
        ):

            return 90


    # -----------------------------------------
    # Preferred domain matches
    # -----------------------------------------

    for preferred in preferred_domains:

        if text_matches(
            preferred,
            rules["interest_keywords"]
        ):

            return 90


    return 55


# =====================================================
# MAIN RECOMMENDATION PIPELINE
# =====================================================

def run_recommendation_pipeline(
    profile,
    degree_domain_weights
):

    # -----------------------------------------
    # 1. RULE-BASED REASONING
    # -----------------------------------------

    rule_results = evaluate_domains(
        profile
    )

    final_results = []

    experience_score = (
        calculate_experience_score(
            profile
        )
    )


    # -----------------------------------------
    # 2. PROCESS EACH DOMAIN
    # -----------------------------------------

    for rule_result in rule_results:

        domain = rule_result[
            "domain"
        ]

        rule_score = float(
            rule_result[
                "rule_score"
            ]
        )


        degree_relevance = float(
            degree_domain_weights.get(
                domain,
                50
            )
        )


        # -------------------------------------
        # Independent input scores
        # -------------------------------------

        interest_score = (
            calculate_interest_score(
                profile,
                domain
            )
        )


        skill_score = (
            calculate_skill_score(
                profile,
                domain
            )
        )


        career_alignment = (
            calculate_career_alignment(
                profile,
                domain
            )
        )


        # -------------------------------------
        # 3. FUZZY LOGIC
        # -------------------------------------

        fuzzy_result = (
            evaluate_fuzzy_suitability(

                interest_match=
                    interest_score,

                skill_match=
                    skill_score,

                experience=
                    experience_score,

                degree_relevance=
                    degree_relevance,

                career_alignment=
                    career_alignment
            )
        )


        fuzzy_score = float(
            fuzzy_result[
                "fuzzy_score"
            ]
        )


        # -------------------------------------
        # 4. FINAL WEIGHTED DECISION
        # -------------------------------------

        decision = (
            calculate_final_score(

                rule_score=
                    rule_score,

                fuzzy_score=
                    fuzzy_score,

                degree_relevance=
                    degree_relevance
            )
        )


        # -------------------------------------
        # 5. STORE RESULT
        # -------------------------------------

        final_results.append({

            "domain":
                domain,

            "interest_score":
                interest_score,

            "skill_score":
                skill_score,

            "experience_score":
                experience_score,

            "career_alignment":
                career_alignment,

            "rule_score":
                decision[
                    "rule_score"
                ],

            "fuzzy_score":
                decision[
                    "fuzzy_score"
                ],

            "degree_relevance":
                decision[
                    "degree_relevance"
                ],

            "final_score":
                decision[
                    "final_score"
                ],

            "rule_reasons":
                rule_result.get(
                    "reasons",
                    []
                ),

            "fuzzy_rules":
                fuzzy_result.get(
                    "fired_rules",
                    []
                )
        })


    # -----------------------------------------
    # 6. FINAL RANKING
    # -----------------------------------------

    ranked_results = (
        rank_recommendations(
            final_results
        )
    )

    return ranked_results