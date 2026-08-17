# =====================================================
# RULE-BASED REASONING ENGINE
# =====================================================


LEVEL_VALUES = {
    "unknown": 0,
    "none": 0,
    "beginner": 35,
    "intermediate": 65,
    "advanced": 90,
    "expert": 100
}


DOMAIN_RULES = {

    "Artificial Intelligence and Machine Learning": {
        "interest_keywords": [
            "ai",
            "artificial intelligence",
            "machine learning",
            "deep learning",
            "nlp",
            "natural language processing",
            "computer vision",
            "prediction",
            "classification"
        ],

        "skill_keywords": [
            "python",
            "machine learning",
            "tensorflow",
            "pytorch",
            "scikit-learn"
        ],

        "technology_keywords": [
            "python",
            "tensorflow",
            "pytorch",
            "scikit-learn"
        ]
    },


    "Data Analytics": {
        "interest_keywords": [
            "data",
            "data analysis",
            "analytics",
            "business intelligence",
            "visualization",
            "statistics"
        ],

        "skill_keywords": [
            "python",
            "sql",
            "statistics",
            "power bi",
            "excel",
            "data analysis"
        ],

        "technology_keywords": [
            "python",
            "sql",
            "power bi",
            "tableau",
            "excel"
        ]
    },


    "Recommendation and Decision Support Systems": {
        "interest_keywords": [
            "recommendation",
            "decision support",
            "decision making",
            "personalization",
            "intelligent systems"
        ],

        "skill_keywords": [
            "python",
            "sql",
            "machine learning",
            "data analysis",
            "database"
        ],

        "technology_keywords": [
            "python",
            "sql",
            "postgresql",
            "mysql"
        ]
    },


    "Web and Enterprise Systems": {
        "interest_keywords": [
            "web development",
            "web applications",
            "enterprise",
            "business systems",
            "information systems",
            "full stack"
        ],

        "skill_keywords": [
            "javascript",
            "react",
            "html",
            "css",
            "node",
            "python",
            "java",
            "database"
        ],

        "technology_keywords": [
            "react",
            "javascript",
            "node",
            "django",
            "fastapi",
            "spring",
            "postgresql"
        ]
    },


    "Mobile Applications": {
        "interest_keywords": [
            "mobile",
            "mobile development",
            "android",
            "ios",
            "mobile applications"
        ],

        "skill_keywords": [
            "flutter",
            "dart",
            "kotlin",
            "java",
            "react native"
        ],

        "technology_keywords": [
            "flutter",
            "dart",
            "android",
            "react native",
            "kotlin"
        ]
    },


    "Cyber Security": {
        "interest_keywords": [
            "cyber security",
            "cybersecurity",
            "security",
            "network security",
            "ethical hacking",
            "threat detection"
        ],

        "skill_keywords": [
            "networking",
            "linux",
            "python",
            "security",
            "cybersecurity"
        ],

        "technology_keywords": [
            "linux",
            "wireshark",
            "python",
            "kali linux"
        ]
    },


    "IoT and Smart Systems": {
        "interest_keywords": [
            "iot",
            "internet of things",
            "smart systems",
            "automation",
            "embedded systems",
            "sensors"
        ],

        "skill_keywords": [
            "arduino",
            "raspberry pi",
            "electronics",
            "python",
            "c++"
        ],

        "technology_keywords": [
            "arduino",
            "raspberry pi",
            "mqtt",
            "esp32"
        ]
    },


    "Business Process Automation": {
        "interest_keywords": [
            "business",
            "business process",
            "automation",
            "process improvement",
            "workflow",
            "information systems"
        ],

        "skill_keywords": [
            "business analysis",
            "systems analysis",
            "database",
            "sql",
            "web development"
        ],

        "technology_keywords": [
            "sql",
            "postgresql",
            "python",
            "react"
        ]
    }
}


def normalize(value):
    return str(value).strip().lower()


def contains_keyword(values, keywords):

    values = [normalize(v) for v in values]

    for value in values:
        for keyword in keywords:

            keyword = normalize(keyword)

            if keyword in value or value in keyword:
                return True

    return False


def evaluate_domains(profile):
    """
    Evaluates student profile using explicit rules.

    Returns:
        Domain
        Rule score
        Explanation/reasons
    """

    interests = profile.get("interests", [])
    technologies = profile.get("technologies", [])
    preferred_domains = profile.get("preferred_domains", [])

    skills = profile.get("skills", [])

    experience_level = normalize(
        profile.get(
            "experience_level",
            "unknown"
        )
    )

    results = []

    for domain, rules in DOMAIN_RULES.items():

        score = 0
        reasons = []


        # ---------------------------------------------
        # RULE 1: Student interest matches domain
        # ---------------------------------------------

        if contains_keyword(
            interests,
            rules["interest_keywords"]
        ):
            score += 35

            reasons.append(
                "Student interest matches this domain"
            )


        # ---------------------------------------------
        # RULE 2: Student explicitly prefers domain
        # ---------------------------------------------

        if contains_keyword(
            preferred_domains,
            rules["interest_keywords"]
        ):
            score += 25

            reasons.append(
                "Student explicitly prefers this domain"
            )


        # ---------------------------------------------
        # RULE 3: Relevant technical skills
        # ---------------------------------------------

        best_skill_value = 0
        best_skill_name = None

        for skill in skills:

            skill_name = normalize(
                skill.get("name", "")
            )

            skill_level = normalize(
                skill.get(
                    "level",
                    "unknown"
                )
            )

            for keyword in rules["skill_keywords"]:

                if (
                    normalize(keyword) in skill_name
                    or skill_name in normalize(keyword)
                ):

                    value = LEVEL_VALUES.get(
                        skill_level,
                        0
                    )

                    if value > best_skill_value:

                        best_skill_value = value
                        best_skill_name = skill.get(
                            "name"
                        )

        if best_skill_value > 0:

            skill_points = (
                best_skill_value / 100
            ) * 25

            score += skill_points

            reasons.append(
                f"Relevant skill: {best_skill_name}"
            )


        # ---------------------------------------------
        # RULE 4: Technology match
        # ---------------------------------------------

        if contains_keyword(
            technologies,
            rules["technology_keywords"]
        ):

            score += 10

            reasons.append(
                "Relevant technology experience"
            )


        # ---------------------------------------------
        # RULE 5: Previous experience
        # ---------------------------------------------

        experience_value = LEVEL_VALUES.get(
            experience_level,
            0
        )

        experience_points = (
            experience_value / 100
        ) * 5

        score += experience_points

        if experience_points > 0:

            reasons.append(
                f"Experience level: {experience_level}"
            )


        # ---------------------------------------------
        # Limit score to 100
        # ---------------------------------------------

        score = min(
            round(score, 2),
            100
        )


        results.append({
            "domain": domain,
            "rule_score": score,
            "reasons": reasons
        })


    # Highest rule score first
    results.sort(
        key=lambda item: item["rule_score"],
        reverse=True
    )

    return results