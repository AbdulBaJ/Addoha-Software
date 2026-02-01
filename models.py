from extensions import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'operator', 'supervisor', 'admin'
    
    def __repr__(self):
        return f"User('{self.username}', '{self.role}')"

class Farm(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    code = db.Column(db.String(10), unique=True, nullable=False)
    houses = db.relationship('House', backref='farm', lazy=True)
    
    def __repr__(self):
        return f"Farm('{self.name}', '{self.code}')"

class House(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    code = db.Column(db.String(10), nullable=False)
    farm_id = db.Column(db.Integer, db.ForeignKey('farm.id'), nullable=False)
    batches = db.relationship('Batch', backref='house', lazy=True)
    
    def __repr__(self):
        return f"House('{self.name}', '{self.code}')"

class Batch(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.String(50), unique=True, nullable=False)
    # Links to Farm and House
    farm_id = db.Column(db.Integer, db.ForeignKey('farm.id'), nullable=False)
    house_id = db.Column(db.Integer, db.ForeignKey('house.id'), nullable=False)
    
    farm_code = db.Column(db.String(10), nullable=False)
    house_code = db.Column(db.String(10), nullable=False)
    
    production_date = db.Column(db.Date, nullable=False)
    shift = db.Column(db.String(10), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    def __repr__(self):
        return f"Batch('{self.batch_id}', '{self.production_date}')"

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.String(50), nullable=True)
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    status = db.Column(db.String(50), nullable=False)
    operator = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
