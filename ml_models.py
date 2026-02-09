import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import joblib
import os

GPA_MODEL_FILE = "gpa_model.pkl"
CGPA_MODEL_FILE = "cgpa_model.pkl"

def train_and_save_models():
    """
    Train Random Forest models for GPA and CGPA prediction and save them to disk.
    """
    data = pd.read_csv("student_grades.csv")
    data = data.sample(frac=1, random_state=42).reset_index(drop=True)

    X = data[["semester", "avg_grade_point", "credit_hours"]]
    y_gpa = data["gpa"]
    y_cgpa = data["cgpa"]

    # Train GPA model
    gpa_model = RandomForestRegressor(n_estimators=300, random_state=42)
    gpa_model.fit(X, y_gpa)

    # Train CGPA model
    cgpa_model = RandomForestRegressor(n_estimators=300, random_state=42)
    cgpa_model.fit(X, y_cgpa)

    # Save models to disk
    joblib.dump(gpa_model, GPA_MODEL_FILE)
    joblib.dump(cgpa_model, CGPA_MODEL_FILE)

    return gpa_model, cgpa_model

def load_models():
    """
    Load saved models if they exist; otherwise train and save them.
    """
    if os.path.exists(GPA_MODEL_FILE) and os.path.exists(CGPA_MODEL_FILE):
        gpa_model = joblib.load(GPA_MODEL_FILE)
        cgpa_model = joblib.load(CGPA_MODEL_FILE)
    else:
        gpa_model, cgpa_model = train_and_save_models()
    return gpa_model, cgpa_model

# This will be used in cgpa_ui.py
gpa_model, cgpa_model = load_models()

