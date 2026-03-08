from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import qrcode
import os
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///traffic.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==========================
# Database Model
# ==========================
class Violation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(20), nullable=False)
    violation_type = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    fine_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="Unpaid")

# ==========================
# Home Page
# ==========================
@app.route('/')
def index():
    return render_template("index.html")

# ==========================
# Add Violation
# ==========================
@app.route('/add', methods=['GET', 'POST'])
def add_violation():
    if request.method == 'POST':
        vehicle = request.form['vehicle']
        vtype = request.form['vtype']
        location = request.form['location']
        date = request.form['date']
        fine = request.form['fine']

        new_violation = Violation(
            vehicle_number=vehicle,
            violation_type=vtype,
            location=location,
            date=date,
            fine_amount=fine
        )

        db.session.add(new_violation)
        db.session.commit()

        # Generate QR Code
        qr_data = url_for('public_status', id=new_violation.id, _external=True)
        qr = qrcode.make(qr_data)

        qr_folder = "static/qr_codes"
        if not os.path.exists(qr_folder):
            os.makedirs(qr_folder)

        qr_path = f"{qr_folder}/qr_{new_violation.id}.png"
        qr.save(qr_path)

        return redirect(url_for('search'))

    return render_template("add_violation.html")

# ==========================
# Search / View History
# ==========================
@app.route('/search', methods=['GET', 'POST'])
def search():
    violations = []

    if request.method == 'POST':
        vehicle = request.form['vehicle']
        violations = Violation.query.filter_by(vehicle_number=vehicle).all()

    return render_template("search.html", violations=violations)

# ==========================
# Update Status
# ==========================
@app.route('/update/<int:id>')
def update_status(id):
    violation = Violation.query.get_or_404(id)
    violation.status = "Paid"
    db.session.commit()
    return redirect(url_for('search'))

# ==========================
# Public QR Status Page
# ==========================
@app.route('/status/<int:id>')
def public_status(id):
    violation = Violation.query.get_or_404(id)
    return render_template("challan_status.html", violation=violation)

# ==========================
# Run App
# ==========================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)