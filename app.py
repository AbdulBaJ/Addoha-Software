from flask import Flask
from extensions import db, bcrypt, login_manager
import os

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'your_secret_key_here' # In production, use environment variable
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'site.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Init Extensions
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    from extensions import socketio
    socketio.init_app(app)
    
    # Import Models (to avoid circular imports, import here or in models.py safely)
    from models import User, Farm, House, Batch, Report
    
    # Create Database Tables
    with app.app_context():
        db.create_all()
        
    # Register Blueprints/Routes
    # from routes import main_routes
    # app.register_blueprint(main_routes)
    
    # Import routes directly for simplicity if single file
    from routes import register_routes
    register_routes(app)
    
    return app

if __name__ == '__main__':
    app = create_app()
    from extensions import socketio
    socketio.run(app, debug=True, port=5004, host='0.0.0.0')
