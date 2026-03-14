import streamlit as st
import pandas as pd
import pickle
from tensorflow.keras.models import load_model #type:ignore
import sqlite3

# ===== LOAD MODEL & SCALER =====
scalerLoaded = pickle.load(open("scaler.pkl", "rb"))
modelLoaded = load_model("placement_ann_mode.h5")

# ===== DATABASE CONNECTION =====
conn = sqlite3.connect("placment_prediction.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    CGPA REAL,
    Internship INTEGER,
    Project INTEGER,
    Workshop INTEGER,
    Aptitude INTEGER,
    SoftSkills REAL,
    Extracurricular INTEGER,
    PlacementTRaining INTEGER,
    SSC INTEGER,
    HSC INTEGER,
    Probability REAL,
    Result TEXT
)
""")
conn.commit()

# ===== UI =====
st.title("Student Placement Prediction System")
st.write("Kya Bhadwa Place Hoga??")

cgpa = st.number_input("CGPA", 0.0, 10.0, 3.0)
internships = st.number_input("Internships", 0)
projects = st.number_input("Projects", 0)
workshops = st.number_input("Workshops/Certifications", 0)
apti = st.number_input("Aptitude Test Score", 0)
softskill = st.number_input("Soft Skills Rating", 0.0, 5.0)
extraCurr = st.selectbox("Extracurricular Activities", ['No', 'Yes'])
placementTrain = st.selectbox("Placement Training", ['No', 'Yes'])
sscMarks = st.number_input("SSC Marks", 0, 100)
hscMarks = st.number_input("HSC Marks", 0, 100)

extraCurr = 1 if extraCurr == "Yes" else 0
placementTrain = 1 if placementTrain == "Yes" else 0

# ===== PREDICTION =====
if st.button("Predict"):

    inputData = pd.DataFrame({
        'CGPA': [cgpa],
        'Internships': [internships],
        'Projects': [projects],
        'Workshops/Certifications': [workshops],
        'AptitudeTestScore': [apti],
        'SoftSkillsRating': [softskill],
        'ExtracurricularActivities': [extraCurr],
        'PlacementTraining': [placementTrain],
        'SSC_Marks': [sscMarks],
        'HSC_Marks': [hscMarks],
    })

    inputDataScaled = scalerLoaded.transform(inputData)
    prediction = modelLoaded.predict(inputDataScaled)
    probability = prediction[0][0]

    result = "Selected" if probability > 0.5 else "Not Selected"

    # ===== INSERT INTO DATABASE =====
    cursor.execute("""
        INSERT INTO predictions (
            CGPA, Internship, Project, Workshop, Aptitude,
            SoftSkills, Extracurricular, PlacementTRaining,
            SSC, HSC, Probability, Result
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        cgpa,
        internships,
        projects,
        workshops,
        apti,
        softskill,
        extraCurr,
        placementTrain,
        sscMarks,
        hscMarks,
        float(probability),
        result
    ))

    conn.commit()

    # ===== RESULT DISPLAY =====
    if probability > 0.5:
        st.success(f"Balle Balle 😎 Placement Chance: {probability:.2f}")
    else:
        st.error(f"Lag gaye 😢 Placement Chance: {probability:.2f}")

# ===== SHOW SAVED DATA =====
if st.button("Show Saved Predictions"):
    dt = pd.read_sql("SELECT * FROM predictions", conn)
    st.dataframe(dt)