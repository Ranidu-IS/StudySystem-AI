from app.fuzzy_engine import (
    evaluate_fuzzy_suitability
)


result = evaluate_fuzzy_suitability(
    interest_match=90,
    skill_match=70,
    experience=55,
    degree_relevance=95,
    career_alignment=80
)


print("\n===================================")
print("FUZZY LOGIC RESULT")
print("===================================\n")

print(
    f"Final Fuzzy Suitability Score: "
    f"{result['fuzzy_score']}%"
)


print("\nINPUT MEMBERSHIPS\n")

for criterion, memberships in \
        result["input_memberships"].items():

    print(
        criterion,
        "=>",
        memberships
    )


print("\nFIRED FUZZY RULES\n")

for rule in result["fired_rules"]:

    print(
        f"- {rule['rule']}"
        f" -> {rule['result']}"
        f" ({rule['strength']})"
    )


print("\nOUTPUT MEMBERSHIPS\n")

print(
    result["output_memberships"]
)