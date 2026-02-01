from app import create_app
from extensions import db, bcrypt
from models import User, Farm, House, Batch

app = create_app()

with app.app_context():
    print("Registered Tables:", db.metadata.tables.keys())
    db.create_all()
    
    # Check if admin exists
    if not User.query.filter_by(username='admin').first():
        hashed_pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
        admin = User(username='admin', password=hashed_pw, role='admin')
        db.session.add(admin)
        print("Admin user created (admin/admin123)")

    if not User.query.filter_by(username='operator').first():
        hashed_pw = bcrypt.generate_password_hash('op123').decode('utf-8')
        op = User(username='operator', password=hashed_pw, role='operator')
        db.session.add(op)
        print("Operator user created (operator/op123)")

    # Create Farms
    f1 = Farm.query.filter_by(code='F01').first()
    if not f1:
        f1 = Farm(name='Sunny side Farm', code='F01')
        db.session.add(f1)
        db.session.commit() # Commit to get ID
        print("Farm F01 created")
    
    # Create House
    if not House.query.filter_by(code='H03', farm_id=f1.id).first():
        h1 = House(name='Coop 3', code='H03', farm_id=f1.id)
        db.session.add(h1)
        print("House H03 created")

    db.session.commit()
    print("Database Initialized!")
