# bmi.py
# This file handles all BMI related calculations.
# BMI = Body Mass Index — a simple number calculated from height and weight
# that tells us if a person is underweight, normal, overweight, or obese.

def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """
    Calculate BMI using the standard formula:
    BMI = weight (kg) / height (m)^2

    Args:
        weight_kg: Weight in kilograms
        height_cm: Height in centimeters

    Returns:
        BMI as a float rounded to 2 decimal places
    """
    # Convert height from centimeters to meters
    height_m = height_cm / 100

    # Apply the BMI formula
    bmi = weight_kg / (height_m ** 2)

    # Round to 2 decimal places for clean display
    return round(bmi, 2)


def get_bmi_category(bmi: float) -> str:
    """
    Returns the BMI category based on standard WHO classification.

    Args:
        bmi: The calculated BMI value

    Returns:
        A string describing the BMI category
    """
    if bmi < 18.5:
        return "Underweight"
    elif 18.5 <= bmi < 24.9:
        return "Normal Weight"
    elif 25 <= bmi < 29.9:
        return "Overweight"
    else:
        return "Obese"


def get_bmi_color(category: str) -> str:
    """
    Returns a color code for each BMI category.
    Used in Streamlit to visually highlight the BMI result.

    Args:
        category: BMI category string

    Returns:
        A color string (used in Streamlit markdown)
    """
    color_map = {
        "Underweight": "🔵",   # Blue — needs to gain weight
        "Normal Weight": "🟢", # Green — healthy
        "Overweight": "🟡",    # Yellow — caution
        "Obese": "🔴"          # Red — high risk
    }
    # Return the emoji for the given category, default to white circle
    return color_map.get(category, "⚪")