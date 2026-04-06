# 🥗 BMI + Personalized Diet & Exercise Planner

An AI-powered web app that calculates your BMI and generates a personalized
diet plan and exercise routine using Google Gemini AI and Pandas.

---

## 🛠️ Tech Stack

| Layer      | Tool                   |
|------------|------------------------|
| Frontend   | Streamlit              |
| AI / LLM   | Google Gemini API      |
| Data       | Pandas                 |
| Validation | Pydantic               |
| Charts     | Plotly                 |
| Config     | python-dotenv          |

---

## 📁 Project Structure

```
bmi_diet_suggester/
│
├── backend/
│   ├── __init__.py             # Makes backend a Python package
│   ├── bmi.py                  # BMI calculation logic
│   ├── llm_service.py          # Gemini API call + JSON parsing
│   ├── nutrition_processor.py  # Pandas data processing
│   └── models.py               # Pydantic models for structured LLM output
│
├── frontend/
│   └── app.py                  # Streamlit UI (main app)
│
├── .env                        # API key (keep private!)
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

---

## 🚀 How to Run

### 1. Clone or download the project

### 2. Create a virtual environment (optional but recommended)
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your API key
Open the `.env` file and paste your Gemini API key:
```
GOOGLE_API_KEY="your_api_key_here"
```
Get your key from: https://aistudio.google.com/app/apikey

### 5. Run the app
```bash
streamlit run frontend/app.py
```

---

## ✨ Features

- 📊 BMI calculation with category (Underweight / Normal / Overweight / Obese)
- 🤖 AI-generated personalized meal plan (Breakfast, Lunch, Dinner, Snack)
- 🏋️ Exercise plan based on fitness goal
- 📈 Pandas-powered nutrition analysis (groupby, sum, percentage)
- 🥧 Macro distribution pie chart
- 📊 Calories per meal bar chart
- 💡 AI health tip

---

## 👩‍💻 Made for Academic Project
