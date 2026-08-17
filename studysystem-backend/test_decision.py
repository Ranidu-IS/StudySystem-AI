from app.decision_engine import (
    calculate_final_score,
    rank_recommendations
)


# ================================================
# SAMPLE DOMAIN RESULTS
# ================================================

sample_domains = [

    {
        "domain":
            "Artificial Intelligence and Machine Learning",

        "rule_score": 82,
        "fuzzy_score": 88,
        "degree_relevance": 75
    },

    {
        "domain":
            "Data Analytics",

        "rule_score": 78,
        "fuzzy_score": 85,
        "degree_relevance": 90
    },

    {
        "domain":
            "Recommendation and Decision Support Systems",

        "rule_score": 85,
        "fuzzy_score": 91,
        "degree_relevance": 95
    },

    {
        "domain":
            "Web and Enterprise Systems",

        "rule_score": 65,
        "fuzzy_score": 72,
        "degree_relevance": 90
    },

    {
        "domain":
            "Cyber Security",

        "rule_score": 30,
        "fuzzy_score": 45,
        "degree_relevance": 55
    }
]


results = []


for domain in sample_domains:

    decision = calculate_final_score(
        rule_score=domain["rule_score"],
        fuzzy_score=domain["fuzzy_score"],
        degree_relevance=domain[
            "degree_relevance"
        ]
    )

    results.append({
        "domain": domain["domain"],
        **decision
    })


ranked = rank_recommendations(
    results
)


print("\n====================================")
print("FINAL AI DECISION RANKING")
print("====================================\n")


for item in ranked:

    print(
        f"{item['rank']}. "
        f"{item['domain']}"
    )

    print(
        f"   Rule Score: "
        f"{item['rule_score']}%"
    )

    print(
        f"   Fuzzy Score: "
        f"{item['fuzzy_score']}%"
    )

    print(
        f"   Degree Relevance: "
        f"{item['degree_relevance']}%"
    )

    print(
        f"   FINAL MATCH: "
        f"{item['final_score']}%"
    )

    print()