"""
Flask API Backend for Personalized Diet & Disease Prediction System
Provides RESTful endpoints for disease prediction and diet recommendations
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import sys
import numpy as np
import json
import sqlite3
import hashlib

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data_preprocessing import GeneticDataPreprocessor
from src.disease_predictor import DiseaseRiskPredictor, RiskInterpreter
from src.diet_recommender import PersonalizedDietRecommender

app = Flask(__name__, static_folder='static')
CORS(app)

# Global instances
preprocessor = GeneticDataPreprocessor()
predictor = DiseaseRiskPredictor()
interpreter = RiskInterpreter()
diet_recommender = PersonalizedDietRecommender()

# Model path
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'disease_predictor.joblib')
DATA_PATH = os.path.join(os.path.dirname(__file__), 'genetic_disease_dataset.csv')
DATABASE = 'users.db'

def init_db():
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                dob TEXT,
                age INTEGER,
                height REAL,
                weight REAL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                patient_name TEXT,
                assessment_date TEXT,
                primary_diagnosis TEXT,
                risk_level TEXT,
                risk_score REAL,
                details TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        conn.commit()

# Flag to track if model is loaded
model_loaded = False


def initialize_model():
    """Initialize or load the trained model"""
    global model_loaded, predictor, preprocessor
    
    if os.path.exists(MODEL_PATH):
        try:
            predictor.load_model(MODEL_PATH)
            # Load data to get scaler parameters
            data = preprocessor.load_data(DATA_PATH)
            X, y, features = preprocessor.preprocess(data)
            model_loaded = True
            print("Model loaded successfully!")
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
    
    # Train new model if not found
    try:
        print("Training new model...")
        data = preprocessor.load_data(DATA_PATH)
        X, y, features = preprocessor.preprocess(data)
        X_train, X_test, y_train, y_test = preprocessor.split_data(X, y)
        
        predictor.build_model()
        predictor.train(X_train, y_train, X_test, y_test, features)
        predictor.save_model(MODEL_PATH)
        model_loaded = True
        print("Model trained and saved successfully!")
        return True
    except Exception as e:
        print(f"Error training model: {e}")
        return False



@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    dob = data.get('dob')
    age = data.get('age') # Optional, derived from DOB usually but can be stored
    
    if not name or not email or not password:
        return jsonify({'error': 'Missing required fields'}), 400
        
    # Simple hash
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('INSERT INTO users (name, email, password, dob, age) VALUES (?, ?, ?, ?, ?)',
                           (name, email, hashed_password, dob, age))
            user_id = cursor.lastrowid
            conn.commit()
            
        return jsonify({'success': True, 'user_id': user_id, 'name': name})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Email already exists'}), 409
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Missing credentials'}), 400
        
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    try:
        with sqlite3.connect(DATABASE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE email = ? AND password = ?', (email, hashed_password))
            user = cursor.fetchone()
            
            if user:
                return jsonify({
                    'success': True, 
                    'user_id': user['id'], 
                    'name': user['name'],
                    'dob': user['dob'],
                    'age': user['age']
                })
            else:
                return jsonify({'error': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        with sqlite3.connect(DATABASE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT id, name, email, dob, age, height, weight FROM users WHERE id = ?', (user_id,))
            user = cursor.fetchone()
            
            if user:
                return jsonify({'success': True, 'user': dict(user)})
            else:
                return jsonify({'error': 'User not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user/update', methods=['POST'])
def update_user():
    data = request.get_json()
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'User ID required'}), 400
        
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Build query dynamically
            fields = []
            values = []
            
            if 'name' in data:
                fields.append("name = ?")
                values.append(data['name'])
            if 'age' in data:
                fields.append("age = ?")
                values.append(data['age'])
            if 'height' in data:
                fields.append("height = ?")
                values.append(data['height'])
            if 'weight' in data:
                fields.append("weight = ?")
                values.append(data['weight'])
                
            if not fields:
                return jsonify({'success': True, 'message': 'No changes made'})
                
            values.append(user_id)
            query = f"UPDATE users SET {', '.join(fields)} WHERE id = ?"
            
            cursor.execute(query, values)
            conn.commit()
            
            return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/')
def index():
    """Serve the main application page"""
    return send_from_directory('static', 'index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model_loaded
    })


@app.route('/api/predict', methods=['POST'])
def predict_disease_risk():
    """
    Predict disease risk based on genetic markers and lifestyle factors.
    
    Expected JSON body:
    {
        "age": 35,
        "gender": 1,  # 0: Female, 1: Male
        "family_history": 1,  # 0: No, 1: Yes
        "hemoglobin": 12.5,
        "fetal_hemoglobin": 1.2,
        "rdw_cv": 14.5,
        "serum_ferritin": 80.0,
        "brca1_expression": 0.3,
        "p53_mutation": 0,
        "sweat_chloride": 25.0,
        "sickled_rbc_percent": 0.5,
        "il6_level": 5.0
    }
    """
    global model_loaded
    
    if not model_loaded:
        if not initialize_model():
            return jsonify({'error': 'Model not available'}), 500
    
    try:
        data = request.get_json()
        
        # Create patient record
        patient_data = preprocessor.create_synthetic_patient(
            age=data.get('age', 30),
            gender=data.get('gender', 1),
            family_history=data.get('family_history', 0),
            hemoglobin=data.get('hemoglobin'),
            fetal_hb=data.get('fetal_hemoglobin'),
            rdw_cv=data.get('rdw_cv'),
            serum_ferritin=data.get('serum_ferritin'),
            brca1_expr=data.get('brca1_expression'),
            p53_mut=data.get('p53_mutation'),
            sweat_chloride=data.get('sweat_chloride'),
            sickled_rbc=data.get('sickled_rbc_percent'),
            il6_level=data.get('il6_level')
        )
        
        # Preprocess
        X, _, _ = preprocessor.preprocess(patient_data, fit_scaler=False)
        
        # Predict
        result = predictor.predict_risk(X)
        
        # Get feature importance (LightGBM)
        feature_importance = predictor._display_feature_importance()
        
        # Interpret results
        interpretation = interpreter.interpret_risk(result['risk_scores'])
        
        # Generate Natural Language Summary
        summary = interpreter.generate_health_summary(
            {'class_name': result['class_name'], 'risk_scores': result['risk_scores']},
            data
        )
        
        response = {
            'success': True,
            'prediction': {
                'primary_diagnosis': result['class_name'],
                'confidence': float(max(result['risk_scores'].values())),
                'risk_scores': result['risk_scores'],
                'feature_importance': feature_importance,
                'interpretation': interpretation,
                'summary': summary
            }
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/recommend-diet', methods=['POST'])
def recommend_diet():
    """
    Get personalized diet recommendations based on disease risk and profile.
    
    Expected JSON body:
    {
        "risk_scores": {
            "Healthy": 45.2,
            "Iron Deficiency/Anemia": 30.5,
            ...
        },
        "user_profile": {
            "age": 35,
            "gender": "female",
            "weight": 65,
            "height": 165,
            "activity_level": "moderate",
            "dietary_preference": "vegetarian",
            "health_goal": "general_wellness"
        },
        "n_recommendations": 3
    }
    """
    try:
        data = request.get_json()
        
        risk_scores = data.get('risk_scores', {})
        user_profile = data.get('user_profile', {})
        n_recommendations = data.get('n_recommendations', 3)
        
        # Get recommendations
        recommendations = diet_recommender.recommend(
            risk_scores, 
            user_profile, 
            n_recommendations
        )
        
        # Format response
        formatted_recommendations = []
        for rec in recommendations:
            formatted_recommendations.append({
                'key': rec['key'],
                'name': rec['name'],
                'description': rec['description'],
                'suitable_for': rec['suitable_for'],
                'meals': rec['meals'],
                'nutritional_focus': rec['nutritional_focus'],
                'explanation': rec['explanation'],
                'match_score': rec['match_score']
            })
        
        return jsonify({
            'success': True,
            'recommendations': formatted_recommendations
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/meal-plan', methods=['POST'])
def get_meal_plan():
    """
    Generate a sample meal plan for a specific diet.
    
    Expected JSON body:
    {
        "diet_key": "mediterranean",
        "days": 7
    }
    """
    try:
        data = request.get_json()
        
        diet_key = data.get('diet_key', 'balanced_wellness')
        days = data.get('days', 7)
        
        meal_plan = diet_recommender.get_sample_meal_plan(diet_key, days)
        
        if meal_plan:
            return jsonify({
                'success': True,
                'meal_plan': meal_plan
            })
        else:
            return jsonify({'error': 'Diet not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """
    Submit user feedback for diet recommendations.
    Used to improve future recommendations through bandit learning.
    
    Expected JSON body:
    {
        "diet_key": "mediterranean",
        "rating": 4,  # 1-5 scale
        "context": {...}  # Original context used for recommendation
    }
    """
    try:
        data = request.get_json()
        
        diet_key = data.get('diet_key')
        rating = data.get('rating', 3)
        context = data.get('context', {})
        
        diet_recommender.process_feedback(context, diet_key, rating)
        
        return jsonify({
            'success': True,
            'message': 'Feedback recorded successfully'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/disease-info', methods=['GET'])
def get_disease_info():
    """Get information about diseases and genetic markers"""
    
    genetic_markers = {
        'Hemoglobin': {
            'description': 'Protein in red blood cells that carries oxygen',
            'normal_range': '12-17 g/dL',
            'significance': 'Low levels indicate anemia'
        },
        'Fetal_Hemoglobin': {
            'description': 'Type of hemoglobin found in fetuses and some adults',
            'normal_range': '<2% in adults',
            'significance': 'High levels may indicate certain blood disorders'
        },
        'RDW_CV': {
            'description': 'Red cell distribution width - variation in RBC size',
            'normal_range': '11.5-14.5%',
            'significance': 'Elevated in various anemias'
        },
        'Serum_Ferritin': {
            'description': 'Iron storage protein',
            'normal_range': '20-250 ng/mL',
            'significance': 'Low indicates iron deficiency, high may indicate inflammation'
        },
        'BRCA1_Expression': {
            'description': 'Tumor suppressor gene expression level',
            'normal_range': '0.2-0.4',
            'significance': 'Associated with breast and ovarian cancer risk'
        },
        'p53_Mutation': {
            'description': 'Tumor suppressor gene mutation status',
            'normal_range': '0 (no mutation)',
            'significance': 'Mutations increase cancer risk'
        },
        'Sweat_Chloride': {
            'description': 'Chloride concentration in sweat',
            'normal_range': '<30 mmol/L',
            'significance': 'High levels indicate cystic fibrosis'
        },
        'Sickled_RBC_Percent': {
            'description': 'Percentage of sickle-shaped red blood cells',
            'normal_range': '<1%',
            'significance': 'High indicates sickle cell disease'
        },
        'IL6_Level': {
            'description': 'Interleukin-6 - inflammatory marker',
            'normal_range': '<7 pg/mL',
            'significance': 'Elevated in inflammation and various diseases'
        }
    }
    
    diseases = {
        'Healthy': {
            'description': 'No significant disease risk detected',
            'prevention': 'Maintain healthy lifestyle'
        },
        'Iron Deficiency/Anemia': {
            'description': 'Condition with reduced red blood cell production or function',
            'symptoms': 'Fatigue, weakness, pale skin, shortness of breath',
            'prevention': 'Iron-rich diet, regular screening'
        },
        'Cancer Risk': {
            'description': 'Elevated risk of cancer based on genetic markers',
            'symptoms': 'Varies by cancer type',
            'prevention': 'Regular screening, healthy lifestyle, avoid carcinogens'
        },
        'Sickle Cell Disease': {
            'description': 'Inherited blood disorder affecting hemoglobin',
            'symptoms': 'Pain crises, anemia, infections',
            'prevention': 'Genetic counseling, early detection'
        },
        'Cystic Fibrosis': {
            'description': 'Genetic disorder affecting lungs and digestive system',
            'symptoms': 'Respiratory infections, digestive problems',
            'prevention': 'Genetic screening, early intervention'
        }
    }
    
    return jsonify({
        'genetic_markers': genetic_markers,
        'diseases': diseases
    })


@app.route('/api/history', methods=['POST'])
def save_history():
    data = request.get_json()
    user_id = data.get('user_id')
    patient_name = data.get('patient_name')
    assessment_date = data.get('date')
    diagnosis = data.get('diagnosis')
    risk_level = data.get('risk_level')
    risk_score = data.get('risk_score')
    details = json.dumps(data.get('details', {}))
    
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO assessments (user_id, patient_name, assessment_date, primary_diagnosis, risk_level, risk_score, details)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, patient_name, assessment_date, diagnosis, risk_level, risk_score, details))
            conn.commit()
            return jsonify({'success': True, 'id': cursor.lastrowid})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/<int:user_id>', methods=['GET'])
def get_history(user_id):
    try:
        with sqlite3.connect(DATABASE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM assessments WHERE user_id = ? ORDER BY id DESC', (user_id,))
            rows = cursor.fetchall()
            history = [dict(row) for row in rows]
            return jsonify({'success': True, 'history': history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/<int:id>', methods=['DELETE'])
def delete_history_item(id):
    try:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM assessments WHERE id = ?', (id,))
            conn.commit()
            return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Initialize DB
    init_db()
    
    # Initialize model on startup
    initialize_model()
    
    # Run the server
    app.run(debug=True, host='0.0.0.0', port=5000)
