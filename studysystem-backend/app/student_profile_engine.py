import json
import requests


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2"


def extract_student_profile(interview_history):
    """
    Uses Llama 3.2 only to understand the student's
    natural-language interview answers and convert them
    into structured information.

    It does NOT recommend project topics.
    """

    conversation = "\n".join(
        f"{item['role'].upper()}: {item['content']}"
        for item in interview_history
    )

    system_prompt = """
You are the profile extraction component of an
AI-Based Final Year Project Topic Recommendation System.

Your ONLY task is to analyse a student's interview
answers and extract structured information.

Do NOT recommend project topics.
Do NOT invent information.
If something is not mentioned, return unknown or an
empty list.

Return ONLY valid JSON using exactly this structure:

{
  "interests": [],
  "skills": [
    {
      "name": "",
      "level": "beginner|intermediate|advanced|unknown"
    }
  ],
  "technologies": [],
  "experience_level": "none|beginner|intermediate|advanced|unknown",
  "preferred_domains": [],
  "career_goals": [],
  "project_preferences": []
}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": conversation
                }
            ],
            "format": "json",
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()

    result = response.json()
    content = result["message"]["content"]

    profile = json.loads(content)

    # Safe defaults
    profile.setdefault("interests", [])
    profile.setdefault("skills", [])
    profile.setdefault("technologies", [])
    profile.setdefault("experience_level", "unknown")
    profile.setdefault("preferred_domains", [])
    profile.setdefault("career_goals", [])
    profile.setdefault("project_preferences", [])

    return profile