from flask import render_template, url_for, flash, redirect, request, Blueprint, jsonify
from extensions import db, bcrypt, login_manager, socketio
from models import User, Farm, House, Batch, Report
from flask_login import login_user, current_user, logout_user, login_required
from utils import generate_batch_id, decode_batch_id
from datetime import datetime
from printer_service import printer

routes = Blueprint('routes', __name__)

from datetime import datetime, date

@routes.route("/")
@routes.route("/dashboard")
@login_required
def dashboard():
    today = date.today()
    batches = Batch.query.order_by(Batch.timestamp.desc()).limit(10).all()
    # "Current Active Batch" = The latest batch produced TODAY
    latest_batch = Batch.query.filter_by(production_date=today).order_by(Batch.timestamp.desc()).first()
    return render_template('dashboard.html', batches=batches, latest_batch=latest_batch, title='Dashboard')

@routes.route("/clean_batches", methods=['POST'])
@login_required
def clean_batches():
    # Delete the 10 most recent batches
    batches = Batch.query.order_by(Batch.timestamp.desc()).limit(10).all()
    if batches:
        for batch in batches:
            db.session.delete(batch)
        db.session.commit()
        flash(f'Successfully deleted {len(batches)} recent batches.', 'success')
    else:
        flash('No batches to delete.', 'warning')
    return redirect(url_for('routes.dashboard'))

@routes.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('routes.dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('routes.dashboard'))
        else:
            flash('Login Unsuccessful. Please check username and password', 'danger')
    return render_template('login.html', title='Login')

@routes.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('routes.login'))

@routes.route("/add_batch", methods=['GET', 'POST'])
@login_required
def add_batch():
    if request.method == 'POST':
        farm_code = request.form.get('farm_code')
        house_code = request.form.get('house_code')
        production_date = datetime.strptime(request.form.get('production_date'), '%Y-%m-%d').date()
        shift = request.form.get('shift')
        
        farm = Farm.query.filter_by(code=farm_code).first()
        if not farm:
            flash(f'Farm with code {farm_code} not found.', 'danger')
            return redirect(url_for('routes.add_batch'))
            
        house = House.query.filter_by(code=house_code, farm_id=farm.id).first()
        if not house:
            flash(f'House {house_code} not found for Farm {farm_code}. Please invoke Admin.', 'danger')
            return redirect(url_for('routes.add_batch'))
        
        batch_id_str = generate_batch_id(farm_code, house_code, production_date, shift)
        
        if Batch.query.filter_by(batch_id=batch_id_str).first():
            flash('Batch ID already exists!', 'danger')
            return redirect(url_for('routes.add_batch'))

        batch = Batch(
            batch_id=batch_id_str, 
            farm_id=farm.id,
            house_id=house.id,
            farm_code=farm_code, 
            house_code=house_code, 
            production_date=production_date, 
            shift=shift, 
            created_by=current_user.id
        )
        db.session.add(batch)
        db.session.commit()
        flash('Batch Created Successfully!', 'success')
        return redirect(url_for('routes.dashboard'))
        
    farms = Farm.query.all()
    return render_template('add_batch.html', farms=farms)

@routes.route("/track", methods=['GET', 'POST'])
@login_required
def track():
    searched = False
    batch = None
    reports = []
    farm_name = ""
    
    if request.method == 'POST':
        searched = True
        batch_id = request.form.get('batch_id').strip()
        
        batch = Batch.query.filter_by(batch_id=batch_id).first()
        if batch:
            # Get Farm Name efficiently
            farm = Farm.query.filter_by(code=batch.farm_code).first()
            if farm: farm_name = farm.name
            
            # Get reports
            reports = Report.query.filter_by(batch_id=batch_id).order_by(Report.timestamp.desc()).all()
            
    return render_template('track.html', searched=searched, batch=batch, reports=reports, farm_name=farm_name)

@routes.route("/reports")
@login_required
def reports():
    farm_filter = request.args.get('farm')
    date_filter = request.args.get('date')
    
    query = db.session.query(Report, Batch, Farm).join(Batch, Report.batch_id == Batch.batch_id).join(Farm, Batch.farm_id == Farm.id)
    
    if farm_filter:
        query = query.filter(Farm.name.ilike(f"%{farm_filter}%"))
        
    if date_filter:
        try:
            date_obj = datetime.strptime(date_filter, '%Y-%m-%d').date()
            # Filter reports created on that date (ignoring time)
            # SQLite specific date function or python range
            next_day = date_obj.replace(day=date_obj.day + 1) if date_obj.day < 28 else None # Simple hack, better use range
            # Actually, let's use >= date and < date+1
            start_dt = datetime.combine(date_obj, datetime.min.time())
            end_dt = datetime.combine(date_obj, datetime.max.time())
            query = query.filter(Report.timestamp >= start_dt, Report.timestamp <= end_dt)
        except:
            pass
            
    # Execute and format results
    results = query.order_by(Report.timestamp.desc()).all()
    # Be careful: results is a list of tuples (Report, Batch, Farm)
    # templates/reports.html expects 'reports', so we might need to adjust template OR map it here.
    # But wait, original code passed `Report` objects. 
    # Let's map it to a structure easy to use or just pass tuples and update template.
    # To minimize template changes, let's look at reports.html.
    # It loops `batches`. Wait, the original `reports.html` loop was `for batch in batches`. 
    # But my previous edit passed `reports=reports_data`.
    # AND `reports.html` showed `batch.batch_id`, `batch.farm_code` etc.
    # It seems `reports.html` was designed for List<Batch>, NOT List<Report>.
    
    # If the USER wants "Reports" they usually mean "Production Reports" (Batches) OR "Activity Logs" (Reports table).
    # The original code `reports.html` definitely showed Batch columns.
    # BUT the `routes.py` I wrote earlier query `Report.query`.
    # This is a mismatch I introduced.
    # User said: "when i want the reports i put the fram name and date but nothing shows"
    # To fix this properly:
    # 1. If we show Batches: Query Batch join Farm. filter by Farm Name.
    # 2. If we show Reports (Print jobs): Query Report join Batch join Farm.
    
    # Let's assume User wants to see BATCHES (Production) based on the columns in `reports.html`.
    # Columns: Batch ID, Farm, House, Date, Shift, Created By.
    # So I should query BATCHES.
    
    batch_query = db.session.query(Batch).join(Farm)
    
    if farm_filter:
        batch_query = batch_query.filter(Farm.name.ilike(f"%{farm_filter}%"))
    if date_filter:
         batch_query = batch_query.filter(Batch.production_date == datetime.strptime(date_filter, '%Y-%m-%d').date())
         
    batches_data = batch_query.order_by(Batch.timestamp.desc()).all()
    return render_template('reports.html', batches=batches_data)

@routes.route("/admin")
@login_required
def admin():
    if current_user.role not in ['admin', 'supervisor', 'super admin']:
        flash('Access Denied', 'danger')
        return redirect(url_for('routes.dashboard'))
    farms = Farm.query.all()
    users = User.query.all()
    return render_template('admin.html', farms=farms, users=users)

@routes.route("/admin/add_farm", methods=['POST'])
@login_required
def add_farm():
    if current_user.role not in ['admin', 'supervisor', 'super admin']:
        flash('Access Denied', 'danger')
        return redirect(url_for('routes.dashboard'))
        
    name = request.form.get('name')
    code = request.form.get('code')
    
    if Farm.query.filter_by(code=code).first():
        flash('Farm Code already exists', 'danger')
    else:
        new_farm = Farm(name=name, code=code)
        db.session.add(new_farm)
        db.session.commit()
        flash('Farm Added', 'success')
        
    return redirect(url_for('routes.admin'))

@routes.route("/admin/delete_farm/<int:farm_id>", methods=['POST'])
@login_required
def delete_farm(farm_id):
    if current_user.role != 'admin': # Only Admin can delete
        flash('Access Denied (Admin only)', 'danger')
        return redirect(url_for('routes.admin'))
    
    farm = Farm.query.get_or_404(farm_id)
    # Manual cascade delete (Houses and Batches assoc?)
    # ideally models should cascade, but explicit is safe
    House.query.filter_by(farm_id=farm.id).delete()
    db.session.delete(farm)
    db.session.commit()
    flash('Farm and associated Houses deleted', 'success')
    return redirect(url_for('routes.admin'))

@routes.route("/admin/add_house", methods=['POST'])
@login_required
def add_house():
    if current_user.role not in ['admin', 'supervisor']:
        flash('Access Denied', 'danger')
        return redirect(url_for('routes.admin'))
        
    farm_id = request.form.get('farm_id')
    name = request.form.get('name')
    code = request.form.get('code')
    
    # Check if exist in this farm
    if House.query.filter_by(code=code, farm_id=farm_id).first():
         flash(f'House Code {code} already exists in this Farm', 'danger')
    else:
        house = House(name=name, code=code, farm_id=farm_id)
        db.session.add(house)
        db.session.commit()
        flash('House Added', 'success')
        
    return redirect(url_for('routes.admin'))

@routes.route("/admin/delete_house/<int:house_id>", methods=['POST'])
@login_required
def delete_house(house_id):
    if current_user.role not in ['admin', 'supervisor']:
        flash('Access Denied', 'danger')
        return redirect(url_for('routes.admin'))
    
    house = House.query.get_or_404(house_id)
    db.session.delete(house)
    db.session.commit()
    flash('House deleted', 'success')
    return redirect(url_for('routes.admin'))

@routes.route("/admin/add_user", methods=['POST'])
@login_required
def add_user():
    if current_user.role != 'admin':
        flash('Access Denied', 'danger')
        return redirect(url_for('routes.admin'))
        
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role')
    
    if User.query.filter_by(username=username).first():
        flash('Username already exists', 'danger')
    else:
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User(username=username, password=hashed_pw, role=role)
        db.session.add(user)
        db.session.commit()
        flash('User account created', 'success')
        
    return redirect(url_for('routes.admin'))

@routes.route("/admin/delete_user/<int:user_id>", methods=['POST'])
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        flash('Access Denied', 'danger')
        return redirect(url_for('routes.admin'))
        
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Cannot delete yourself', 'danger')
    else:
        db.session.delete(user)
        db.session.commit()
        flash('User deleted', 'success')
        
    return redirect(url_for('routes.admin'))

# --- API Endpoints for Front-End integration ---

@routes.route("/api/print", methods=['POST'])
@login_required
def api_print():
    data = request.get_json()
    text = data.get('text')
    batch_id = data.get('batch_id')
    
    if not text:
        return jsonify({'ok': False, 'err': 'Text required'}), 400

    success, msg = printer.print_label(text)
    
    if success:
        # Log to reports
        report = Report(
            batch_id=batch_id or 'N/A',
            product_name='Print Job',
            quantity=1,
            status='Printed',
            operator=current_user.username
        )
        db.session.add(report)
        db.session.commit()
        return jsonify({'ok': True, 'msg': msg})
    else:
        return jsonify({'ok': False, 'err': msg}), 500

@routes.route("/api/status", methods=['GET'])
def api_status():
    status = printer.get_status()
    return jsonify({'ok': True, 'status': status})

@routes.route("/api/simulate", methods=['POST'])
@login_required
def api_simulate():
    if current_user.role != 'super admin':
         return jsonify({'ok': False, 'err': 'Unauthorized'}), 403
    
    data = request.get_json()
    simulate = data.get('simulate', False)
    printer.set_simulate(simulate)
    return jsonify({'ok': True, 'simulate': simulate})

def register_routes(app):
    app.register_blueprint(routes)
