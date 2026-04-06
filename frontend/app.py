# app.py (frontend/app.py)
# This is the MAIN FILE that runs the Streamlit app.
# Streamlit is a Python library that lets us build web UIs using only Python.
# Run this file with: streamlit run frontend/app.py

import sys
import os

# Fix import path — tells Python to look in the root project folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


import streamlit as st
import plotly.express as px   # Plotly is used for beautiful interactive charts
import pandas as pd

# Import our backend modules (direct Python imports — no API server needed)
from backend.bmi import calculate_bmi, get_bmi_category, get_bmi_color
from backend.llm_service import get_diet_and_exercise_plan
from backend.nutrition_processor import (
    build_meals_dataframe,
    get_meal_summary,
    get_total_nutrition,
    get_macro_percentages,
    build_exercises_dataframe
)

# ---------------------------
# PAGE CONFIGURATION
# ---------------------------
# st.set_page_config must be the FIRST Streamlit command in the file
st.set_page_config(
    page_title="BMI + Diet Suggester",   # Browser tab title
    page_icon="🥗",                       # Browser tab icon
    layout="wide"                         # Use full width of the screen
)

# ---------------------------
# CUSTOM CSS STYLING
# ---------------------------
# We inject custom CSS to make the app look more polished
st.markdown("""
    <style>
        /* Main background and font */
        .main {
            background-color: #f9fafb;
        }

        /* Style for metric cards (BMI display) */
        .metric-card {
            background: white;
            border-radius: 16px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 2px 12px rgba(0,0,0,0.08);
            margin-bottom: 16px;
        }

        /* Section headers */
        .section-header {
            font-size: 22px;
            font-weight: 700;
            color: #1a1a2e;
            margin-top: 30px;
            margin-bottom: 10px;
            border-left: 5px solid #4CAF50;
            padding-left: 12px;
        }

        /* Tip box styling */
        .tip-box {
            background: linear-gradient(135deg, #e8f5e9, #f1f8e9);
            border-left: 5px solid #4CAF50;
            padding: 16px 20px;
            border-radius: 12px;
            font-size: 16px;
            color: #2e7d32;
            margin-top: 10px;
        }

        /* Exercise card styling */
        .exercise-card {
            background: white;
            border-radius: 14px;
            padding: 16px 20px;
            margin-bottom: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.06);
            border-left: 5px solid #2196F3;
        }

        .exercise-name {
            font-size: 18px;
            font-weight: 700;
            color: #1565C0;
        }

        .exercise-detail {
            font-size: 14px;
            color: #555;
            margin-top: 4px;
        }

        /* Meal section card */
        .meal-card {
            background: white;
            border-radius: 14px;
            padding: 16px 20px;
            margin-bottom: 16px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        }

        /* Stramlit default button override */
        .stButton>button {
            background-color: #4CAF50;
            color: white;
            border-radius: 10px;
            height: 3em;
            width: 100%;
            font-size: 16px;
            font-weight: 600;
            border: none;
            margin-top: 10px;
        }

        .stButton>button:hover {
            background-color: #388E3C;
        }
    </style>
""", unsafe_allow_html=True)


# ---------------------------
# APP TITLE & INTRO
# ---------------------------
st.markdown("# 🥗 BMI + Personalized Diet & Exercise Planner")
st.markdown("#### Powered by Google Gemini AI + Pandas")
st.markdown("---")


# ---------------------------
# SIDEBAR — USER INPUT FORM
# ---------------------------
# st.sidebar puts the form on the left side panel
with st.sidebar:
    st.markdown("## 📋 Your Details")
    st.markdown("Fill in your information below:")

    # Input fields for user data
    name = st.text_input("Your Name", placeholder="e.g. Priya Sharma")
    age = st.number_input("Age (years)", min_value=10, max_value=100, value=25)
    gender = st.selectbox("Gender", ["Female", "Male", "Other"])
    weight = st.number_input("Weight (kg)", min_value=20.0, max_value=300.0, value=60.0, step=0.5)
    height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=160.0, step=0.5)

    # Goal selection — this affects what Gemini recommends
    goal = st.selectbox(
        "Your Fitness Goal",
        ["Weight Loss", "Muscle Gain", "Maintain Weight", "Improve Stamina", "General Health"]
    )

    st.markdown("---")

    # The main button to trigger everything
    generate_btn = st.button("🚀 Generate My Plan")


# ---------------------------
# MAIN LOGIC — RUNS ON BUTTON CLICK
# ---------------------------
if generate_btn:

    # Basic validation — make sure name is entered
    if not name.strip():
        st.warning("⚠️ Please enter your name before generating the plan.")
        st.stop()  # Stop execution here

    # Show a loading spinner while we call the LLM (takes a few seconds)
    with st.spinner("🤖 Gemini AI is creating your personalized plan... Please wait!"):

        # ---- STEP 1: Calculate BMI ----
        bmi = calculate_bmi(weight, height)
        bmi_category = get_bmi_category(bmi)
        bmi_emoji = get_bmi_color(bmi_category)

        # ---- STEP 2: Call LLM to get diet + exercise plan ----
        try:
            diet_plan = get_diet_and_exercise_plan(
                age=age,
                gender=gender,
                weight_kg=weight,
                height_cm=height,
                bmi=bmi,
                bmi_category=bmi_category,
                goal=goal
            )
        except Exception as e:
            # If Gemini API fails, show a friendly error message
            st.error(f"❌ Error getting plan from AI: {str(e)}")
            st.stop()

        # ---- STEP 3: Process with Pandas ----
        meals_df = build_meals_dataframe(diet_plan)           # All meals as DataFrame
        meal_summary_df = get_meal_summary(meals_df)           # Totals per meal
        daily_totals = get_total_nutrition(meals_df)           # Full day totals
        macro_pct = get_macro_percentages(daily_totals)        # Macro % for pie chart
        exercises_df = build_exercises_dataframe(diet_plan)    # Exercises DataFrame


    # ---------------------------
    # DISPLAY: GREETING & BMI RESULT
    # ---------------------------
    st.markdown(f"## 👋 Hello, {name}!")
    st.markdown(f"Here's your personalized plan for goal: **{goal}**")
    st.markdown("---")

    st.markdown('<div class="section-header">📊 Your BMI Result</div>', unsafe_allow_html=True)

    # Show BMI in 3 columns for clean layout
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h2>{bmi_emoji}</h2>
            <h3>BMI Score</h3>
            <h1 style="color:#1a1a2e">{bmi}</h1>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h2>📌</h2>
            <h3>Category</h3>
            <h1 style="color:#4CAF50; font-size:22px">{bmi_category}</h1>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h2>🎯</h2>
            <h3>Your Goal</h3>
            <h1 style="color:#2196F3; font-size:22px">{goal}</h1>
        </div>
        """, unsafe_allow_html=True)


    # ---------------------------
    # DISPLAY: DAILY NUTRITION TOTALS
    # ---------------------------
    st.markdown('<div class="section-header">🍽️ Daily Nutrition Summary</div>', unsafe_allow_html=True)

    # Show 4 metrics in a row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🔥 Total Calories", f"{daily_totals['Total Calories']} kcal")
    m2.metric("💪 Protein", f"{daily_totals['Total Protein (g)']} g")
    m3.metric("🌾 Carbs", f"{daily_totals['Total Carbs (g)']} g")
    m4.metric("🧈 Fats", f"{daily_totals['Total Fats (g)']} g")


    # ---------------------------
    # DISPLAY: CHARTS — MACROS PIE + CALORIES PER MEAL
    # ---------------------------
    st.markdown('<div class="section-header">📈 Nutrition Charts</div>', unsafe_allow_html=True)

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        # Pie chart showing macronutrient distribution (Protein vs Carbs vs Fats)
        pie_data = pd.DataFrame({
            "Macro": ["Protein", "Carbs", "Fats"],
            "Percentage": [macro_pct["Protein"], macro_pct["Carbs"], macro_pct["Fats"]]
        })
        fig_pie = px.pie(
            pie_data,
            values="Percentage",
            names="Macro",
            title="Macronutrient Distribution",
            color_discrete_sequence=["#4CAF50", "#2196F3", "#FF9800"],
            hole=0.4  # Makes it a donut chart — looks nicer
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with chart_col2:
        # Bar chart showing calories per meal
        fig_bar = px.bar(
            meal_summary_df,
            x="Meal",
            y="Calories",
            title="Calories Per Meal",
            color="Meal",
            color_discrete_sequence=["#4CAF50", "#2196F3", "#FF9800", "#9C27B0"],
            text="Calories"  # Show value on top of each bar
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)


    # ---------------------------
    # DISPLAY: FULL MEAL PLAN TABLE (Pandas DataFrame)
    # ---------------------------
    st.markdown('<div class="section-header">🥘 Your Full Day Meal Plan</div>', unsafe_allow_html=True)

    # Get unique meal types (Breakfast, Lunch, Dinner, Snack)
    meal_types = meals_df["Meal"].unique()

    # Loop through each meal type and show a separate section
    for meal_type in meal_types:
        # Use an expander — user can click to expand/collapse each meal
        with st.expander(f"🍴 {meal_type}", expanded=True):
            # Filter rows only for this meal type using Pandas boolean indexing
            meal_data = meals_df[meals_df["Meal"] == meal_type].drop(columns=["Meal"])

            # Display as a styled table (hide the index column)
            st.dataframe(
                meal_data,
                use_container_width=True,
                hide_index=True
            )

            # Show meal total at the bottom
            meal_cal = meal_data["Calories"].sum()
            st.caption(f"Total for {meal_type}: **{round(meal_cal, 1)} kcal**")


    # ---------------------------
    # DISPLAY: MEAL SUMMARY TABLE (Pandas groupby result)
    # ---------------------------
    st.markdown('<div class="section-header">📋 Meal-wise Nutrition Summary (Pandas Groupby)</div>', unsafe_allow_html=True)
    st.markdown("This table is generated using **Pandas groupby** — summing nutrients per meal type.")

    st.dataframe(
        meal_summary_df,
        use_container_width=True,
        hide_index=True
    )


    # ---------------------------
    # DISPLAY: EXERCISE PLAN
    # ---------------------------
    st.markdown('<div class="section-header">🏋️ Your Exercise Plan</div>', unsafe_allow_html=True)
    st.markdown(f"Exercises tailored for your goal: **{goal}**")

    # Display each exercise as a styled card
    for _, row in exercises_df.iterrows():
        st.markdown(f"""
        <div class="exercise-card">
            <div class="exercise-name">🏃 {row['Exercise']}</div>
            <div class="exercise-detail">⏱️ Duration: <strong>{row['Duration']}</strong> &nbsp;|&nbsp; 🔁 {row['Sets / Reps']}</div>
            <div class="exercise-detail" style="margin-top:6px">✅ <em>{row['Benefit']}</em></div>
        </div>
        """, unsafe_allow_html=True)

    # Also show exercises as a table (for the Pandas usage requirement)
    with st.expander("📊 View Exercise Data as Table"):
        st.dataframe(exercises_df, use_container_width=True, hide_index=True)


    # ---------------------------
    # DISPLAY: AI TIP
    # ---------------------------
    st.markdown('<div class="section-header">💡 AI Health Tip</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="tip-box">
        💬 {diet_plan.tip}
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.success("✅ Plan generated successfully! Stay consistent and you'll reach your goal 💪")


# ---------------------------
# DEFAULT STATE (before button is clicked)
# ---------------------------
else:
    # Show a welcome message when app first loads
    st.markdown("""
    ### 👈 Fill in your details on the left to get started!

    This app will:
    - 📊 Calculate your **BMI**
    - 🤖 Use **Google Gemini AI** to create a personalized meal plan
    - 🏋️ Suggest **exercises** based on your fitness goal
    - 📈 Use **Pandas** to analyze your nutrition data
    - 📊 Display beautiful **charts** of your macro breakdown

    ---
    **Tech Stack:** Streamlit · Google Gemini API · Pandas · Plotly · Pydantic
    """)