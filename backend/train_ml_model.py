import sqlite3
import pandas as pd
import numpy as np
import os
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', 'database', 'internship.db')

def main():
	print('\n== ML Model Training ==\n')
	conn = sqlite3.connect(DB_PATH)
	users = pd.read_sql_query('SELECT * FROM users', conn)
	internships = pd.read_sql_query('SELECT * FROM internships', conn)
	applications = pd.read_sql_query('SELECT * FROM applications', conn)
	conn.close()

	# build pairs
	pairs = [(u, i) for u in users['id'] for i in internships['id']]
	df = pd.DataFrame(pairs, columns=['user_id', 'internship_id'])
	apps_set = set(zip(applications['user_id'], applications['internship_id']))
	df['label'] = df.apply(lambda x: 1 if (x['user_id'], x['internship_id']) in apps_set else 0, axis=1)

	df = df.merge(users, left_on='user_id', right_on='id', how='left')
	df = df.merge(internships, left_on='internship_id', right_on='id', how='left', suffixes=('_user','_intern'))

	# create combined text
	text_cols = []
	for c in ['skills', 'education', 'experience']:
		if c in df.columns:
			text_cols.append(c)
	for c in ['title_intern', 'title', 'description', 'skills_intern', 'skills']:
		if c in df.columns:
			text_cols.append(c)

	# fallback to some columns if none detected
	if not text_cols:
		text_cols = ['skills_user', 'skills_intern', 'description', 'title']

	df['combined_text'] = ''
	for c in text_cols:
		if c in df.columns:
			df['combined_text'] = df['combined_text'] + ' ' + df[c].fillna('').astype(str)

	vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
	X_text = vectorizer.fit_transform(df['combined_text'])
	y = df['label'].values

	if X_text.shape[0] < 2:
		print('Not enough samples to train')
		return

	X_train, X_test, y_train, y_test = train_test_split(X_text, y, test_size=0.2, random_state=42, stratify=y if len(np.unique(y))>1 else None)

	model = RandomForestClassifier(n_estimators=100, max_depth=15, random_state=42, n_jobs=-1)
	model.fit(X_train, y_train)

	preds = model.predict(X_test)
	print('Accuracy:', accuracy_score(y_test, preds))
	print(classification_report(y_test, preds, zero_division=0))

	models_dir = os.path.join(BASE_DIR, 'models')
	os.makedirs(models_dir, exist_ok=True)
	joblib.dump(model, os.path.join(models_dir, 'recommendation_model.pkl'))
	# Save vectorizer as label_encoders.pkl to match recommendation_engine expectation
	joblib.dump(vectorizer, os.path.join(models_dir, 'label_encoders.pkl'))
	print('Saved model and vectorizer to', models_dir)

if __name__ == '__main__':
	main()

