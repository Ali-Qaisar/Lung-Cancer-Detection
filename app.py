"""
Lung Cancer Detection - Production-Ready Web Application
Complete with Authentication, Database, and REST API
"""
import os
import json
import numpy as np
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from tensorflow import keras
from PIL import Image
import secrets

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lung_cancer_detection.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# Global variables for model
model = None
class_names = None
IMG_SIZE = 380

# ==================== DATABASE MODELS ====================

class User(UserMixin, db.Model):
    """User model for authentication"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    full_name = db.Column(db.String(100))
    role = db.Column(db.String(20), default='user')  # user, doctor, admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    analyses = db.relationship('Analysis', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Check if password matches"""
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Analysis(db.Model):
    """Analysis history model"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    image_filename = db.Column(db.String(255))
    prediction = db.Column(db.String(50))
    confidence = db.Column(db.Float)
    probabilities = db.Column(db.Text)  # JSON string
    recommendation = db.Column(db.Text)  # JSON string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    
    def __repr__(self):
        return f'<Analysis {self.id} - {self.prediction}>'

# ==================== LOGIN MANAGER ====================

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==================== MODEL FUNCTIONS ====================

def load_model():
    """Load the trained model"""
    global model, class_names
    
    if not os.path.exists('lung_cancer_model.keras'):
        return False, "Model file not found. Please train the model first."
    
    if not os.path.exists('class_labels.json'):
        return False, "Class labels file not found. Please train the model first."
    
    try:
        model = keras.models.load_model('lung_cancer_model.keras')
        
        with open('class_labels.json', 'r') as f:
            class_indices = json.load(f)
        
        class_names = {int(k): v for k, v in class_indices.items()}
        return True, "Model loaded successfully"
    except Exception as e:
        return False, f"Error loading model: {str(e)}"

def preprocess_image(image_file):
    """Preprocess image for prediction"""
    img = Image.open(image_file).convert('RGB')
    img = img.resize((IMG_SIZE, IMG_SIZE))
    img_array = np.array(img)
    img_array = np.expand_dims(img_array, axis=0)
    return img_array

def get_recommendation(prediction, confidence):
    """Get medical recommendation"""
    pred_lower = prediction.lower()
    
    if 'malignant' in pred_lower:
        if confidence >= 90:
            return {
                'level': 'HIGH RISK',
                'message': 'Immediate medical attention strongly recommended. Consult an oncologist.',
                'color': '#e74c3c',
                'icon': '⚠️'
            }
        elif confidence >= 70:
            return {
                'level': 'MODERATE RISK',
                'message': 'Further examination advised. Schedule appointment with specialist.',
                'color': '#e67e22',
                'icon': '⚠️'
            }
        else:
            return {
                'level': 'POSSIBLE RISK',
                'message': 'Additional tests recommended. Consult with physician.',
                'color': '#f39c12',
                'icon': '⚠️'
            }
    elif 'bengin' in pred_lower or 'benign' in pred_lower:
        return {
            'level': 'BENIGN',
            'message': 'Non-cancerous abnormality detected. Regular monitoring recommended.',
            'color': '#3498db',
            'icon': 'ℹ️'
        }
    else:
        return {
            'level': 'NORMAL',
            'message': 'No immediate concerns detected. Continue regular check-ups.',
            'color': '#27ae60',
            'icon': '✓'
        }

# ==================== AUTHENTICATION ROUTES ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = data.get('username')
        password = data.get('password')
        remember = data.get('remember', False)
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                return jsonify({'success': False, 'message': 'Account is deactivated'}), 403
            
            login_user(user, remember=remember)
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            if request.is_json:
                return jsonify({'success': True, 'message': 'Login successful', 'redirect': url_for('dashboard')})
            else:
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
        else:
            if request.is_json:
                return jsonify({'success': False, 'message': 'Invalid username or password'}), 401
            else:
                flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        full_name = data.get('full_name')
        
        # Validation
        if User.query.filter_by(username=username).first():
            if request.is_json:
                return jsonify({'success': False, 'message': 'Username already exists'}), 400
            else:
                flash('Username already exists', 'error')
                return render_template('signup.html')
        
        if User.query.filter_by(email=email).first():
            if request.is_json:
                return jsonify({'success': False, 'message': 'Email already registered'}), 400
            else:
                flash('Email already registered', 'error')
                return render_template('signup.html')
        
        # Create new user
        user = User(username=username, email=email, full_name=full_name)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        if request.is_json:
            return jsonify({'success': True, 'message': 'Account created successfully', 'redirect': url_for('login')})
        else:
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# ==================== MAIN ROUTES ====================

@app.route('/')
def index():
    """Landing page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    return render_template('dashboard.html', user=current_user)

@app.route('/history')
@login_required
def history():
    """Analysis history page"""
    analyses = Analysis.query.filter_by(user_id=current_user.id).order_by(Analysis.created_at.desc()).all()
    return render_template('history.html', analyses=analyses)

@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    return render_template('profile.html', user=current_user)

# ==================== API ROUTES ====================

@app.route('/api/predict', methods=['POST'])
@login_required
def predict():
    """API endpoint for predictions"""
    # Check if model is loaded
    if model is None:
        return jsonify({'error': 'Model is not loaded. Please contact the administrator.'}), 503
    
    if class_names is None:
        return jsonify({'error': 'Class names are not loaded. Please contact the administrator.'}), 503
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
        return jsonify({'error': 'Invalid file type. Please upload an image.'}), 400
    
    try:
        # Save file
        filename = secure_filename(f"{current_user.id}_{datetime.utcnow().timestamp()}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Preprocess image
        img_array = preprocess_image(filepath)
        
        # Predict
        predictions = model.predict(img_array, verbose=0)
        predicted_class_idx = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class_idx] * 100)
        
        # Get class name
        predicted_class = class_names[predicted_class_idx]
        display_class = predicted_class.replace(' cases', '')
        
        # All probabilities
        all_probs = {
            class_names[i].replace(' cases', ''): float(predictions[0][i] * 100)
            for i in range(len(predictions[0]))
        }
        
        # Get recommendation
        recommendation = get_recommendation(predicted_class, confidence)
        
        # Save to database
        analysis = Analysis(
            user_id=current_user.id,
            image_filename=filename,
            prediction=display_class,
            confidence=confidence,
            probabilities=json.dumps(all_probs),
            recommendation=json.dumps(recommendation)
        )
        db.session.add(analysis)
        db.session.commit()
        
        # Prepare response
        response = {
            'success': True,
            'analysis_id': analysis.id,
            'prediction': display_class,
            'confidence': round(confidence, 2),
            'probabilities': all_probs,
            'recommendation': recommendation,
            'low_confidence': confidence < 60
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500

@app.route('/api/history')
@login_required
def api_history():
    """Get user's analysis history"""
    analyses = Analysis.query.filter_by(user_id=current_user.id).order_by(Analysis.created_at.desc()).limit(10).all()
    
    history_data = []
    for analysis in analyses:
        history_data.append({
            'id': analysis.id,
            'prediction': analysis.prediction,
            'confidence': analysis.confidence,
            'date': analysis.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'recommendation': json.loads(analysis.recommendation) if analysis.recommendation else None
        })
    
    return jsonify({'success': True, 'history': history_data})

@app.route('/api/stats')
@login_required
def api_stats():
    """Get user statistics"""
    total_analyses = Analysis.query.filter_by(user_id=current_user.id).count()
    
    # Count by prediction type
    malignant = Analysis.query.filter_by(user_id=current_user.id, prediction='Malignant').count()
    benign = Analysis.query.filter_by(user_id=current_user.id, prediction='Bengin').count()
    normal = Analysis.query.filter_by(user_id=current_user.id, prediction='Normal').count()
    
    return jsonify({
        'success': True,
        'stats': {
            'total': total_analyses,
            'malignant': malignant,
            'benign': benign,
            'normal': normal
        }
    })

@app.route('/api/status', methods=['GET'])
def status():
    """Check if model is loaded"""
    if model is None:
        return jsonify({'loaded': False, 'message': 'Model not loaded'})
    return jsonify({'loaded': True, 'message': 'Model ready'})

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500

# ==================== MAIN ====================

if __name__ == '__main__':
    print("="*60)
    print("LUNG CANCER DETECTION - PRODUCTION WEB APPLICATION")
    print("="*60)
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("✓ Database initialized")
    
    # Load model
    success, message = load_model()
    print(f"✓ {message}")
    
    if not success:
        print("\n⚠️  Warning: Model not loaded. Train the model first.")
        print("Run: python train.py")
    
    print("\n✓ Server starting...")
    print("✓ Open your browser and go to: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
