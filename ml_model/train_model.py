"""
ML Model Training Script for Internship Recommendation System
Trains a Random Forest classifier on user-internship compatibility.
Saves model to backend/models/ for use in production.
"""

import sqlite3
import pandas as pd
import numpy as np
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

# Paths
DB_PATH = "internship.db"
MODEL_DIR = "../backend/models"
MODEL_PATH = os.path.join(MODEL_DIR, "recommendation_model.pkl")
ENCODER_PATH = os.path.join(MODEL_DIR, "label_encoders.pkl")

print("\n" + "="*60)
print("🤖 INTERNSHIP RECOMMENDATION MODEL TRAINING")
print("="*60 + "\n")

# Step 1: Load data
print("📂 Step 1: Loading data from database...")
conn = sqlite3.connect(DB_PATH)
users_df = pd.read_sql_query("SELECT * FROM users", conn)
internships_df = pd.read_sql_query("SELECT * FROM internships", conn)
applications_df = pd.read_sql_query("SELECT * FROM applications", conn)
conn.close()

print(f"   Users: {len(users_df)}")
print(f"   Internships: {len(internships_df)}")
print(f"   Applications: {len(applications_df)}")

if len(users_df) == 0 or len(internships_df) == 0:
    print("\n❌ ERROR: No users or internships found!")
    print("   Run: python populate_sample_data.py")
    exit(1)

# Step 2: Create training data
print("\n📊 Step 2: Building training dataset...")
training_pairs = []

for _, user in users_df.iterrows():
    for _, internship in internships_df.iterrows():
        user_id = user['id']
        internship_id = internship['id']
        
        # Check if user applied
        applied = (
            (applications_df['user_id'] == user_id) & 
            (applications_df['internship_id'] == internship_id)
        ).any()
        
        training_pairs.append({
            'user_id': user_id,
            'internship_id': internship_id,
            'user_desc': str(user.get('name', '') or ''),
            'internship_desc': str(internship.get('description', '') or ''),
            'applied': 1 if applied else 0
        })

df = pd.DataFrame(training_pairs)
print(f"   Generated {len(df)} user-internship pairs")
print(f"   Positive samples (applied): {df['applied'].sum()}")
print(f"   Negative samples: {(1 - df['applied']).sum()}")

# Step 3: Feature extraction
print("\n⚙️  Step 3: Extracting features...")

# Combine text features
df['combined_text'] = df['user_desc'] + " " + df['internship_desc']

# TF-IDF vectorization
vectorizer = TfidfVectorizer(max_features=50, stop_words='english')
X_text = vectorizer.fit_transform(df['combined_text'])

print(f"   Text features: {X_text.shape[1]}")

# Step 4: Train-test split
print("\n🔀 Step 4: Splitting data (80-20)...")
X_train, X_test, y_train, y_test = train_test_split(
    X_text, df['applied'], test_size=0.2, random_state=42, stratify=df['applied']
)
print(f"   Train: {len(X_train)} | Test: {len(X_test)}")

# Step 5: Train model
print("\n🚀 Step 5: Training Random Forest Classifier...")
model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)
print("   ✅ Training complete!")

# Step 6: Evaluate
print("\n📈 Step 6: Evaluating model...")
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"   Accuracy: {accuracy:.2%}")
print("\n   Classification Report:")
print(classification_report(y_test, y_pred))

# Step 7: Save model and encoders
print("\n💾 Step 7: Saving model artifacts...")
os.makedirs(MODEL_DIR, exist_ok=True)

joblib.dump(model, MODEL_PATH)
print(f"   ✅ Saved: {MODEL_PATH}")

# Save encoders for future use
encoders = {
    'vectorizer': vectorizer,
}
joblib.dump(encoders, ENCODER_PATH)
print(f"   ✅ Saved: {ENCODER_PATH}")

print("\n" + "="*60)
print("✨ MODEL TRAINING COMPLETE!")
print("="*60)
print(f"\nModel files saved to: {os.path.abspath(MODEL_DIR)}/")
print("\nThe recommendation engine will now use the trained model.")
print("Restart the backend server to activate the new model.\n")
