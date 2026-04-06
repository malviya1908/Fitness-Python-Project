# models.py
# This file defines the "shape" of data we expect from the LLM.
# Pydantic models act like strict blueprints — if LLM gives wrong data, it will throw an error.
# Think of it like a form with required fields — every field must be filled correctly.

from pydantic import BaseModel
from typing import List


# -----------------------
# MEAL MODELS
# -----------------------

class MealItem(BaseModel):
    """
    Represents a single food item in a meal.
    Example: { "name": "Oats", "quantity": "1 cup", "calories": 150, "protein": 5, "carbs": 27, "fats": 3 }
    """
    name: str          # Name of the food item
    quantity: str      # How much (e.g., "1 cup", "200g")
    calories: float    # Calories in that quantity
    protein: float     # Protein in grams
    carbs: float       # Carbohydrates in grams
    fats: float        # Fats in grams


class Meal(BaseModel):
    """
    Represents one full meal (e.g., Breakfast).
    Contains a meal type label and a list of food items.
    """
    meal_type: str           # e.g., "Breakfast", "Lunch", "Dinner", "Snack"
    items: List[MealItem]    # List of food items in this meal


# -----------------------
# EXERCISE MODELS
# -----------------------

class Exercise(BaseModel):
    """
    Represents a single exercise recommendation.
    Example: { "name": "Jumping Jacks", "duration": "10 mins", "sets_reps": "3 sets", "benefit": "Burns fat" }
    """
    name: str          # Exercise name
    duration: str      # How long (e.g., "15 mins")
    sets_reps: str     # Sets/reps info (e.g., "3 sets of 12 reps" or "N/A" for cardio)
    benefit: str       # Why this exercise is good for the user's goal


# -----------------------
# FULL LLM RESPONSE MODEL
# -----------------------

class DietPlan(BaseModel):
    """
    The complete structured response we expect from the LLM.
    It contains:
    - A list of meals for the day
    - A list of exercises based on the user's goal
    - A short tip from the LLM
    """
    meals: List[Meal]            # All meals of the day
    exercises: List[Exercise]    # Recommended exercises
    tip: str                     # One motivational or health tip from LLM