"""
Production WSGI server runner using waitress.
This avoids the Flask development server warning.
"""
from waitress import serve
from app import app

if __name__ == "__main__":
    print("🚀 Starting Internship Recommendation System on http://127.0.0.1:5000")
    print("Press CTRL+C to quit\n")
    serve(app, host="127.0.0.1", port=5000)
