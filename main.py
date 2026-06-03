"""
GeneDiet AI - Main Training and Demonstration Script
Personalized Diet & Disease Prediction Using Genetics (Synthetic DNA Data)

This script:
1. Loads and preprocesses the genetic disease dataset
2. Trains the XGBoost disease prediction model
3. Demonstrates predictions and diet recommendations
4. Saves the trained model for web application use
"""

import os
import sys
import numpy as np
import pandas as pd

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data_preprocessing import GeneticDataPreprocessor, CognitiveDataPreprocessor
from disease_predictor import DiseaseRiskPredictor, RiskInterpreter
from diet_recommender import PersonalizedDietRecommender


def print_banner():
    """Print project banner"""
    banner = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║     ██████╗ ███████╗███╗   ██╗███████╗██████╗ ██╗███████╗████████╗           ║
║    ██╔════╝ ██╔════╝████╗  ██║██╔════╝██╔══██╗██║██╔════╝╚══██╔══╝           ║
║    ██║  ███╗█████╗  ██╔██╗ ██║█████╗  ██║  ██║██║█████╗     ██║              ║
║    ██║   ██║██╔══╝  ██║╚██╗██║██╔══╝  ██║  ██║██║██╔══╝     ██║              ║
║    ╚██████╔╝███████╗██║ ╚████║███████╗██████╔╝██║███████╗   ██║              ║
║     ╚═════╝ ╚══════╝╚═╝  ╚═══╝╚══════╝╚═════╝ ╚═╝╚══════╝   ╚═╝              ║
║                                                                              ║
║              Personalized Diet & Disease Prediction Using Genetics           ║
║                         (Synthetic DNA Data)                                 ║
║                                                                              ║
║    Domain: Machine Learning | Healthcare Analytics | Bioinformatics         ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def train_disease_model(data_path, model_save_path):
    """
    Train the XGBoost disease prediction model.
    
    Parameters:
    -----------
    data_path : str
        Path to the genetic disease dataset
    model_save_path : str
        Path to save the trained model
        
    Returns:
    --------
    predictor : DiseaseRiskPredictor
        Trained disease predictor model
    preprocessor : GeneticDataPreprocessor
        Fitted data preprocessor
    """
    print("\n" + "="*70)
    print("PHASE 1: TRAINING DISEASE PREDICTION MODEL")
    print("="*70)
    
    # Initialize preprocessor
    preprocessor = GeneticDataPreprocessor()
    
    # Load data
    print("\n[1/5] Loading genetic disease dataset...")
    data = preprocessor.load_data(data_path)
    
    # Explore data
    print("\n[2/5] Exploring dataset characteristics...")
    preprocessor.explore_data(data)
    
    # Preprocess
    print("\n[3/5] Preprocessing data...")
    X, y, feature_names = preprocessor.preprocess(data)
    X_train, X_test, y_train, y_test = preprocessor.split_data(X, y)
    
    # Train model
    print("\n[4/5] Training XGBoost model...")
    predictor = DiseaseRiskPredictor()
    predictor.build_model()
    predictor.train(X_train, y_train, X_test, y_test, feature_names)
    
    # Evaluate
    print("\n[5/5] Evaluating model performance...")
    evaluation = predictor.evaluate(X_test, y_test)
    
    # Save model
    predictor.save_model(model_save_path)
    
    print("\n✅ Disease prediction model training completed!")
    print(f"   Model saved to: {model_save_path}")
    print(f"   Model accuracy: {evaluation['accuracy']*100:.2f}%")
    
    return predictor, preprocessor


def demonstrate_predictions(predictor, preprocessor):
    """
    Demonstrate disease predictions with sample patients.
    """
    print("\n" + "="*70)
    print("PHASE 2: DISEASE PREDICTION DEMONSTRATION")
    print("="*70)
    
    interpreter = RiskInterpreter()
    
    # Sample patients
    patients = [
        {
            'name': 'Patient A - Healthy Adult',
            'age': 35, 'gender': 1, 'family_history': 0,
            'hemoglobin': 14.5, 'fetal_hb': 1.2, 'rdw_cv': 13.5,
            'serum_ferritin': 80, 'brca1_expr': 0.25, 'p53_mut': 0,
            'sweat_chloride': 25, 'sickled_rbc': 0.5, 'il6_level': 4
        },
        {
            'name': 'Patient B - Anemia Risk',
            'age': 45, 'gender': 0, 'family_history': 1,
            'hemoglobin': 9.5, 'fetal_hb': 3.5, 'rdw_cv': 16.5,
            'serum_ferritin': 120, 'brca1_expr': 0.2, 'p53_mut': 0,
            'sweat_chloride': 35, 'sickled_rbc': 1.5, 'il6_level': 6
        },
        {
            'name': 'Patient C - Cancer Risk Markers',
            'age': 55, 'gender': 1, 'family_history': 1,
            'hemoglobin': 13.5, 'fetal_hb': 0.8, 'rdw_cv': 14.0,
            'serum_ferritin': 95, 'brca1_expr': 0.75, 'p53_mut': 1,
            'sweat_chloride': 30, 'sickled_rbc': 0.8, 'il6_level': 18
        }
    ]
    
    for patient in patients:
        print(f"\n--- {patient['name']} ---")
        
        # Create patient data
        patient_df = preprocessor.create_synthetic_patient(
            age=patient['age'],
            gender=patient['gender'],
            family_history=patient['family_history'],
            hemoglobin=patient['hemoglobin'],
            fetal_hb=patient['fetal_hb'],
            rdw_cv=patient['rdw_cv'],
            serum_ferritin=patient['serum_ferritin'],
            brca1_expr=patient['brca1_expr'],
            p53_mut=patient['p53_mut'],
            sweat_chloride=patient['sweat_chloride'],
            sickled_rbc=patient['sickled_rbc'],
            il6_level=patient['il6_level']
        )
        
        # Preprocess
        X, _, _ = preprocessor.preprocess(patient_df, fit_scaler=False)
        
        # Predict
        result = predictor.predict_risk(X)
        
        # Display results
        print(f"  Primary Prediction: {result['class_name']}")
        print(f"  Confidence: {max(result['risk_scores'].values()):.2f}%")
        print("\n  Risk Scores:")
        for disease, score in sorted(result['risk_scores'].items(), key=lambda x: -x[1]):
            bar = '█' * int(score / 5)
            print(f"    {disease:25s} {score:6.2f}% {bar}")


def demonstrate_diet_recommendations(predictor, preprocessor):
    """
    Demonstrate personalized diet recommendations.
    """
    print("\n" + "="*70)
    print("PHASE 3: PERSONALIZED DIET RECOMMENDATIONS")
    print("="*70)
    
    recommender = PersonalizedDietRecommender()
    
    # Sample user with disease risks
    risk_scores = {
        'Healthy': 25.5,
        'Iron Deficiency/Anemia': 45.2,
        'Cancer Risk': 15.3,
        'Sickle Cell Disease': 10.0,
        'Cystic Fibrosis': 4.0
    }
    
    user_profile = {
        'age': 42,
        'gender': 'female',
        'weight': 65,
        'height': 165,
        'activity_level': 'moderate',
        'dietary_preference': 'vegetarian',
        'health_goal': 'disease_prevention'
    }
    
    print("\nUser Profile:")
    for key, value in user_profile.items():
        print(f"  {key}: {value}")
    
    print("\nDisease Risk Profile:")
    for disease, score in risk_scores.items():
        print(f"  {disease}: {score:.1f}%")
    
    # Get recommendations
    print("\n" + "-"*50)
    print("PERSONALIZED DIET RECOMMENDATIONS")
    print("-"*50)
    
    recommendations = recommender.recommend(risk_scores, user_profile, n_recommendations=3)
    
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. {rec['name']}")
        print(f"   Match Score: {rec['match_score']*100:.0f}%")
        print(f"   Description: {rec['description']}")
        print(f"   Why: {rec['explanation']}")
        print(f"   Suitable for: {', '.join(rec['suitable_for'][:3])}")
    
    # Show sample meal plan
    if recommendations:
        print("\n" + "-"*50)
        print(f"SAMPLE 3-DAY MEAL PLAN: {recommendations[0]['name']}")
        print("-"*50)
        
        meal_plan = recommender.get_sample_meal_plan(recommendations[0]['key'], days=3)
        
        for day in meal_plan:
            print(f"\n📅 Day {day['day']}:")
            print(f"   🌅 Breakfast: {day['breakfast']}")
            print(f"   ☀️  Lunch: {day['lunch']}")
            print(f"   🌙 Dinner: {day['dinner']}")
            print(f"   🍎 Snacks: {', '.join(day['snacks'])}")


def main():
    """Main execution function"""
    print_banner()
    
    # Paths
    base_path = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_path, 'genetic_disease_dataset.csv')
    model_path = os.path.join(base_path, 'models', 'disease_predictor.joblib')
    
    # Check if data exists
    if not os.path.exists(data_path):
        print(f"\n❌ Error: Dataset not found at {data_path}")
        print("Please ensure 'genetic_disease_dataset.csv' is in the project directory.")
        return
    
    # Train model
    predictor, preprocessor = train_disease_model(data_path, model_path)
    
    # Demonstrate predictions
    demonstrate_predictions(predictor, preprocessor)
    
    # Demonstrate diet recommendations
    demonstrate_diet_recommendations(predictor, preprocessor)
    
    # Final summary
    print("\n" + "="*70)
    print("PROJECT SUMMARY")
    print("="*70)
    print("""
✅ System Components:
   1. Data Preprocessing Module - Handles genetic marker data
   2. Disease Prediction Model - XGBoost-based multi-class classifier
   3. Diet Recommendation System - Contextual Multi-Armed Bandit
   4. Web Interface - Flask API with responsive frontend

📊 Model Performance:
   - Uses XGBoost for high-dimensional genomic feature handling
   - Outputs probabilistic risk scores (not binary predictions)
   - Supports 5 disease categories + healthy status

🍽️ Diet Recommendation Features:
   - Offline phase: Uses genetic risks and health attributes
   - Online phase: Adapts to user feedback (bandit learning)
   - Supports vegetarian, vegan, and standard diets
   - 9 specialized diet plans available

🚀 To run the web application:
   1. Install dependencies: pip install -r requirements.txt
   2. Run the server: python app.py
   3. Open browser: http://localhost:5000
    """)
    
    print("="*70)
    print("Thank you for using GeneDiet AI!")
    print("="*70)


if __name__ == "__main__":
    main()
