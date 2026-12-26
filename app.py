from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_pymongo import PyMongo
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from bson.objectid import ObjectId
from datetime import datetime
import json

from config import Config
from models import User, Prediction
from utils import make_prediction, get_recommendations, get_risk_color, get_risk_icon

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
mongo = PyMongo(app)
bcrypt = Bcrypt(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(mongo, user_id)

# Context processor for templates
@app.context_processor
def utility_processor():
    return {
        'get_risk_color': get_risk_color,
        'get_risk_icon': get_risk_icon
    }

# Routes
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        username = request.form.get('username', '').strip().lower()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        
        if not full_name or len(full_name) < 2:
            errors.append('Full name must be at least 2 characters.')
        
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        
        if not email or '@' not in email:
            errors.append('Please enter a valid email address.')
        
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        
        if password != confirm_password:
            errors.append('Passwords do not match.')
        
        # Check if user exists
        if User.get_by_email(mongo, email):
            errors.append('Email already registered.')
        
        if User.get_by_username(mongo, username):
            errors.append('Username already taken.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html')
        
        # Create user
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        user = User.create_user(mongo, username, email, hashed_password, full_name)
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        user = User.get_by_email(mongo, email)
        
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.full_name}!', 'success')
            return redirect(next_page if next_page else url_for('home'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/prediction', methods=['GET', 'POST'])
@login_required
def prediction():
    result = None
    input_data = None
    
    if request.method == 'POST':
        try:
            input_data = {
                'Time(s)': float(request.form.get('time', 0)),
                'Voltage(V)': float(request.form.get('voltage', 0)),
                'Current(A)': float(request.form.get('current', 0)),
                'Active_Power(kW)': float(request.form.get('active_power', 0)),
                'Reactive_Power(kVAR)': float(request.form.get('reactive_power', 0)),
                'Power_Factor': float(request.form.get('power_factor', 0)),
                'Frequency(Hz)': float(request.form.get('frequency', 0)),
                'Breaker_Status': int(request.form.get('breaker_status', 0)),
                'Relay_Status': int(request.form.get('relay_status', 0)),
                'Tap_Position': int(request.form.get('tap_position', 0)),
                'Temperature(°C)': float(request.form.get('temperature', 0)),
                'Harmonic_Distortion(%)': float(request.form.get('harmonic_distortion', 0))
            }
            
            # Make prediction
            result = make_prediction(input_data)
            
            # Save to database
            Prediction.create_prediction(
                mongo,
                current_user.id,
                input_data,
                result['prediction'],
                result['confidence'],
                result['risk_level']
            )
            
            # Store in session for recommendations page
            session['last_prediction'] = {
                'input_data': input_data,
                'result': result
            }
            
            flash('Prediction completed successfully!', 'success')
            
        except ValueError as e:
            flash(f'Invalid input: Please enter valid numeric values.', 'danger')
        except Exception as e:
            flash(f'An error occurred: {str(e)}', 'danger')
    
    return render_template('prediction.html', result=result, input_data=input_data)

@app.route('/history')
@login_required
def history():
    predictions = Prediction.get_by_user(mongo, current_user.id)
    return render_template('history.html', predictions=predictions)

@app.route('/recommendations')
@login_required
def recommendations():
    last_prediction = session.get('last_prediction')
    
    if not last_prediction:
        flash('No recent prediction found. Please make a prediction first.', 'warning')
        return redirect(url_for('prediction'))
    
    input_data = last_prediction['input_data']
    result = last_prediction['result']
    
    recs = get_recommendations(result['prediction'], result['risk_level'], input_data)
    
    return render_template('recommendations.html', 
                         result=result, 
                         input_data=input_data,
                         recommendations=recs)

@app.route('/recommendations/<prediction_id>')
@login_required
def recommendations_by_id(prediction_id):
    prediction = Prediction.get_by_id(mongo, prediction_id)
    
    if not prediction or prediction.user_id != current_user.id:
        flash('Prediction not found.', 'danger')
        return redirect(url_for('history'))
    
    result = {
        'prediction': prediction.prediction_result,
        'confidence': prediction.confidence,
        'risk_level': prediction.risk_level
    }
    
    recs = get_recommendations(prediction.prediction_result, prediction.risk_level, prediction.input_data)
    
    return render_template('recommendations.html',
                         result=result,
                         input_data=prediction.input_data,
                         recommendations=recs)

@app.route('/api/predict', methods=['POST'])
@login_required
@csrf.exempt
def api_predict():
    try:
        data = request.get_json()
        result = make_prediction(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/delete_prediction/<prediction_id>', methods=['POST'])
@login_required
def delete_prediction(prediction_id):
    try:
        result = mongo.db.predictions.delete_one({
            '_id': ObjectId(prediction_id),
            'user_id': current_user.id
        })
        if result.deleted_count > 0:
            flash('Prediction deleted successfully.', 'success')
        else:
            flash('Prediction not found.', 'danger')
    except Exception as e:
        flash(f'Error deleting prediction: {str(e)}', 'danger')
    
    return redirect(url_for('history'))

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html', error_code=404, error_message='Page Not Found'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('base.html', error_code=500, error_message='Internal Server Error'), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)