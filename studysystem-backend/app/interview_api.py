import os
import uuid
import requests
import psycopg2

from typing import Optional

from dotenv import load_dotenv

from fastapi import (
    APIRouter,
    HTTPException
)

from pydantic import BaseModel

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
# CONFIG
# =====================================================

load_dotenv()

router = APIRouter(
    prefix="/api/interview",
    tags=["AI Interview"]
)

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2"


# =====================================================
# TEMPORARY INTERVIEW SESSION STORAGE
#
# This is only for the first API integration.
# After we confirm the React flow works,
# we will save sessions/messages in PostgreSQL.
# =====================================================

INTERVIEW_SESSIONS = {}


# =====================================================
# REQUEST MODELS
# =====================================================

class StartInterviewRequest(BaseModel):
    degree_id: int
    gpa: Optional[float] = None


class InterviewResponseRequest(BaseModel):
    session_id: str
    message: str


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_connection():

    database_url = os.getenv(
        "DATABASE_URL"
    )

    if database_url:

        return psycopg2.connect(
            database_url
        )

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
# GET DEGREE INFORMATION
# =====================================================

def get_degree_context(
    connection,
    degree_id
):

    cursor = connection.cursor()

    try:

        query = """
            SELECT
                u.name AS university,
                f.name AS faculty,
                d.name AS degree

            FROM degrees d

            JOIN faculties f
                ON d.faculty_id = f.id

            JOIN universities u
                ON f.university_id = u.id

            WHERE d.id = %s;
        """

        cursor.execute(
            query,
            (degree_id,)
        )

        row = cursor.fetchone()

        if not row:

            raise ValueError(
                f"Degree ID {degree_id} "
                f"was not found."
            )

        return {
            "university": row[0],
            "faculty": row[1],
            "degree": row[2]
        }

    finally:

        cursor.close()


# =====================================================
# OLLAMA
# =====================================================

def call_llama(messages):

    try:

        response = requests.post(

            OLLAMA_URL,

            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False
            },

            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        return (
            data["message"]["content"]
            .strip()
        )

    except requests.RequestException as error:

        raise HTTPException(
            status_code=503,
            detail=(
                "Unable to communicate "
                "with Llama 3.2 through Ollama. "
                f"{str(error)}"
            )
        )


# =====================================================
# INTERVIEW SYSTEM PROMPT
# =====================================================

def build_interview_prompt(
    academic_context
):

    return f"""
You are StudySystem AI.

You are the intelligent interview component of an
AI-Based Final Year Project Topic Recommendation System.

Student Academic Context:

University:
{academic_context["university"]}

Faculty / School:
{academic_context["faculty"]}

Degree:
{academic_context["degree"]}

Your responsibility is to understand the student well
enough for a separate AI decision engine to recommend
suitable final-year project areas.

You must discover information about:

- Technical interests
- Programming skills
- Technologies known
- Practical project experience
- Preferred project domains
- Career goals
- Strengths
- Type of problems the student enjoys solving
- Project preferences

STRICT RULES:

1. Ask ONLY ONE question at a time.

2. Keep each question short and easy to understand.

3. Use previous answers to decide the next question.

4. Do not repeat information already provided.

5. Do not recommend project topics.

6. Do not calculate suitability percentages.

7. Do not behave like a general chatbot.

8. Keep the conversation focused on understanding
   the student for final-year project recommendation.

9. Ask natural conversational questions.

10. The recommendation decision will be performed
    by another reasoning engine after the interview.
"""


# =====================================================
# GENERATE NEXT QUESTION
# =====================================================

def generate_next_question(
    academic_context,
    history
):

    messages = [
        {
            "role": "system",
            "content":
                build_interview_prompt(
                    academic_context
                )
        }
    ]

    messages.extend(history)

    messages.append({
        "role": "user",
        "content":
            "Based on the interview so far, "
            "ask the ONE most useful next question. "
            "Do not explain anything else."
    })

    return call_llama(messages)


# =====================================================
# START INTERVIEW
# =====================================================

@router.post("/start")
def start_interview(
    request: StartInterviewRequest
):

    connection = None

    try:

        connection = get_connection()

        academic_context = (
            get_degree_context(
                connection,
                request.degree_id
            )
        )

        session_id = str(
            uuid.uuid4()
        )


        # ---------------------------------------------
        # Ask first question
        # ---------------------------------------------

        first_question = call_llama([

            {
                "role": "system",
                "content":
                    build_interview_prompt(
                        academic_context
                    )
            },

            {
                "role": "user",
                "content":
                    "Start the interview now. "
                    "Ask only the first question."
            }

        ])


        # ---------------------------------------------
        # Store session
        # ---------------------------------------------

        INTERVIEW_SESSIONS[
            session_id
        ] = {

            "degree_id":
                request.degree_id,

            "gpa":
                request.gpa,

            "academic_context":
                academic_context,

            "answers_count":
                0,

            "history": [

                {
                    "role":
                        "assistant",

                    "content":
                        first_question
                }

            ]
        }


        return {

            "session_id":
                session_id,

            "completed":
                False,

            "academic_context":
                academic_context,

            "message":
                first_question
        }


    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


    finally:

        if connection:

            connection.close()


# =====================================================
# RESPOND TO INTERVIEW
# =====================================================

@router.post("/respond")
def respond_to_interview(
    request: InterviewResponseRequest
):

    # ---------------------------------------------
    # Find session
    # ---------------------------------------------

    session = (
        INTERVIEW_SESSIONS.get(
            request.session_id
        )
    )

    if not session:

        raise HTTPException(
            status_code=404,
            detail="Interview session not found."
        )


    if not request.message.strip():

        raise HTTPException(
            status_code=400,
            detail="Answer cannot be empty."
        )


    # ---------------------------------------------
    # Save student's answer
    # ---------------------------------------------

    session["history"].append({

        "role":
            "user",

        "content":
            request.message.strip()
    })


    session["answers_count"] += 1


    # =================================================
    # CONTINUE INTERVIEW
    #
    # We collect 6 meaningful student answers
    # before running the decision engine.
    # =================================================

    if session["answers_count"] < 6:

        next_question = (
            generate_next_question(

                session[
                    "academic_context"
                ],

                session[
                    "history"
                ]
            )
        )


        session["history"].append({

            "role":
                "assistant",

            "content":
                next_question
        })


        return {

            "session_id":
                request.session_id,

            "completed":
                False,

            "question_number":
                session[
                    "answers_count"
                ] + 1,

            "message":
                next_question
        }


    # =================================================
    # INTERVIEW COMPLETE
    # =================================================

    connection = None

    try:

        # ---------------------------------------------
        # STEP 1
        # Llama extracts structured profile
        # ---------------------------------------------

        profile = (
            extract_student_profile(
                session["history"]
            )
        )


        # ---------------------------------------------
        # STEP 2
        # PostgreSQL degree relevance
        # ---------------------------------------------

        connection = get_connection()

        degree_weights = (
            get_degree_domain_weights(

                connection,

                session[
                    "degree_id"
                ]
            )
        )


        # ---------------------------------------------
        # STEP 3
        # Run our intelligent decision engine
        # ---------------------------------------------

        ranked_results = (
            run_recommendation_pipeline(

                profile,

                degree_weights
            )
        )


        # ---------------------------------------------
        # STEP 4
        # Get top 5
        # ---------------------------------------------

        top_5 = (
            ranked_results[:5]
        )


        # ---------------------------------------------
        # Mark session completed
        # ---------------------------------------------

        session[
            "completed"
        ] = True

        session[
            "student_profile"
        ] = profile

        session[
            "results"
        ] = top_5


        return {

            "session_id":
                request.session_id,

            "completed":
                True,

            "student_profile":
                profile,

            "recommendations":
                top_5
        }


    finally:

        if connection:

            connection.close()