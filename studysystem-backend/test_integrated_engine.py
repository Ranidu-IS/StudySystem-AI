import os
import psycopg2

from dotenv import load_dotenv

from app.degree_weight_service import (
    get_degree_domain_weights
)

from app.recommendation_pipeline import (
    run_recommendation_pipeline
)


# =====================================================
# LOAD ENVIRONMENT VARIABLES
# =====================================================

load_dotenv()


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_connection():

    # First try DATABASE_URL if it exists
    database_url = os.getenv("DATABASE_URL")

    if database_url:
        return psycopg2.connect(database_url)

    # Otherwise use individual DB settings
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
# SAMPLE STUDENT PROFILE
#
# IMPORTANT:
# This is only for integration testing.
# Later Llama 3.2 will automatically create this
# profile from the real student interview.
# =====================================================

profile = {

    "interests": [
        "Artificial Intelligence",
        "Machine Learning",
        "Data Analysis"
    ],

    "skills": [
        {
            "name": "Python",
            "level": "intermediate"
        },
        {
            "name": "SQL",
            "level": "intermediate"
        },
        {
            "name": "React",
            "level": "beginner"
        }
    ],

    "technologies": [
        "Python",
        "SQL",
        "React"
    ],

    "experience_level": "intermediate",

    "preferred_domains": [
        "Artificial Intelligence",
        "Data Analytics"
    ],

    "career_goals": [
        "AI and data related work"
    ],

    "project_preferences": [
        "Solve a real-world problem"
    ]
}


# =====================================================
# RUN TEST
# =====================================================

connection = None


try:

    # -------------------------------------------------
    # 1. CONNECT TO POSTGRESQL
    # -------------------------------------------------

    connection = get_connection()

    print("\n====================================")
    print("DATABASE CONNECTION")
    print("====================================")

    print("SUCCESS ✅")


    # -------------------------------------------------
    # 2. SELECT DEGREE
    #
    # KDU BSc (Hons) Information Systems
    # We already confirmed:
    # degree_id = 12
    # -------------------------------------------------

    degree_id = 12


    # -------------------------------------------------
    # 3. LOAD DEGREE-DOMAIN WEIGHTS
    # -------------------------------------------------

    degree_weights = (
        get_degree_domain_weights(
            connection,
            degree_id
        )
    )


    print("\n====================================")
    print("DEGREE DOMAIN WEIGHTS")
    print("====================================\n")


    for domain, weight in degree_weights.items():

        print(
            f"{domain}: {weight}%"
        )


    print(
        f"\nLoaded {len(degree_weights)} "
        f"domain weights from PostgreSQL."
    )


    # -------------------------------------------------
    # 4. RUN COMPLETE RECOMMENDATION PIPELINE
    #
    # Student Profile
    #       ↓
    # Rule-Based Reasoning
    #       ↓
    # Fuzzy Logic
    #       ↓
    # Degree Relevance
    #       ↓
    # Weighted Decision
    #       ↓
    # Ranking
    # -------------------------------------------------

    results = run_recommendation_pipeline(
        profile,
        degree_weights
    )


    # -------------------------------------------------
    # 5. PRINT FINAL RESULTS
    # -------------------------------------------------

    print("\n\n====================================")
    print("FINAL INTEGRATED AI RANKING")
    print("====================================\n")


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

        print(
            "   Rule Reasons:"
        )

        if item["rule_reasons"]:

            for reason in item["rule_reasons"]:
                print(
                    f"      - {reason}"
                )

        else:
            print(
                "      - No strong rule match"
            )

        print()


except Exception as error:

    print("\n====================================")
    print("ERROR")
    print("====================================")

    print(error)


finally:

    if connection:

        connection.close()

        print(
            "\nDatabase connection closed."
        )