import json

from app.student_profile_engine import (
    extract_student_profile
)

from app.rule_engine import (
    evaluate_domains
)


# =====================================================
# SAMPLE INTERVIEW
# =====================================================

interview_history = [

    {
        "role": "assistant",
        "content":
            "What areas of technology interest you most?"
    },

    {
        "role": "user",
        "content":
            "I am mainly interested in artificial "
            "intelligence, machine learning and data analysis."
    },

    {
        "role": "assistant",
        "content":
            "What programming languages or technologies "
            "are you comfortable using?"
    },

    {
        "role": "user",
        "content":
            "I know Python at an intermediate level, "
            "SQL and basic React."
    },

    {
        "role": "assistant",
        "content":
            "Have you completed any related projects before?"
    },

    {
        "role": "user",
        "content":
            "Yes. I created one small machine learning "
            "project using Python."
    },

    {
        "role": "assistant",
        "content":
            "What type of project would you prefer?"
    },

    {
        "role": "user",
        "content":
            "I would prefer an AI or data based project "
            "that solves a real problem."
    }
]


# =====================================================
# LLM PROFILE EXTRACTION
# =====================================================

print("\n===================================")
print("STUDENT PROFILE")
print("===================================\n")

profile = extract_student_profile(
    interview_history
)

print(
    json.dumps(
        profile,
        indent=4
    )
)


# =====================================================
# RULE-BASED REASONING
# =====================================================

print("\n===================================")
print("RULE-BASED DOMAIN SCORES")
print("===================================\n")

results = evaluate_domains(profile)

for item in results:

    print(
        f"{item['domain']}: "
        f"{item['rule_score']}%"
    )

    for reason in item["reasons"]:

        print(
            f"   - {reason}"
        )

    print()