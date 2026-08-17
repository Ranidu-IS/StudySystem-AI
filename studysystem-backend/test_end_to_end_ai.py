import os
import json
import psycopg2

from dotenv import load_dotenv

from app.student_profile_engine import (
    extract_student_profile
)

from app.degree_weight_service import (
    get_degree_domain_weights
)

from app.recommendation_pipeline import (
    run_recommendation_pipeline
)


# =====================================================
# ENVIRONMENT
# =====================================================

load_dotenv()


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_connection():

    database_url = os.getenv("DATABASE_URL")

    if database_url:
        return psycopg2.connect(database_url)

    return psycopg2.connect(
        host=os.getenv(
            "DB_HOST",
            "localhost"
        ),
        port=os.getenv(
            "DB_PORT",
            "5432"
        ),
        database=os.getenv(
            "DB_NAME",
            "studysystem_ai"
        ),
        user=os.getenv(
            "DB_USER",
            "postgres"
        ),
        password=os.getenv(
            "DB_PASSWORD"
        )
    )


# =====================================================
# NATURAL LANGUAGE INTERVIEW
#
# IMPORTANT:
# This is NOT a manually created structured profile.
# These are normal student answers.
#
# Llama 3.2 will analyse these answers and create
# the structured student profile automatically.
# =====================================================

interview_history = [

    {
        "role": "assistant",
        "content":
            "What areas of technology are you most interested in?"
    },

    {
        "role": "user",
        "content":
            "I am mainly interested in artificial intelligence, "
            "machine learning and data analysis."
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
            "I am comfortable with Python and SQL. "
            "I also know some React and JavaScript."
    },

    {
        "role": "assistant",
        "content":
            "How would you describe your current technical skill level?"
    },

    {
        "role": "user",
        "content":
            "I think I am intermediate in Python and SQL, "
            "but only beginner level in React."
    },

    {
        "role": "assistant",
        "content":
            "Have you completed any practical projects before?"
    },

    {
        "role": "user",
        "content":
            "Yes. I developed a small machine learning project "
            "using Python and also built a web application."
    },

    {
        "role": "assistant",
        "content":
            "What kind of final year project would you prefer?"
    },

    {
        "role": "user",
        "content":
            "I want an AI or data related project that solves "
            "a real-world problem and is useful for people."
    },

    {
        "role": "assistant",
        "content":
            "What type of career are you interested in after graduation?"
    },

    {
        "role": "user",
        "content":
            "I am interested in working in AI, data analytics "
            "or intelligent software systems."
    }
]


# =====================================================
# MAIN TEST
# =====================================================

connection = None


try:

    # =================================================
    # STEP 1
    # LLM / NLP PROFILE EXTRACTION
    # =================================================

    print("\n======================================")
    print("STEP 1 - LLAMA STUDENT PROFILE")
    print("======================================\n")

    profile = extract_student_profile(
        interview_history
    )

    print(
        json.dumps(
            profile,
            indent=4
        )
    )


    # =================================================
    # STEP 2
    # DATABASE CONNECTION
    # =================================================

    connection = get_connection()

    print("\n======================================")
    print("STEP 2 - DATABASE")
    print("======================================\n")

    print("PostgreSQL connection successful.")


    # =================================================
    # STEP 3
    # SELECT DEGREE
    #
    # KDU BSc (Hons) Information Systems
    # confirmed degree_id = 12
    # =================================================

    degree_id = 12


    # =================================================
    # STEP 4
    # LOAD DEGREE RELEVANCE KNOWLEDGE
    # =================================================

    degree_weights = (
        get_degree_domain_weights(
            connection,
            degree_id
        )
    )

    print(
        f"Loaded {len(degree_weights)} "
        f"degree-domain weights."
    )


    # =================================================
    # STEP 5
    # COMPLETE INTELLIGENT DECISION PIPELINE
    # =================================================

    results = run_recommendation_pipeline(
        profile,
        degree_weights
    )


    # =================================================
    # STEP 6
    # FINAL RESULTS
    # =================================================

    print("\n======================================")
    print("FINAL AI RECOMMENDATION RANKING")
    print("======================================\n")


    for item in results:

        print(
            f"{item['rank']}. "
            f"{item['domain']}"
        )

        print(
            f"   Interest Match: "
            f"{item['interest_score']}%"
        )

        print(
            f"   Skill Match: "
            f"{item['skill_score']}%"
        )

        print(
            f"   Experience: "
            f"{item['experience_score']}%"
        )

        print(
            f"   Career Alignment: "
            f"{item['career_alignment']}%"
        )

        print(
            f"   Rule-Based Score: "
            f"{item['rule_score']}%"
        )

        print(
            f"   Fuzzy Suitability: "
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


        print("   Why:")

        reasons = item.get(
            "rule_reasons",
            []
        )

        if reasons:

            for reason in reasons:

                print(
                    f"      - {reason}"
                )

        else:

            print(
                "      - No strong rule-based match"
            )

        print()


except Exception as error:

    print("\n======================================")
    print("ERROR")
    print("======================================")

    print(
        type(error).__name__,
        ":",
        error
    )


finally:

    if connection:

        connection.close()

        print(
            "\nDatabase connection closed."
        )