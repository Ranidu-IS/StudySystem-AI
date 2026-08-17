import json

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import text
from ollama import chat


from .database import engine
from .student_profile_engine import extract_student_profile
from .degree_weight_service import get_degree_domain_weights
from .recommendation_pipeline import run_recommendation_pipeline


# =========================================================
# FASTAPI APP
# =========================================================

app = FastAPI(
    title="StudySystem AI",
    description="AI-Based Final Year Project Topic Recommendation System",
    version="1.0.0",
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# REQUEST MODELS
# =========================================================

class ChatRequest(BaseModel):
    message: str


class StartInterviewRequest(BaseModel):
    university_id: int
    degree_id: int


class InterviewAnswerRequest(BaseModel):
    answer: str


# =========================================================
# GENERAL HELPERS
# =========================================================

def value_to_text(value):

    if value is None:
        return ""

    if isinstance(value, list):
        return "\n".join(
            f"- {item}"
            for item in value
        )

    if isinstance(value, dict):
        return json.dumps(value)

    return str(value)


def text_to_list(value):

    if not value:
        return []

    lines = str(value).splitlines()

    cleaned = []

    for line in lines:

        item = line.strip()

        if item.startswith("-"):
            item = item[1:].strip()

        if item:
            cleaned.append(item)

    return cleaned


def clamp_score(value):

    try:
        score = float(value)

    except (TypeError, ValueError):
        return 50.0

    return max(
        0.0,
        min(100.0, score)
    )


# =========================================================
# INTERVIEW DATABASE HELPERS
# =========================================================

def get_interview_context(session_id: int):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    s.id AS session_id,
                    s.completed_at,

                    u.id AS user_id,

                    un.id AS university_id,
                    un.name AS university_name,

                    f.id AS faculty_id,
                    f.name AS faculty_name,

                    d.id AS degree_id,
                    d.name AS degree_name

                FROM interview_sessions s

                JOIN users u
                    ON s.user_id = u.id

                JOIN universities un
                    ON u.university_id = un.id

                JOIN faculties f
                    ON u.faculty_id = f.id

                JOIN degrees d
                    ON u.degree_id = d.id

                WHERE s.id = :session_id;
            """),
            {
                "session_id": session_id
            }
        ).mappings().first()

    if not result:

        raise HTTPException(
            status_code=404,
            detail="Interview session not found"
        )

    return dict(result)


def get_interview_messages(session_id: int):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    id,
                    sender,
                    message,
                    created_at

                FROM interview_messages

                WHERE session_id = :session_id

                ORDER BY id;
            """),
            {
                "session_id": session_id
            }
        ).mappings().all()

    return [
        dict(row)
        for row in result
    ]


def get_question_templates():

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    question_order,
                    category,
                    question

                FROM interview_question_templates

                WHERE is_active = TRUE

                ORDER BY question_order;
            """)
        ).mappings().all()

    return [
        dict(row)
        for row in result
    ]


def save_message(
    session_id: int,
    sender: str,
    message: str
):

    with engine.begin() as connection:

        connection.execute(
            text("""
                INSERT INTO interview_messages (
                    session_id,
                    sender,
                    message
                )

                VALUES (
                    :session_id,
                    :sender,
                    :message
                );
            """),
            {
                "session_id": session_id,
                "sender": sender,
                "message": message
            }
        )


def save_interview_profile(
    session_id: int,
    profile: dict
):

    with engine.begin() as connection:

        connection.execute(
            text("""
                INSERT INTO interview_profiles (
                    session_id,
                    technical_skills,
                    practical_experience,
                    interests,
                    preferred_technologies,
                    preferred_project_type,
                    strengths,
                    career_goals
                )

                VALUES (
                    :session_id,
                    :technical_skills,
                    :practical_experience,
                    :interests,
                    :preferred_technologies,
                    :preferred_project_type,
                    :strengths,
                    :career_goals
                )

                ON CONFLICT (session_id)

                DO UPDATE SET

                    technical_skills =
                        EXCLUDED.technical_skills,

                    practical_experience =
                        EXCLUDED.practical_experience,

                    interests =
                        EXCLUDED.interests,

                    preferred_technologies =
                        EXCLUDED.preferred_technologies,

                    preferred_project_type =
                        EXCLUDED.preferred_project_type,

                    strengths =
                        EXCLUDED.strengths,

                    career_goals =
                        EXCLUDED.career_goals,

                    updated_at =
                        CURRENT_TIMESTAMP;
            """),
            {
                "session_id":
                    session_id,

                "technical_skills":
                    value_to_text(
                        profile.get(
                            "technical_skills"
                        )
                    ),

                "practical_experience":
                    value_to_text(
                        profile.get(
                            "practical_experience"
                        )
                    ),

                "interests":
                    value_to_text(
                        profile.get(
                            "interests"
                        )
                    ),

                "preferred_technologies":
                    value_to_text(
                        profile.get(
                            "preferred_technologies"
                        )
                    ),

                "preferred_project_type":
                    value_to_text(
                        profile.get(
                            "preferred_project_type"
                        )
                    ),

                "strengths":
                    value_to_text(
                        profile.get(
                            "strengths"
                        )
                    ),

                "career_goals":
                    value_to_text(
                        profile.get(
                            "career_goals"
                        )
                    ),
            }
        )


def get_interview_profile(session_id: int):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    technical_skills,
                    practical_experience,
                    interests,
                    preferred_technologies,
                    preferred_project_type,
                    strengths,
                    career_goals

                FROM interview_profiles

                WHERE session_id = :session_id;
            """),
            {
                "session_id": session_id
            }
        ).mappings().first()

    if not result:
        return None

    return dict(result)


def mark_interview_complete(session_id: int):

    with engine.begin() as connection:

        connection.execute(
            text("""
                UPDATE interview_sessions

                SET completed_at =
                    CURRENT_TIMESTAMP

                WHERE id = :session_id;
            """),
            {
                "session_id": session_id
            }
        )


# =========================================================
# FALLBACK INTERVIEW QUESTIONS
# =========================================================

def fallback_question(answer_count: int):

    questions = [
        "Which areas of computing or technology are you most interested in exploring for your final year project?",

        "What programming languages, frameworks, tools, or technologies are you currently comfortable working with?",

        "Can you tell me about a practical project, application, or technical task you have worked on before?",

        "What kind of real-world problem would you enjoy solving with a software or technology project?",

        "Which technical tasks do you feel most confident doing, such as coding, interface design, databases, AI, networking, or hardware?",

        "Would you prefer to use technologies you already know, or are you willing to learn new technologies for your final year project?",

        "What type of project would you enjoy most, such as AI, web, mobile, IoT, cybersecurity, data science, or another area?",

        "What technical field or career direction are you most interested in after graduation?",
    ]

    index = min(
        answer_count,
        len(questions) - 1
    )

    return questions[index]


# =========================================================
# ADAPTIVE AI INTERVIEW ENGINE
# =========================================================

def generate_ai_interview_decision(
    context: dict,
    messages: list
):

    templates = get_question_templates()

    answer_count = len([
        message
        for message in messages
        if message["sender"] == "user"
    ])

    template_text = "\n".join([
        (
            f"- {template['category']}: "
            f"{template['question']}"
        )
        for template in templates
    ])

    system_prompt = f"""
You are the adaptive AI interviewer inside
StudySystem AI.

StudySystem AI is an AI-Based Final Year
Project Topic Recommendation System.

STUDENT ACADEMIC CONTEXT

University:
{context["university_name"]}

Faculty:
{context["faculty_name"]}

Degree:
{context["degree_name"]}


YOUR PURPOSE

Understand the student's:

- technical interests
- programming skills
- practical technical ability
- previous practical experience
- technologies they already know
- technologies they want to learn
- technical strengths
- preferred project areas
- real-world problems they want to solve
- career goals


IMPORTANT RULES

Never ask about GPA.

Never use academic grades to judge
practical technical ability.

This interview MUST be adaptive.

Do not mechanically ask every student
the same questions.

Use previous answers to decide
the most useful next question.

If a student mentions a project,
technology, framework, skill, or interest,
ask a useful follow-up question when appropriate.

Ask ONE question at a time.

Do not repeat questions.

Do not ask for information already clearly given.

Keep questions natural, friendly,
short and easy to understand.

Do NOT recommend project topics yet.


REFERENCE QUESTION THEMES

These are guidance only.
They are NOT a fixed questionnaire.

{template_text}


INTERVIEW LENGTH

Normally collect between 4 and 8
meaningful student answers.

Do not finish before at least 4 answers.

After 4 answers, complete only if
enough information has been collected.

Do not continue after 8 meaningful answers.


OUTPUT

Return ONLY valid JSON.

When continuing:

{{
  "interview_complete": false,
  "question": "one useful next question",
  "profile": {{
    "technical_skills": "",
    "practical_experience": "",
    "interests": "",
    "preferred_technologies": "",
    "preferred_project_type": "",
    "strengths": "",
    "career_goals": ""
  }}
}}

When complete:

{{
  "interview_complete": true,
  "question": "",
  "profile": {{
    "technical_skills": "clear summary",
    "practical_experience": "clear summary",
    "interests": "clear summary",
    "preferred_technologies": "clear summary",
    "preferred_project_type": "clear summary",
    "strengths": "clear summary",
    "career_goals": "clear summary"
  }}
}}
"""

    ollama_messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    if not messages:

        ollama_messages.append({
            "role": "user",
            "content":
                "Start the adaptive interview and ask the most useful first question."
        })

    else:

        for message in messages:

            role = (
                "assistant"
                if message["sender"] == "assistant"
                else "user"
            )

            ollama_messages.append({
                "role": role,
                "content": message["message"]
            })

    response = chat(
        model="llama3.2",
        messages=ollama_messages,
        format="json",
    )

    try:

        decision = json.loads(
            response.message.content
        )

    except Exception:

        decision = {
            "interview_complete": False,
            "question":
                fallback_question(
                    answer_count
                ),
            "profile": {}
        }

    # -----------------------------------------------------
    # Backend Safety Rules
    # -----------------------------------------------------

    if answer_count < 4:
        decision["interview_complete"] = False

    if answer_count >= 8:
        decision["interview_complete"] = True

    if "profile" not in decision:
        decision["profile"] = {}

    if not decision.get(
        "interview_complete",
        False
    ):

        decision["question"] = (
            decision.get("question")
            or fallback_question(
                answer_count
            )
        )

    return decision


def process_next_ai_step(session_id: int):

    context = get_interview_context(
        session_id
    )

    messages = get_interview_messages(
        session_id
    )

    decision = generate_ai_interview_decision(
        context,
        messages
    )

    if decision.get(
        "interview_complete",
        False
    ):

        profile = decision.get(
            "profile",
            {}
        )

        save_interview_profile(
            session_id,
            profile
        )

        mark_interview_complete(
            session_id
        )

        completion_message = (
            "Thank you. I now have enough information "
            "about your interests, practical skills, "
            "technical strengths, and goals. "
            "I will prepare your personalized "
            "final year project recommendations."
        )

        save_message(
            session_id,
            "assistant",
            completion_message
        )

    else:

        save_message(
            session_id,
            "assistant",
            decision["question"]
        )


# =========================================================
# RECOMMENDATION HELPERS
# =========================================================

def get_saved_recommendations(session_id: int):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    id,
                    rank_no,
                    project_title,
                    domain,
                    difficulty,
                    description,
                    reason,
                    required_technologies,
                    skills_to_learn,
                    skill_match_score,
                    interest_match_score,
                    feasibility_score,
                    score

                FROM project_recommendations

                WHERE session_id = :session_id

                ORDER BY rank_no ASC;
            """),
            {
                "session_id": session_id
            }
        ).mappings().all()

    return [
        dict(row)
        for row in result
    ]


def save_recommendations(
    session_id: int,
    user_id: int,
    recommendations: list
):

    with engine.begin() as connection:

        connection.execute(
            text("""
                DELETE FROM project_recommendations
                WHERE session_id = :session_id;
            """),
            {"session_id": session_id}
        )

        for rank_no, recommendation in enumerate(
            recommendations,
            start=1
        ):

            skill_score = clamp_score(
                recommendation.get("skill_match_score")
            )

            interest_score = clamp_score(
                recommendation.get("interest_match_score")
            )

            feasibility_score = clamp_score(
                recommendation.get("feasibility_score")
            )

            # IMPORTANT:
            # If the deterministic AI decision pipeline already supplied
            # a final score, use that score. Otherwise fall back to the
            # older weighted calculation for backwards compatibility.
            if recommendation.get("score") is not None:
                overall_score = clamp_score(
                    recommendation.get("score")
                )
            else:
                overall_score = round(
                    (
                        skill_score * 0.40
                        + interest_score * 0.35
                        + feasibility_score * 0.25
                    ),
                    2
                )

            connection.execute(
                text("""
                    INSERT INTO project_recommendations (
                        user_id,
                        session_id,
                        rank_no,
                        project_title,
                        domain,
                        difficulty,
                        description,
                        reason,
                        required_technologies,
                        skills_to_learn,
                        skill_match_score,
                        interest_match_score,
                        feasibility_score,
                        score
                    )
                    VALUES (
                        :user_id,
                        :session_id,
                        :rank_no,
                        :project_title,
                        :domain,
                        :difficulty,
                        :description,
                        :reason,
                        :required_technologies,
                        :skills_to_learn,
                        :skill_match_score,
                        :interest_match_score,
                        :feasibility_score,
                        :score
                    );
                """),
                {
                    "user_id": user_id,
                    "session_id": session_id,
                    "rank_no": rank_no,
                    "project_title": value_to_text(
                        recommendation.get("project_title")
                    ),
                    "domain": value_to_text(
                        recommendation.get("domain")
                    ),
                    "difficulty": value_to_text(
                        recommendation.get("difficulty")
                    ),
                    "description": value_to_text(
                        recommendation.get("description")
                    ),
                    "reason": value_to_text(
                        recommendation.get("reason")
                    ),
                    "required_technologies": value_to_text(
                        recommendation.get("required_technologies")
                    ),
                    "skills_to_learn": value_to_text(
                        recommendation.get("skills_to_learn")
                    ),
                    "skill_match_score": skill_score,
                    "interest_match_score": interest_score,
                    "feasibility_score": feasibility_score,
                    "score": overall_score,
                }
            )


# =========================================================
# AI PROJECT RECOMMENDATION ENGINE
# =========================================================

def get_algorithmic_rankings(
    session_id: int,
    degree_id: int
):
    """
    Build the deterministic AI recommendation context from the
    completed interview.

    Flow:
      interview messages
        -> Llama structured profile extraction
        -> PostgreSQL degree-domain weights
        -> rule-based reasoning
        -> fuzzy logic
        -> weighted decision/ranking
    """

    messages = get_interview_messages(session_id)

    interview_history = []

    for message in messages:
        sender = message.get("sender")

        if sender not in ("assistant", "user"):
            continue

        interview_history.append({
            "role": sender,
            "content": message.get("message", "")
        })

    if not interview_history:
        raise HTTPException(
            status_code=400,
            detail="Interview messages not found"
        )

    # Llama is used here only to convert natural-language interview
    # answers into a structured student profile.
    structured_profile = extract_student_profile(
        interview_history
    )

    raw_connection = None

    try:
        # degree_weight_service.py expects a DBAPI connection
        # exposing .cursor(), so use SQLAlchemy's raw connection.
        raw_connection = engine.raw_connection()

        degree_weights = get_degree_domain_weights(
            raw_connection,
            degree_id
        )

    finally:
        if raw_connection is not None:
            raw_connection.close()

    ranked_domains = run_recommendation_pipeline(
        structured_profile,
        degree_weights
    )

    return structured_profile, ranked_domains


def generate_project_recommendations(
    context: dict,
    profile: dict,
    ranked_domains: list
):

    top_domains = ranked_domains[:5]

    if len(top_domains) < 5:
        raise HTTPException(
            status_code=500,
            detail=(
                "The decision engine could not produce "
                "five ranked project domains."
            )
        )

    ranked_domain_text = "\n".join(
        f'{item["rank"]}. {item["domain"]} '
        f'(Final Match: {item["final_score"]}%)'
        for item in top_domains
    )

    prompt = f"""
You are the project-idea generation component inside
StudySystem AI.

IMPORTANT:
The project domains have ALREADY been selected and ranked by
our deterministic AI decision pipeline using:

- Rule-Based Reasoning
- Fuzzy Logic
- PostgreSQL Degree Relevance
- Weighted Decision Ranking

You must NOT override this ranking.
You must NOT invent suitability percentages.
Your task is only to create one realistic Final Year Project
idea for each already-ranked domain.

ACADEMIC CONTEXT

University:
{context["university_name"]}

Faculty:
{context["faculty_name"]}

Degree:
{context["degree_name"]}

STUDENT PROFILE

Technical Skills:
{profile.get("technical_skills", "")}

Practical Experience:
{profile.get("practical_experience", "")}

Interests:
{profile.get("interests", "")}

Preferred Technologies:
{profile.get("preferred_technologies", "")}

Preferred Project Type:
{profile.get("preferred_project_type", "")}

Strengths:
{profile.get("strengths", "")}

Career Goals:
{profile.get("career_goals", "")}

ALGORITHM-RANKED DOMAINS

{ranked_domain_text}

RULES

1. Generate EXACTLY FIVE recommendations.
2. Generate exactly ONE recommendation for each ranked domain.
3. Use the EXACT domain names shown above.
4. Preserve the domain order shown above.
5. Do not calculate or output match scores.
6. Never use GPA.
7. Do not judge practical ability using grades.
8. Projects must be realistic undergraduate Final Year Projects.
9. Avoid five variations of the same project.
10. Prefer technologies the student already knows when appropriate.
11. You may suggest reasonable new technologies to learn.
12. Difficulty must be exactly one of:
    Easy, Medium, Medium-Hard, Hard

OUTPUT ONLY VALID JSON

{{
  "recommendations": [
    {{
      "project_title": "Project title",
      "domain": "EXACT ranked domain name",
      "difficulty": "Medium",
      "description": "Clear project description and core features.",
      "reason": "Why this project specifically matches the student.",
      "required_technologies": [
        "Technology 1",
        "Technology 2"
      ],
      "skills_to_learn": [
        "Skill 1",
        "Skill 2"
      ]
    }}
  ]
}}

There MUST be exactly five recommendations.
"""

    response = chat(
        model="llama3.2",
        messages=[
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": (
                    "Generate the five project ideas for the "
                    "already-ranked domains now."
                )
            }
        ],
        format="json",
    )

    try:
        data = json.loads(
            response.message.content
        )

        generated = data.get(
            "recommendations",
            []
        )

    except Exception:
        generated = []

    if len(generated) < 5:
        raise HTTPException(
            status_code=500,
            detail=(
                "AI could not generate five valid "
                "project ideas. Please try again."
            )
        )

    # Index LLM outputs by exact domain.
    generated_by_domain = {}

    for recommendation in generated:
        domain = str(
            recommendation.get("domain", "")
        ).strip()

        if domain:
            generated_by_domain[domain] = recommendation

    final_recommendations = []

    for domain_result in top_domains:
        domain_name = domain_result["domain"]

        recommendation = generated_by_domain.get(
            domain_name
        )

        if recommendation is None:
            raise HTTPException(
                status_code=500,
                detail=(
                    "AI did not return a project for ranked domain: "
                    f"{domain_name}"
                )
            )

        # Scores are NOT decided by Llama. They come directly from
        # our rule/fuzzy/degree-relevance decision pipeline.
        recommendation["domain"] = domain_name
        recommendation["skill_match_score"] = clamp_score(
            domain_result.get("skill_score")
        )
        recommendation["interest_match_score"] = clamp_score(
            domain_result.get("interest_score")
        )
        recommendation["feasibility_score"] = clamp_score(
            domain_result.get("fuzzy_score")
        )
        recommendation["score"] = clamp_score(
            domain_result.get("final_score")
        )

        final_recommendations.append(
            recommendation
        )

    return final_recommendations


def generate_and_save_recommendations(
    session_id: int
):

    context = get_interview_context(
        session_id
    )

    if not context["completed_at"]:
        raise HTTPException(
            status_code=400,
            detail=(
                "Interview must be completed "
                "before recommendations can be generated."
            )
        )

    existing = get_saved_recommendations(
        session_id
    )

    if existing:
        return existing

    saved_profile = get_interview_profile(
        session_id
    )

    if not saved_profile:
        raise HTTPException(
            status_code=400,
            detail="Interview profile not found"
        )

    # Run our actual AI decision engine first.
    structured_profile, ranked_domains = (
        get_algorithmic_rankings(
            session_id,
            context["degree_id"]
        )
    )

    # Llama now generates project wording/ideas only inside the
    # algorithmically selected top-five domains.
    recommendations = generate_project_recommendations(
        context,
        saved_profile,
        ranked_domains
    )

    save_recommendations(
        session_id,
        context["user_id"],
        recommendations
    )

    return get_saved_recommendations(
        session_id
    )


# =========================================================
# PROJECT DETAILS HELPERS
# =========================================================

def get_recommendation(
    recommendation_id: int
):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    pr.id,
                    pr.session_id,
                    pr.user_id,
                    pr.project_title,
                    pr.domain,
                    pr.difficulty,
                    pr.description,
                    pr.reason,
                    pr.required_technologies,
                    pr.skills_to_learn,

                    u.name AS university_name,
                    d.name AS degree_name,

                    ip.technical_skills,
                    ip.practical_experience,
                    ip.interests,
                    ip.preferred_technologies,
                    ip.preferred_project_type,
                    ip.strengths,
                    ip.career_goals

                FROM project_recommendations pr

                JOIN interview_sessions s
                    ON pr.session_id = s.id

                JOIN users usr
                    ON s.user_id = usr.id

                JOIN universities u
                    ON usr.university_id = u.id

                JOIN degrees d
                    ON usr.degree_id = d.id

                LEFT JOIN interview_profiles ip
                    ON ip.session_id = s.id

                WHERE pr.id = :recommendation_id;
            """),
            {
                "recommendation_id":
                    recommendation_id
            }
        ).mappings().first()

    if not result:

        raise HTTPException(
            status_code=404,
            detail="Recommendation not found"
        )

    return dict(result)


def get_saved_project_details(
    recommendation_id: int
):

    with engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT
                    id,
                    recommendation_id,
                    problem_statement,
                    objectives,
                    main_features,
                    methodology,
                    technologies,
                    system_modules,
                    expected_outcome,
                    possible_challenges,
                    future_improvements

                FROM recommendation_details

                WHERE recommendation_id =
                    :recommendation_id;
            """),
            {
                "recommendation_id":
                    recommendation_id
            }
        ).mappings().first()

    if not result:
        return None

    return dict(result)


def save_project_details(
    recommendation_id: int,
    details: dict
):

    with engine.begin() as connection:

        connection.execute(
            text("""
                INSERT INTO recommendation_details (
                    recommendation_id,
                    problem_statement,
                    objectives,
                    main_features,
                    methodology,
                    technologies,
                    system_modules,
                    expected_outcome,
                    possible_challenges,
                    future_improvements
                )

                VALUES (
                    :recommendation_id,
                    :problem_statement,
                    :objectives,
                    :main_features,
                    :methodology,
                    :technologies,
                    :system_modules,
                    :expected_outcome,
                    :possible_challenges,
                    :future_improvements
                )

                ON CONFLICT (recommendation_id)

                DO UPDATE SET

                    problem_statement =
                        EXCLUDED.problem_statement,

                    objectives =
                        EXCLUDED.objectives,

                    main_features =
                        EXCLUDED.main_features,

                    methodology =
                        EXCLUDED.methodology,

                    technologies =
                        EXCLUDED.technologies,

                    system_modules =
                        EXCLUDED.system_modules,

                    expected_outcome =
                        EXCLUDED.expected_outcome,

                    possible_challenges =
                        EXCLUDED.possible_challenges,

                    future_improvements =
                        EXCLUDED.future_improvements,

                    updated_at =
                        CURRENT_TIMESTAMP;
            """),
            {
                "recommendation_id":
                    recommendation_id,

                "problem_statement":
                    value_to_text(
                        details.get(
                            "problem_statement"
                        )
                    ),

                "objectives":
                    value_to_text(
                        details.get(
                            "objectives"
                        )
                    ),

                "main_features":
                    value_to_text(
                        details.get(
                            "main_features"
                        )
                    ),

                "methodology":
                    value_to_text(
                        details.get(
                            "methodology"
                        )
                    ),

                "technologies":
                    value_to_text(
                        details.get(
                            "technologies"
                        )
                    ),

                "system_modules":
                    value_to_text(
                        details.get(
                            "system_modules"
                        )
                    ),

                "expected_outcome":
                    value_to_text(
                        details.get(
                            "expected_outcome"
                        )
                    ),

                "possible_challenges":
                    value_to_text(
                        details.get(
                            "possible_challenges"
                        )
                    ),

                "future_improvements":
                    value_to_text(
                        details.get(
                            "future_improvements"
                        )
                    ),
            }
        )


# =========================================================
# PROJECT DETAILS VALIDATION
# =========================================================

def project_details_complete(details: dict):

    if not isinstance(details, dict):
        return False

    required_text_fields = [
        "problem_statement",
        "methodology",
        "expected_outcome",
    ]

    required_list_fields = [
        "objectives",
        "main_features",
        "technologies",
        "system_modules",
        "possible_challenges",
        "future_improvements",
    ]

    # -----------------------------------------------------
    # Validate text fields
    # -----------------------------------------------------

    for field in required_text_fields:

        value = details.get(field)

        if (
            value is None
            or not str(value).strip()
        ):
            return False

    # -----------------------------------------------------
    # Validate list fields
    # -----------------------------------------------------

    for field in required_list_fields:

        value = details.get(field)

        if not isinstance(value, list):
            return False

        cleaned_items = [
            str(item).strip()
            for item in value
            if str(item).strip()
        ]

        if len(cleaned_items) == 0:
            return False

    return True


# =========================================================
# GENERATE COMPLETE PROJECT DETAILS
# =========================================================

def generate_project_details(
    recommendation: dict
):

    prompt = f"""
You are a Final Year Project proposal assistant
inside StudySystem AI.

Create COMPLETE and practical project information
for the following recommended project.


PROJECT TITLE

{recommendation["project_title"]}


DOMAIN

{recommendation["domain"]}


DIFFICULTY

{recommendation["difficulty"]}


DESCRIPTION

{recommendation["description"]}


WHY IT MATCHES THE STUDENT

{recommendation["reason"]}


RECOMMENDED TECHNOLOGIES

{recommendation["required_technologies"]}


STUDENT CONTEXT

University:
{recommendation["university_name"]}

Degree:
{recommendation["degree_name"]}

Technical Skills:
{recommendation.get("technical_skills", "")}

Practical Experience:
{recommendation.get("practical_experience", "")}

Interests:
{recommendation.get("interests", "")}

Preferred Technologies:
{recommendation.get("preferred_technologies", "")}

Strengths:
{recommendation.get("strengths", "")}

Career Goals:
{recommendation.get("career_goals", "")}


YOU MUST GENERATE ALL OF THESE SECTIONS

1. Problem Statement

2. Four to six Project Objectives

3. Five to eight Main Features

4. Proposed Methodology

5. Recommended Technologies

6. Four to seven System Modules

7. Expected Outcome

8. Three to five Possible Challenges

9. Three to five Future Improvements


STRICT RULES

Every field MUST contain meaningful content.

Do NOT return empty strings.

Do NOT return empty arrays.

Do NOT omit any field.

Keep the project realistic for an
undergraduate Final Year Project.

Do not make impossible claims.

Objectives must be clear and measurable.

The implementation must be achievable.

Use technologies appropriate for the student's
skills and project.

Return ONLY valid JSON.


OUTPUT FORMAT

{{
  "problem_statement":
    "A complete and meaningful problem statement.",

  "objectives": [
    "Objective 1",
    "Objective 2",
    "Objective 3",
    "Objective 4"
  ],

  "main_features": [
    "Feature 1",
    "Feature 2",
    "Feature 3",
    "Feature 4",
    "Feature 5"
  ],

  "methodology":
    "A complete explanation of the proposed methodology.",

  "technologies": [
    "Technology 1",
    "Technology 2",
    "Technology 3"
  ],

  "system_modules": [
    "Module 1",
    "Module 2",
    "Module 3",
    "Module 4"
  ],

  "expected_outcome":
    "A clear explanation of the expected project outcome.",

  "possible_challenges": [
    "Challenge 1",
    "Challenge 2",
    "Challenge 3"
  ],

  "future_improvements": [
    "Future improvement 1",
    "Future improvement 2",
    "Future improvement 3"
  ]
}}
"""

    # -----------------------------------------------------
    # Retry up to 3 times if Llama returns incomplete JSON
    # -----------------------------------------------------

    max_attempts = 3

    for attempt in range(
        1,
        max_attempts + 1
    ):

        response = chat(
            model="llama3.2",
            messages=[
                {
                    "role": "system",
                    "content": prompt
                },
                {
                    "role": "user",
                    "content": (
                        "Generate the complete detailed "
                        "project plan now. "
                        "All nine sections are mandatory."
                    )
                }
            ],
            format="json",
        )

        try:

            details = json.loads(
                response.message.content
            )

        except Exception:

            details = None

        # -------------------------------------------------
        # Validate result
        # -------------------------------------------------

        if (
            details
            and project_details_complete(
                details
            )
        ):
            return details

        print(
            f"Project details attempt "
            f"{attempt} was incomplete. Retrying..."
        )

    # -----------------------------------------------------
    # Failed after all attempts
    # -----------------------------------------------------

    raise HTTPException(
        status_code=500,
        detail=(
            "AI could not generate a complete "
            "project plan after multiple attempts. "
            "Please try again."
        )
    )


# =========================================================
# GET OR REGENERATE PROJECT DETAILS
# =========================================================

def generate_and_save_project_details(
    recommendation_id: int
):

    # -----------------------------------------------------
    # Check previously saved details
    # -----------------------------------------------------

    existing = get_saved_project_details(
        recommendation_id
    )

    if existing:

        # -------------------------------------------------
        # Convert stored text fields back to lists
        # only for validation
        # -------------------------------------------------

        existing_for_validation = {
            **existing,

            "objectives":
                text_to_list(
                    existing.get(
                        "objectives"
                    )
                ),

            "main_features":
                text_to_list(
                    existing.get(
                        "main_features"
                    )
                ),

            "technologies":
                text_to_list(
                    existing.get(
                        "technologies"
                    )
                ),

            "system_modules":
                text_to_list(
                    existing.get(
                        "system_modules"
                    )
                ),

            "possible_challenges":
                text_to_list(
                    existing.get(
                        "possible_challenges"
                    )
                ),

            "future_improvements":
                text_to_list(
                    existing.get(
                        "future_improvements"
                    )
                ),
        }

        # -------------------------------------------------
        # Existing data is complete -> use it
        # -------------------------------------------------

        if project_details_complete(
            existing_for_validation
        ):
            return existing

        # -------------------------------------------------
        # Existing DB record is incomplete.
        # Delete it so a fresh complete version is created.
        # -------------------------------------------------

        with engine.begin() as connection:

            connection.execute(
                text("""
                    DELETE FROM
                        recommendation_details

                    WHERE recommendation_id =
                        :recommendation_id;
                """),
                {
                    "recommendation_id":
                        recommendation_id
                }
            )

    # -----------------------------------------------------
    # Get recommendation context
    # -----------------------------------------------------

    recommendation = get_recommendation(
        recommendation_id
    )

    # -----------------------------------------------------
    # Generate validated complete details
    # -----------------------------------------------------

    details = generate_project_details(
        recommendation
    )

    # -----------------------------------------------------
    # Save complete result
    # -----------------------------------------------------

    save_project_details(
        recommendation_id,
        details
    )

    # -----------------------------------------------------
    # Return saved result
    # -----------------------------------------------------

    return get_saved_project_details(
        recommendation_id
    )


# =========================================================
# HOME
# =========================================================

@app.get("/")
def root():

    return {
        "message":
            "StudySystem AI Backend is running"
    }


# =========================================================
# DATABASE TEST
# =========================================================

@app.get("/api/test-db")
def test_database():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text(
                    "SELECT current_database();"
                )
            )

            database_name = result.scalar()

        return {
            "status": "success",
            "database": database_name
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# UNIVERSITIES
# =========================================================

@app.get("/api/universities")
def get_universities():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        id,
                        name

                    FROM universities

                    ORDER BY name;
                """)
            )

            return [
                {
                    "id": row.id,
                    "name": row.name
                }
                for row in result
            ]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# DEGREES
# =========================================================

@app.get(
    "/api/universities/{university_id}/degrees"
)
def get_degrees(
    university_id: int
):

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        d.id,
                        d.name

                    FROM degrees d

                    JOIN faculties f
                        ON d.faculty_id = f.id

                    WHERE
                        f.university_id =
                        :university_id

                    ORDER BY d.name;
                """),
                {
                    "university_id":
                        university_id
                }
            )

            return [
                {
                    "id": row.id,
                    "name": row.name
                }
                for row in result
            ]

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# START INTERVIEW
# =========================================================

@app.post("/api/interview/start")
def start_interview(
    request: StartInterviewRequest
):

    try:

        with engine.begin() as connection:

            academic_data = (
                connection.execute(
                    text("""
                        SELECT
                            f.id AS faculty_id,
                            u.name AS university_name,
                            d.name AS degree_name

                        FROM degrees d

                        JOIN faculties f
                            ON d.faculty_id = f.id

                        JOIN universities u
                            ON f.university_id = u.id

                        WHERE
                            d.id = :degree_id

                        AND
                            u.id = :university_id;
                    """),
                    {
                        "degree_id":
                            request.degree_id,

                        "university_id":
                            request.university_id
                    }
                )
                .mappings()
                .first()
            )

            if not academic_data:

                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Invalid university "
                        "and degree combination"
                    )
                )

            faculty_id = (
                academic_data[
                    "faculty_id"
                ]
            )

            user_id = connection.execute(
                text("""
                    INSERT INTO users (
                        university_id,
                        faculty_id,
                        degree_id
                    )

                    VALUES (
                        :university_id,
                        :faculty_id,
                        :degree_id
                    )

                    RETURNING id;
                """),
                {
                    "university_id":
                        request.university_id,

                    "faculty_id":
                        faculty_id,

                    "degree_id":
                        request.degree_id
                }
            ).scalar_one()

            session_id = (
                connection.execute(
                    text("""
                        INSERT INTO interview_sessions (
                            user_id
                        )

                        VALUES (
                            :user_id
                        )

                        RETURNING id;
                    """),
                    {
                        "user_id":
                            user_id
                    }
                )
                .scalar_one()
            )

        return {
            "status": "success",

            "user_id":
                user_id,

            "session_id":
                session_id,

            "university": {
                "id":
                    request.university_id,

                "name":
                    academic_data[
                        "university_name"
                    ]
            },

            "degree": {
                "id":
                    request.degree_id,

                "name":
                    academic_data[
                        "degree_name"
                    ]
            }
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# INITIALIZE / RESUME INTERVIEW
#
# IMPORTANT:
# React StrictMode may call useEffect twice during
# development. PostgreSQL advisory lock prevents
# duplicate first AI questions.
# =========================================================

@app.post(
    "/api/interview/{session_id}/initialize"
)
def initialize_interview(
    session_id: int
):

    try:

        # -------------------------------------------------
        # One initialize operation per session at a time
        # -------------------------------------------------

        with engine.begin() as lock_connection:

            lock_connection.execute(
                text("""
                    SELECT pg_advisory_xact_lock(
                        :session_id
                    );
                """),
                {
                    "session_id":
                        session_id
                }
            )

            # ---------------------------------------------
            # IMPORTANT:
            # Re-check state AFTER obtaining the lock.
            # ---------------------------------------------

            context = get_interview_context(
                session_id
            )

            messages = get_interview_messages(
                session_id
            )

            # ---------------------------------------------
            # Generate question only when needed
            # ---------------------------------------------

            if not context["completed_at"]:

                # New interview
                if not messages:

                    process_next_ai_step(
                        session_id
                    )

                # Previous message was student's answer
                elif (
                    messages[-1]["sender"]
                    == "user"
                ):

                    process_next_ai_step(
                        session_id
                    )

            # ---------------------------------------------
            # Reload latest state
            # ---------------------------------------------

            updated_context = (
                get_interview_context(
                    session_id
                )
            )

            updated_messages = (
                get_interview_messages(
                    session_id
                )
            )

            return {
                "status":
                    "success",

                "interview_complete":
                    bool(
                        updated_context[
                            "completed_at"
                        ]
                    ),

                "messages":
                    updated_messages
            }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# SUBMIT INTERVIEW ANSWER
# =========================================================

@app.post(
    "/api/interview/{session_id}/answer"
)
def submit_interview_answer(
    session_id: int,
    request: InterviewAnswerRequest
):

    answer = request.answer.strip()

    if not answer:

        raise HTTPException(
            status_code=400,
            detail="Answer cannot be empty"
        )

    try:

        context = get_interview_context(
            session_id
        )

        if context["completed_at"]:

            raise HTTPException(
                status_code=400,
                detail=(
                    "This interview has "
                    "already been completed"
                )
            )

        messages = get_interview_messages(
            session_id
        )

        if not messages:

            raise HTTPException(
                status_code=400,
                detail=(
                    "Interview has not "
                    "been initialized"
                )
            )

        if (
            messages[-1]["sender"]
            != "assistant"
        ):

            raise HTTPException(
                status_code=400,
                detail=(
                    "Please wait for "
                    "the next AI question"
                )
            )

        # ---------------------------------------------
        # Save student's answer
        # ---------------------------------------------

        save_message(
            session_id,
            "user",
            answer
        )

        # ---------------------------------------------
        # Generate adaptive next question
        # or finish interview
        # ---------------------------------------------

        process_next_ai_step(
            session_id
        )

        updated_context = (
            get_interview_context(
                session_id
            )
        )

        updated_messages = (
            get_interview_messages(
                session_id
            )
        )

        return {
            "status":
                "success",

            "interview_complete":
                bool(
                    updated_context[
                        "completed_at"
                    ]
                ),

            "messages":
                updated_messages
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# GET / GENERATE RECOMMENDATIONS
# =========================================================

@app.get(
    "/api/interview/{session_id}/recommendations"
)
def get_recommendations(
    session_id: int
):

    try:

        recommendations = (
            generate_and_save_recommendations(
                session_id
            )
        )

        return {
            "status":
                "success",

            "recommendations":
                recommendations
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# GET / GENERATE FULL PROJECT DETAILS
# =========================================================

@app.get(
    "/api/recommendations/{recommendation_id}/details"
)
def get_project_details(
    recommendation_id: int
):

    try:

        details = (
            generate_and_save_project_details(
                recommendation_id
            )
        )

        return {
            "status":
                "success",

            "details": {
                **details,

                "objectives":
                    text_to_list(
                        details.get(
                            "objectives"
                        )
                    ),

                "main_features":
                    text_to_list(
                        details.get(
                            "main_features"
                        )
                    ),

                "technologies":
                    text_to_list(
                        details.get(
                            "technologies"
                        )
                    ),

                "system_modules":
                    text_to_list(
                        details.get(
                            "system_modules"
                        )
                    ),

                "possible_challenges":
                    text_to_list(
                        details.get(
                            "possible_challenges"
                        )
                    ),

                "future_improvements":
                    text_to_list(
                        details.get(
                            "future_improvements"
                        )
                    ),
            }
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# RESET INTERVIEW
# =========================================================

@app.delete(
    "/api/interview/{session_id}/reset"
)
def reset_interview(
    session_id: int
):

    try:

        get_interview_context(
            session_id
        )

        with engine.begin() as connection:

            # recommendation_details are automatically
            # deleted because recommendation_id uses
            # ON DELETE CASCADE.

            connection.execute(
                text("""
                    DELETE FROM
                        project_recommendations

                    WHERE session_id =
                        :session_id;
                """),
                {
                    "session_id":
                        session_id
                }
            )

            connection.execute(
                text("""
                    DELETE FROM
                        interview_messages

                    WHERE session_id =
                        :session_id;
                """),
                {
                    "session_id":
                        session_id
                }
            )

            connection.execute(
                text("""
                    DELETE FROM
                        interview_profiles

                    WHERE session_id =
                        :session_id;
                """),
                {
                    "session_id":
                        session_id
                }
            )

            connection.execute(
                text("""
                    UPDATE interview_sessions

                    SET completed_at = NULL

                    WHERE id =
                        :session_id;
                """),
                {
                    "session_id":
                        session_id
                }
            )

        return {
            "status":
                "success"
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =========================================================
# GENERAL AI CHAT
# =========================================================

@app.post("/api/chat")
def chat_with_ai(
    request: ChatRequest
):

    try:

        response = chat(
            model="llama3.2",
            messages=[
                {
                    "role": "user",
                    "content":
                        request.message
                }
            ]
        )

        return {
            "response":
                response.message.content
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )