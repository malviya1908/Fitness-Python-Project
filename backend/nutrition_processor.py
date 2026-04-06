# nutrition_processor.py
# This file uses Pandas to process the meal data returned by the LLM.
# Pandas is a Python library used for working with data in table (DataFrame) format.
# Here we convert meal JSON into DataFrames and calculate nutrition totals and summaries.

import pandas as pd
from backend.models import DietPlan


def build_meals_dataframe(diet_plan: DietPlan) -> pd.DataFrame:
    """
    Converts all meal items from the DietPlan into a single flat Pandas DataFrame.
    This makes it easy to display as a table and do calculations on it.

    Example output DataFrame:
    | Meal      | Food Item | Quantity | Calories | Protein | Carbs | Fats |
    |-----------|-----------|----------|----------|---------|-------|------|
    | Breakfast | Oats      | 1 cup    | 150      | 5       | 27    | 3    |

    Args:
        diet_plan: The validated DietPlan Pydantic object

    Returns:
        A Pandas DataFrame with all food items across all meals
    """

    rows = []  # We'll collect each food item as a dictionary (row)

    # Loop through each meal (Breakfast, Lunch, Dinner, Snack)
    for meal in diet_plan.meals:
        # Loop through each food item in the meal
        for item in meal.items:
            # Create a flat dictionary for this food item
            rows.append({
                "Meal": meal.meal_type,
                "Food Item": item.name,
                "Quantity": item.quantity,
                "Calories": item.calories,
                "Protein (g)": item.protein,
                "Carbs (g)": item.carbs,
                "Fats (g)": item.fats
            })

    # Convert list of dictionaries into a Pandas DataFrame
    df = pd.DataFrame(rows)

    return df


def get_meal_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Groups the full meals DataFrame by meal type and calculates
    total nutrition values for each meal using Pandas groupby.

    This shows: "How many total calories/protein/carbs/fats in Breakfast?"

    Args:
        df: The full meals DataFrame from build_meals_dataframe()

    Returns:
        A summarized DataFrame grouped by Meal type
    """

    # groupby("Meal") groups all rows with same meal type together
    # .sum() adds up all numeric columns (Calories, Protein, Carbs, Fats) per group
    # numeric_only=True tells Pandas to only sum number columns, ignore text columns
    summary = df.groupby("Meal")[["Calories", "Protein (g)", "Carbs (g)", "Fats (g)"]].sum(numeric_only=True)

    # Round all values to 1 decimal place for clean display
    summary = summary.round(1)

    # Reset index so "Meal" becomes a regular column again (not the index)
    summary = summary.reset_index()

    return summary


def get_total_nutrition(df: pd.DataFrame) -> dict:
    """
    Calculates the total nutrition for the entire day across all meals.

    Args:
        df: The full meals DataFrame

    Returns:
        A dictionary with total calories, protein, carbs, and fats for the day
    """

    # .sum() on the full DataFrame adds up all values in each column
    totals = {
        "Total Calories": round(df["Calories"].sum(), 1),
        "Total Protein (g)": round(df["Protein (g)"].sum(), 1),
        "Total Carbs (g)": round(df["Carbs (g)"].sum(), 1),
        "Total Fats (g)": round(df["Fats (g)"].sum(), 1)
    }

    return totals


def get_macro_percentages(totals: dict) -> dict:
    """
    Calculates what percentage of total calories come from each macronutrient.
    - 1g Protein = 4 calories
    - 1g Carbs   = 4 calories
    - 1g Fats    = 9 calories

    This is useful for showing a pie chart of macro distribution.

    Args:
        totals: Dictionary from get_total_nutrition()

    Returns:
        Dictionary with percentage of calories from Protein, Carbs, Fats
    """

    # Calculate calories contributed by each macro
    protein_cal = totals["Total Protein (g)"] * 4
    carbs_cal = totals["Total Carbs (g)"] * 4
    fats_cal = totals["Total Fats (g)"] * 9

    total_macro_cal = protein_cal + carbs_cal + fats_cal

    # Avoid division by zero (just in case)
    if total_macro_cal == 0:
        return {"Protein": 0, "Carbs": 0, "Fats": 0}

    # Calculate percentage for each macro
    return {
        "Protein": round((protein_cal / total_macro_cal) * 100, 1),
        "Carbs": round((carbs_cal / total_macro_cal) * 100, 1),
        "Fats": round((fats_cal / total_macro_cal) * 100, 1)
    }


def build_exercises_dataframe(diet_plan: DietPlan) -> pd.DataFrame:
    """
    Converts the exercises list from the DietPlan into a Pandas DataFrame.
    Used to display exercise recommendations as a clean table in Streamlit.

    Args:
        diet_plan: The validated DietPlan Pydantic object

    Returns:
        A Pandas DataFrame of exercises
    """

    rows = []

    # Loop through each exercise and create a dictionary row
    for exercise in diet_plan.exercises:
        rows.append({
            "Exercise": exercise.name,
            "Duration": exercise.duration,
            "Sets / Reps": exercise.sets_reps,
            "Benefit": exercise.benefit
        })

    # Convert to DataFrame
    df = pd.DataFrame(rows)

    return df