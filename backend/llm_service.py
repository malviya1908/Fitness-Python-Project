# llm_service.py
# This file handles all communication with the Gemini LLM (Google's AI model).
# We send user details to Gemini and ask it to return a structured JSON response.
# That JSON is then validated using our Pydantic models from models.py.

import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from backend.models import DietPlan

# Load environment variables from the .env file
# This reads GOOGLE_API_KEY from .env so we don't hardcode it in the code
load_dotenv()


def configure_gemini():
    """
    Sets up the Gemini API using the API key from the .env file.
    This must be called before making any LLM requests.
    """
    api_key = os.getenv("GOOGLE_API_KEY")  # Read key from .env file

    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found. Please add it to your .env file.")

    genai.configure(api_key=api_key)  # Configure Gemini with the key


def get_diet_and_exercise_plan(
    age: int,
    gender: str,
    weight_kg: float,
    height_cm: float,
    bmi: float,
    bmi_category: str,
    goal: str
) -> DietPlan:
    """
    Calls Gemini LLM with the user's health details and asks for:
    - A full day meal plan (structured JSON)
    - An exercise plan based on the user's goal
    - One health tip

    The LLM is instructed to return ONLY valid JSON matching our DietPlan structure.

    Args:
        age: User's age in years
        gender: "Male" or "Female"
        weight_kg: Weight in kilograms
        height_cm: Height in centimeters
        bmi: Calculated BMI value
        bmi_category: e.g., "Normal Weight", "Overweight"
        goal: User's fitness goal e.g., "Weight Loss", "Muscle Gain", "Maintain Weight"

    Returns:
        A validated DietPlan object (Pydantic model)
    """

    # Set up Gemini before making the call
    configure_gemini()

    # Initialize the Gemini model — using gemini-1.5-flash (fast and free tier friendly)
    model = genai.GenerativeModel("gemini-2.5-flash")

    # ---------------------------
    # BUILD THE PROMPT
    # ---------------------------
    # We tell the LLM exactly what we need and in what format.
    # By being very specific in the prompt, we get structured, usable output.
    prompt = f"""
You are a certified nutritionist and fitness coach.

A user has provided the following details:
- Age: {age} years
- Gender: {gender}
- Weight: {weight_kg} kg
- Height: {height_cm} cm
- BMI: {bmi} ({bmi_category})
- Goal: {goal}

Your task is to create a personalized one-day diet plan and exercise plan for this person.

Return ONLY a valid JSON object. Do NOT include any explanation, markdown, or extra text.
The JSON must strictly follow this structure:

{{
  "meals": [
    {{
      "meal_type": "Breakfast",
      "items": [
        {{
          "name": "Food name",
          "quantity": "Amount with unit",
          "calories": 0.0,
          "protein": 0.0,
          "carbs": 0.0,
          "fats": 0.0
        }}
      ]
    }},
    {{
      "meal_type": "Lunch",
      "items": [...]
    }},
    {{
      "meal_type": "Dinner",
      "items": [...]
    }},
    {{
      "meal_type": "Snack",
      "items": [...]
    }}
  ],
  "exercises": [
    {{
      "name": "Exercise name",
      "duration": "e.g. 15 mins",
      "sets_reps": "e.g. 3 sets of 12 reps or N/A",
      "benefit": "Why this helps the user's goal"
    }}
  ],
  "tip": "One practical health or motivation tip for this user"
}}

Make sure:
- Meals are practical and healthy for the user's goal
- Include 3-5 food items per meal
- Include 4-6 exercises suited to the goal: {goal}
- All nutritional values are realistic numbers (not zero)
- Respond ONLY with the JSON, nothing else
"""

    # ---------------------------
    # CALL THE LLM
    # ---------------------------
    response = model.generate_content(prompt)

    # Extract the raw text response from Gemini
    raw_text = response.text.strip()

    # Sometimes Gemini wraps JSON in markdown code blocks like ```json ... ```
    # We need to strip those out before parsing
    if raw_text.startswith("```"):
        # Remove the first line (```json) and last line (```)
        raw_text = "\n".join(raw_text.split("\n")[1:-1])

    # ---------------------------
    # PARSE AND VALIDATE JSON
    # ---------------------------
    # Convert the raw JSON string into a Python dictionary
    data = json.loads(raw_text)

    # Validate the dictionary against our Pydantic DietPlan model
    # If any field is missing or wrong type, Pydantic will raise an error
    diet_plan = DietPlan(**data)

    return diet_plan