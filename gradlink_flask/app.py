
from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
import os

app = Flask(__name__)
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'gradlink.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Alumni(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    batch = db.Column(db.String(50))
    company = db.Column(db.String(200))
    skills = db.Column(db.String(500))
    email = db.Column(db.String(200), unique=True)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    date = db.Column(db.String(50))

@app.before_first_request
def create_tables():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html', team='HackHorizon', project='GRADLINK')

@app.route('/alumni/<int:alumni_id>')
def alumni_profile(alumni_id):
    a = Alumni.query.get_or_404(alumni_id)
    return render_template('alumni.html', alumni=a, team='HackHorizon', project='GRADLINK')

@app.route('/admin')
def admin():
    return render_template('admin.html', team='HackHorizon', project='GRADLINK')

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.json or request.form
    name = data.get('name')
    email = data.get('email')
    if not name or not email:
        return jsonify({'error':'name and email required'}), 400
    existing = Alumni.query.filter_by(email=email).first()
    if existing:
        return jsonify({'error':'email already registered','id': existing.id}), 400
    a = Alumni(name=name, batch=data.get('batch'), company=data.get('company'), skills=data.get('skills'), email=email)
    db.session.add(a); db.session.commit()
    return jsonify({'success':True, 'id': a.id})

@app.route('/api/alumni', methods=['GET'])
def api_alumni():
    al = Alumni.query.all()
    res = []
    for a in al:
        res.append({'id':a.id,'name':a.name,'batch':a.batch,'company':a.company,'skills':(a.skills or '').split(',') if a.skills else [] ,'email':a.email})
    return jsonify(res)

@app.route('/api/search')
def api_search():
    q = request.args.get('q','').lower()
    if not q:
        return jsonify([])
    results = Alumni.query.filter(
        (func.lower(Alumni.name).contains(q)) | 
        (func.lower(Alumni.batch).contains(q)) |
        (func.lower(Alumni.company).contains(q)) |
        (func.lower(Alumni.skills).contains(q))
    ).all()
    res = [{'id':a.id,'name':a.name,'batch':a.batch,'company':a.company,'skills':(a.skills or '').split(',')} for a in results]
    return jsonify(res)

@app.route('/api/events', methods=['GET','POST'])
def api_events():
    if request.method == 'POST':
        data = request.json or request.form
        title = data.get('title'); date = data.get('date')
        if not title or not date:
            return jsonify({'error':'title and date required'}), 400
        ev = Event(title=title, date=date)
        db.session.add(ev); db.session.commit()
        return jsonify({'success':True,'id':ev.id})
    else:
        evs = Event.query.all()
        return jsonify([{'id':e.id,'title':e.title,'date':e.date} for e in evs])

@app.route('/api/match', methods=['POST'])
def api_match():
    data = request.json or request.form
    interests = (data.get('interests') or '').lower()
    if not interests:
        return jsonify({'matches':[]})
    results = Alumni.query.filter(func.lower(Alumni.skills).contains(interests)).limit(10).all()
    matches = [{'id':a.id,'name':a.name,'company':a.company,'skills':(a.skills or '').split(',')} for a in results]
    return jsonify({'matches':matches})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
