
from flask import Flask, request, jsonify, send_from_directory
import os
from flask_cors import CORS
from database_connection import create_tables, execute, execute_many
from recommendation_engine import recommend_internships
from waitress import serve  # <-- PRODUCTION SERVER

app = Flask(__name__)
CORS(app)

# Serve frontend files from backend so the UI can be loaded from the same origin
FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))

@app.route('/site/', defaults={'filename': 'index.html'})
@app.route('/site/<path:filename>')
def static_site(filename):
    return send_from_directory(FRONTEND_DIR, filename)


# --------------------------- Initialize Database ---------------------------
create_tables()


# --------------------------- ROUTES ---------------------------
@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Internship Recommendation System API is running!"})


# --------------------------- USER REGISTRATION ---------------------------
@app.route("/register", methods=["POST"])
def register_user():
    data = request.json

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not all([name, email, password]):
        return jsonify({"error": "Missing fields"}), 400

    query = """
        INSERT INTO users(name, email, password)
        VALUES (?, ?, ?)
    """

    try:
        execute(query, (name, email, password), fetch=False)
        return jsonify({"message": "User registered successfully!"})
    except:
        return jsonify({"error": "Email already exists"}), 400


# --------------------------- LOGIN ---------------------------
@app.route("/login", methods=["POST"])
def login_user():
    data = request.json

    email = data.get("email")
    password = data.get("password")

    query = "SELECT * FROM users WHERE email = ? AND password = ?"
    result = execute(query, (email, password))

    if result:
        user = dict(result[0])
        return jsonify({"message": "Login successful", "user": user})
    else:
        return jsonify({"error": "Invalid email or password"}), 401


# --------------------------- GET ALL INTERNSHIPS ---------------------------
@app.route("/internships", methods=["GET"])
def get_internships():
    query = "SELECT * FROM internships"
    result = execute(query)

    internships = [dict(row) for row in result]
    return jsonify(internships)


@app.route('/internships', methods=['POST'])
def add_internship():
    data = request.json or {}
    title = data.get('title') or data.get('adminTitle')
    company = data.get('company') or data.get('adminSector') or 'Company'
    location = data.get('location') or data.get('adminLocation') or ''
    stipend = data.get('stipend', '')
    duration = data.get('duration', '')
    description = data.get('description', '')

    if not title:
        return jsonify({'error': 'Missing title'}), 400

    query = """
        INSERT INTO internships(title, company, stipend, duration, description)
        VALUES (?, ?, ?, ?, ?)
    """

    execute(query, (title, company, stipend, duration, description), fetch=False)
    return jsonify({'message': 'Internship added successfully'})


# --------------------------- APPLY FOR INTERNSHIP ---------------------------
@app.route("/apply", methods=["POST"])
def apply():
    data = request.json

    user_id = data.get("user_id")
    internship_id = data.get("internship_id")

    query = """
        INSERT INTO applications(user_id, internship_id)
        VALUES (?, ?)
    """

    execute(query, (user_id, internship_id), fetch=False)
    return jsonify({"message": "Application submitted!"})


# --------------------------- USER APPLICATION LIST ---------------------------
@app.route("/applications/<int:user_id>", methods=["GET"])
def get_user_applications(user_id):
    query = """
        SELECT internships.*
        FROM applications
        JOIN internships ON applications.internship_id = internships.id
        WHERE applications.user_id = ?
    """

    result = execute(query, (user_id,))
    apps = [dict(row) for row in result]

    return jsonify(apps)


# --------------------------- RECOMMENDATION ---------------------------
@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.json or {}
    user_data = {
        'skills': data.get('skills', ''),
        'education': data.get('education', ''),
        'experience': data.get('experience', '')
    }
    try:
        result = recommend_internships(user_data, top_k=5)
        if isinstance(result, dict) and result.get('error'):
            raise Exception(result.get('error'))

        labels_or_records = result.get('recommendations', []) if isinstance(result, dict) else result
        if labels_or_records:
            first = labels_or_records[0]
            if isinstance(first, dict):
                return jsonify({'recommendations': labels_or_records, 'scores': result.get('scores', [])})

            placeholders = ','.join('?' for _ in labels_or_records)
            query = f"SELECT * FROM internships WHERE title IN ({placeholders})"
            rows = execute(query, tuple(labels_or_records))
            internships = [dict(r) for r in rows] if rows else []
            return jsonify({'recommendations': internships, 'scores': result.get('scores', [])})

        rows = execute('SELECT * FROM internships LIMIT 5')
        internships = [dict(r) for r in rows] if rows else []
        return jsonify({'recommendations': internships})

    except Exception as e:
        rows = execute('SELECT * FROM internships LIMIT 5')
        internships = [dict(r) for r in rows] if rows else []
        return jsonify({'recommendations': internships, 'error': str(e)})


# --------------------------- PRODUCTION SERVER ---------------------------
if __name__ == "__main__":
    print("🚀 Production server running at http://127.0.0.1:5000")
    serve(app, host="127.0.0.1", port=5000)
