# 🎓 AI-Based Internship Recommendation System

A full-stack web application that recommends internships based on user skills, education, and location using machine learning.

## ✨ Features

- **User Authentication**: Register, login, and manage accounts
- **Internship Browsing**: View all available internships with detailed information
- **Smart Recommendations**: AI-powered recommendations based on:
  - User skills (Python, JavaScript, Data Science, etc.)
  - Education level
  - Preferred location
- **Application Tracking**: Apply for internships and view your applications
- **Admin Panel**: Add and manage internships
- **Fallback Recommender**: Works immediately without ML model training

## 📁 Project Structure

```
minor project _5th/
├── backend/
│   ├── app.py                      # Flask API server
│   ├── database_connection.py       # SQLite database helpers
│   ├── recommendation_engine.py     # Recommendation logic
│   ├── populate_sample_data.py      # Sample data generator
│   ├── internship.db                # SQLite database
│   └── models/                      # Trained ML models (created after training)
├── frontend/
│   ├── index.html                   # Main UI
│   ├── app.js                       # Frontend JavaScript
│   └── style.css                    # Styling
├── ml_model/
│   ├── model_training.ipynb         # Original training notebook
│   ├── train_model.py               # Simplified training script
│   └── data/                        # Training data (optional)
├── database/
│   └── internship_data.sql          # Database schema
└── README.md                        # This file
```

## 🚀 Quick Start

### 1. Run the Backend Server

```powershell
cd "c:\Users\HP\Desktop\minor project _5th\backend"
python app.py
```

The server will start at: **http://127.0.0.1:5000**

### 2. Open the Frontend UI

Open your browser and go to:
```
http://127.0.0.1:5000/site/
```

### 3. Use the System

- **Home Page**: View all internships and get recommendations
- **Sign Up**: Create a new account
- **Login**: Access your profile and applications
- **Admin Panel**: Add new internships to the database
- **Recommendations**: Enter skills and location to get AI recommendations

## 🤖 Enable ML Model Training (Optional)

By default, the system uses a **fallback recommender** (keyword matching). To use a trained ML model:

### Step 1: Populate Sample Data

```powershell
cd "c:\Users\HP\Desktop\minor project _5th\backend"
python populate_sample_data.py
```

This creates sample users and internships in the database.

### Step 2: Train the ML Model

```powershell
cd "c:\Users\HP\Desktop\minor project _5th\ml_model"
python train_model.py
```

This will:
- Load data from the database
- Extract text features using TF-IDF
- Train a Random Forest classifier
- Save the model to `backend/models/recommendation_model.pkl`

### Step 3: Restart the Backend

Stop the running server (Ctrl+C) and restart:

```powershell
cd "c:\Users\HP\Desktop\minor project _5th\backend"
python app.py
```

The system will now use the trained ML model for recommendations.

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Backend status |
| GET | `/internships` | List all internships |
| POST | `/internships` | Add new internship (admin) |
| POST | `/register` | Register new user |
| POST | `/login` | User login |
| POST | `/recommend` | Get personalized recommendations |
| POST | `/apply` | Apply for internship |
| GET | `/applications/<user_id>` | View user applications |
| GET | `/site/` | Serve frontend UI |

## 💻 Testing API with PowerShell

```powershell
# Get backend status
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:5000/ | Select-Object -ExpandProperty Content

# List internships
Invoke-RestMethod -Uri http://127.0.0.1:5000/internships -Method Get

# Add internship
$body = @{
    title='Python Developer'
    company='TechCorp'
    location='Bangalore'
    stipend='₹15,000/month'
    duration='3 months'
    description='Build Python backend services'
} | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:5000/internships -Method Post -Body $body -ContentType 'application/json'

# Get recommendations
$body = @{
    skills='Python, Django'
    education='B.Tech'
    experience='Fresher'
    location='Bangalore'
} | ConvertTo-Json
Invoke-RestMethod -Uri http://127.0.0.1:5000/recommend -Method Post -Body $body -ContentType 'application/json'
```

## 🛠️ Tech Stack

- **Backend**: Flask, Flask-CORS
- **Database**: SQLite3
- **ML**: scikit-learn, pandas, numpy
- **Frontend**: HTML5, JavaScript, CSS3
- **Model**: Random Forest Classifier + TF-IDF vectorization

## 📦 Dependencies

Install required packages:

```powershell
pip install flask flask-cors scikit-learn pandas numpy joblib scipy
```

## 🔐 Database Schema

### Users Table
```sql
CREATE TABLE users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### Internships Table
```sql
CREATE TABLE internships(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    stipend TEXT,
    duration TEXT,
    description TEXT
)
```

### Applications Table
```sql
CREATE TABLE applications(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    internship_id INTEGER,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(internship_id) REFERENCES internships(id)
)
```

## 🐛 Troubleshooting

### Backend won't start
```powershell
# Check if port 5000 is in use
netstat -ano | findstr :5000

# Kill process using port 5000 (replace PID)
taskkill /PID <PID> /F
```

### Database errors
```powershell
# Reset database
cd backend
rm internship.db
python database_connection.py
python app.py
```

### ML model not loading
- Ensure `backend/models/` directory exists
- Run `python populate_sample_data.py` before training
- Run `python train_model.py` from the `ml_model/` folder
- Restart the backend server

## 🎯 Next Steps

1. ✅ System is running with fallback recommender
2. 📊 (Optional) Train ML model using `train_model.py`
3. 🔐 Add JWT authentication for production
4. 🌐 Deploy to production server (Heroku, AWS, etc.)
5. 📈 Add more features (email notifications, advanced filters, etc.)

## 📝 Notes

- The fallback recommender uses keyword matching and works immediately
- ML model training requires sample data (auto-generated by `populate_sample_data.py`)
- Default credentials are simple (no hashing) - add proper authentication for production
- Development server should not be used in production

## 📧 Support

For issues or questions, refer to the code comments in:
- `backend/app.py` - API endpoints
- `backend/recommendation_engine.py` - Recommendation logic
- `backend/database_connection.py` - Database operations

---

**Ready to go! 🚀** Open http://127.0.0.1:5000/site/ and start exploring.
