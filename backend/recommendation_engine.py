import numpy as np
import pandas as pd
import joblib
import sqlite3
import os
import re

# -----------------------------
# Load trained model & encoders
# -----------------------------
MODEL_PATH = "models/recommendation_model.pkl"
ENCODER_PATH = "models/label_encoders.pkl"


def load_model():
    """
    Loads the trained ML model and label encoders.
    """
    try:
        model = joblib.load(MODEL_PATH)
    except Exception as e:
        print("Error loading model:", e)
        model = None

    # encoders may be multiple files (vectorizer, location encoder) — try to load encoder container, else None
    try:
        encoders = joblib.load(ENCODER_PATH)
    except Exception:
        encoders = None

    if model is not None:
        print("Model loaded successfully")
    else:
        print("Model not available, will use fallback recommender")

    return model, encoders


def preprocess_input(user_data, encoders):
    """
    Preprocess user input based on label encoders.

    user_data example:
    {
        "skills": "Python",
        "education": "B.Tech",
        "experience": "Fresher"
    }
    """

    df = pd.DataFrame([user_data])

    # Encode categorical columns
    for col in df.columns:
        if col in encoders:
            df[col] = encoders[col].transform(df[col])

    return df


def recommend_internships(user_data, top_k=5):
    """
    Generates internship recommendations.
    """

    # Try to use trained model + vectorizer first (if available)
    model, encoders = load_model()
    if model is not None and encoders is not None:
        try:
            # encoders may be a vectorizer instance (TfidfVectorizer) or a dict containing a vectorizer
            vectorizer = None
            if hasattr(encoders, "transform"):
                vectorizer = encoders
            elif isinstance(encoders, dict):
                # common keys used in our training script
                vectorizer = encoders.get("vectorizer") or encoders.get("skills_vectorizer") or encoders.get("tfidf")

            if vectorizer is not None:
                # Build texts: for each internship, combine user input + internship text similar to training
                db_path = os.path.join(os.path.dirname(__file__), 'internship.db')
                if not os.path.exists(db_path):
                    db_path = os.path.join(os.path.dirname(__file__), '..', 'internship.db')
                    db_path = os.path.abspath(db_path)

                conn = sqlite3.connect(db_path)
                conn.row_factory = sqlite3.Row
                cur = conn.cursor()
                cur.execute("SELECT * FROM internships")
                rows = cur.fetchall()

                texts = []
                for r in rows:
                    # internship-side text
                    title = r['title'] if 'title' in r.keys() else ''
                    desc = r['description'] if 'description' in r.keys() else ''
                    intern_skills = ''
                    if 'skills' in r.keys():
                        intern_skills = r['skills'] or ''
                    elif 'skills_intern' in r.keys():
                        intern_skills = r['skills_intern'] or ''

                    # user-side text
                    user_skills = user_data.get('skills', '') or ''
                    user_edu = user_data.get('education', '') or ''
                    user_exp = user_data.get('experience', '') or ''

                    combined = " ".join([user_skills, user_edu, user_exp, title, desc, intern_skills])
                    texts.append(combined)

                if texts:
                    X = vectorizer.transform(texts)
                    probs = None
                    try:
                        probs = model.predict_proba(X)[:, 1]
                    except Exception:
                        probs = model.predict_proba(X)
                        if probs.ndim == 1:
                            probs = probs
                        else:
                            probs = probs[:, -1]

                    top_idx = np.argsort(probs)[::-1][:top_k]
                    recommendations = [dict(rows[i]) for i in top_idx]
                    scores = [float(probs[i]) for i in top_idx]
                    conn.close()
                    return {"user_input": user_data, "recommendations": recommendations, "scores": scores}
        except Exception as e:
            print("Error using trained model, falling back:", e)

    # Fallback simple recommender using DB + keyword matching
    try:
        db_path = os.path.join(os.path.dirname(__file__), 'internship.db')
        if not os.path.exists(db_path):
            # maybe DB is one level up
            db_path = os.path.join(os.path.dirname(__file__), '..', 'internship.db')
            db_path = os.path.abspath(db_path)

        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        # select all columns; schema may vary between projects
        cur.execute("SELECT * FROM internships")
        rows = cur.fetchall()

        user_skills = user_data.get('skills', '') or ''
        user_loc = (user_data.get('location') or user_data.get('preferred_location') or '').lower()

        def tokenize(s):
            return set([t.lower() for t in re.split(r"\W+", s) if t])

        u_sk = tokenize(user_skills)

        scored = []
        for r in rows:
            # r may not have 'skills' or 'location' columns depending on schema
            intern_sk_text = ''
            if 'skills' in r.keys():
                intern_sk_text = r['skills'] or ''
            elif 'skills_intern' in r.keys():
                intern_sk_text = r['skills_intern'] or ''

            intern_loc_text = ''
            if 'location' in r.keys():
                intern_loc_text = r['location'] or ''
            elif 'location_intern' in r.keys():
                intern_loc_text = r['location_intern'] or ''

            intern_sk = tokenize(intern_sk_text)
            skill_overlap = len(u_sk & intern_sk)
            loc_score = 1 if user_loc and user_loc in intern_loc_text.lower() else 0
            score = skill_overlap + (0.5 * loc_score)
            scored.append((score, dict(r)))

        scored.sort(key=lambda x: x[0], reverse=True)
        recommendations = [item[1] for item in scored if item[0] > 0][:top_k]

        # if no matches by skills/location, return top recent internships
        if not recommendations:
            recommendations = [dict(r) for r in rows][:top_k]

        conn.close()
        return {"user_input": user_data, "recommendations": recommendations}
    except Exception as e:
        print("Fallback recommender failed:", e)
        return {"error": str(e), "recommendations": []}


# -----------------------------
# Testing the module
# -----------------------------
if __name__ == "__main__":
    test_user = {
        "skills": "Python",
        "education": "B.Tech",
        "experience": "Fresher"
    }

    result = recommend_internships(test_user, top_k=3)
    print(result)
