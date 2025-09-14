GRADLINK - HackHorizon (Flask Prototype)
=======================================

How to run locally (simple steps):

1. Install Python 3.8+ and create a virtual environment (optional):
   python -m venv venv
   source venv/bin/activate   (Linux/Mac) or venv\\Scripts\\activate (Windows)

2. Install requirements:
   pip install -r requirements.txt

3. Run the Flask app:
   python app.py

4. Open in browser:
   http://127.0.0.1:5000/

What is included:
- Simple Flask app with SQLite (SQLAlchemy) for alumni and events.
- Basic REST APIs: /api/register, /api/alumni, /api/search, /api/events, /api/match
- Templates: index, alumni profile, admin dashboard (very lightweight UI)
