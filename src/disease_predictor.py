"""
Disease Risk Prediction Module
Uses XGBoost for multi-class disease prediction with probabilistic risk scores
"""

import numpy as np
import pandas as pd
from xgboost import XGBClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.model_selection import cross_val_score, GridSearchCV
import joblib
import os
import matplotlib.pyplot as plt
import seaborn as sns

# Try importing LightGBM and SHAP, handle gracefully if missing
try:
    import lightgbm as lgb
    LGBM_AVAILABLE = True
except ImportError:
    lgb = None
    LGBM_AVAILABLE = False
    print("Warning: LightGBM not found. Advanced feature importance will be disabled.")

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    shap = None
    SHAP_AVAILABLE = False
    print("Warning: SHAP not found. SHAP plots will be disabled.")

class DiseaseRiskPredictor:
    """
    XGBoost and LightGBM-based disease risk prediction model.
    Outputs probabilistic risk scores for multiple diseases enabling
    clinically meaningful and personalized health assessment.
    """
    
    def __init__(self):
        self.xgb_model = None
        self.lgb_model = None
        self.model = None # Active model wrapper
        self.disease_mapping = {
            0: 'Healthy',
            1: 'Iron Deficiency/Anemia',
            2: 'Cancer Risk',
            3: 'Sickle Cell Disease',
            4: 'Cystic Fibrosis'
        }
        self.feature_names = None
        self.is_trained = False
        self.shap_explainer = None
        
    def build_model(self, n_classes=5, width_shap=True, **kwargs):
        """
        Build XGBoost and LightGBM classifiers.
        
        Using LightGBM for fast training and native categorical feature support,
        alongside XGBoost for robustness.
        """
        # 1. XGBoost (Always available)
        xgb_params = {
            'objective': 'multi:softprob',
            'num_class': n_classes,
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 200,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'use_label_encoder': False,
            'eval_metric': 'mlogloss',
            'random_state': 42
        }
        self.xgb_model = XGBClassifier(**xgb_params)
        
        # 2. LightGBM (Conditional)
        if LGBM_AVAILABLE:
            lgb_params = {
                'objective': 'multiclass',
                'num_class': n_classes,
                'metric': 'multi_logloss',
                'learning_rate': 0.1,
                'n_estimators': 200,
                'random_state': 42,
                'verbose': -1
            }
            self.lgb_model = lgb.LGBMClassifier(**lgb_params)
        
        # Set primary model (defaulting to XGBoost for now to maintain existing flows)
        self.model = self.xgb_model 
        
        print(f"Models initialized: XGBoost {'+ LightGBM' if LGBM_AVAILABLE else '(LightGBM disabled)'}")
        return self.model
    
    def train(self, X_train, y_train, X_val=None, y_val=None, feature_names=None):
        """
        Train XGBoost and LightGBM models.
        """
        if self.xgb_model is None:
            self.build_model()
            
        self.feature_names = feature_names
        
        print("\n" + "="*60)
        print("TRAINING MODELS")
        print("="*60)
        
        # 1. Train XGBoost
        print("Training XGBoost...")
        eval_set = [(X_val, y_val)] if X_val is not None else None
        self.xgb_model.fit(
            X_train, y_train,
            eval_set=eval_set,
            verbose=False
        )
        
        # 2. Train LightGBM (if available)
        if LGBM_AVAILABLE and self.lgb_model:
            print("Training LightGBM...")
            try:
                self.lgb_model.fit(
                    X_train, y_train,
                    eval_set=eval_set,
                    verbose=False
                )
                
                # Initialize SHAP explainer on LightGBM (FAST)
                if SHAP_AVAILABLE:
                    print("Initializing SHAP explainer...")
                    try:
                        self.shap_explainer = shap.TreeExplainer(self.lgb_model)
                    except Exception as e:
                        print(f"Warning: SHAP initialization failed: {e}")
            except Exception as e:
                print(f"Warning: LightGBM training failed: {e}")
                self.lgb_model = None
        
        # Set active model (Default to XGBoost for prediction consistency)
        self.model = self.xgb_model
        self.is_trained = True
        
        print("\nModel training completed!")
        self._display_feature_importance()
        
        return self.model

    def generate_shap_plots(self, X_sample, class_index=0):
        """
        Generate SHAP summary for visualization.
        """
        if self.shap_explainer is None:
            return None
            
        shap_values = self.shap_explainer.shap_values(X_sample)
        
        # For multi-class, shap_values is a list of arrays
        # We pick the array corresponding to the target class
        if isinstance(shap_values, list):
             shap_values = shap_values[class_index]
             
        return shap_values
    
    def _display_feature_importance(self):
        """Display feature importance from the trained model (Prefer LightGBM due to speed/accuracy)"""
        # Determine which model to use
        if LGBM_AVAILABLE and self.lgb_model is not None:
             model_to_use = self.lgb_model
             title = "LightGBM"
        elif self.xgb_model is not None:
             model_to_use = self.xgb_model
             title = "XGBoost"
        else:
             model_to_use = self.model
             title = "Loaded Model"
        
        try:
            importances = model_to_use.feature_importances_
        except AttributeError:
             print(f"Warning: Model {title} has no feature_importances_. Returning empty importance.")
             return []

        if self.feature_names is None:
             if hasattr(model_to_use, 'n_features_in_'):
                 self.feature_names = [f"Feature_{i}" for i in range(model_to_use.n_features_in_)]
             else:
                 # Fallback for models without n_features_in_ (e.g. older XGBoost versions or if not fitted properly)
                 try:
                     self.feature_names = model_to_use.get_booster().feature_names
                 except:
                     try:
                        self.feature_names = [f"Feature_{i}" for i in range(len(importances))]
                     except:
                        self.feature_names = []

        if len(self.feature_names) != len(importances):
            # Mismatch safety
             self.feature_names = [f"Feature_{i}" for i in range(len(importances))]
            
        importance_df = pd.DataFrame({
            'Feature': self.feature_names,
            'Importance': importances
        }).sort_values('Importance', ascending=False)
        
        print(f"\nFeature Importance Ranking ({title}):")
        print("-" * 40)
        for _, row in importance_df.iterrows():
            bar = '█' * int(row['Importance'] / importance_df['Importance'].max() * 20)
            print(f"{row['Feature']:25s} {bar} {row['Importance']:.4f}")
            
        return importance_df.head(10).to_dict('records') # Return top 10 for UI
    
    def predict_risk(self, X):
        """
        Predict disease risk probabilities for input samples.
        
        Returns:
        --------
        dict : Dictionary containing:
            - predicted_class: Most likely disease class
            - class_name: Name of predicted disease
            - risk_probabilities: Probability for each disease class
            - risk_scores: Formatted risk scores with disease names
        """
        if not self.is_trained:
            raise ValueError("Model has not been trained yet!")
        
        # Handle single sample
        if len(X.shape) == 1:
            X = X.reshape(1, -1)
            
        # Get probability predictions
        probabilities = self.model.predict_proba(X)
        predicted_classes = self.model.predict(X)
        
        results = []
        for i in range(len(X)):
            risk_scores = {}
            for class_id, prob in enumerate(probabilities[i]):
                disease_name = self.disease_mapping[class_id]
                risk_scores[disease_name] = round(float(prob) * 100, 2)
            
            result = {
                'predicted_class': int(predicted_classes[i]),
                'class_name': self.disease_mapping[predicted_classes[i]],
                'risk_probabilities': probabilities[i].tolist(),
                'risk_scores': risk_scores
            }
            results.append(result)
        
        return results if len(results) > 1 else results[0]
    
    def evaluate(self, X_test, y_test):
        """
        Evaluate model performance on test data.
        
        Metrics:
        - Accuracy
        - Classification Report (Precision, Recall, F1-Score)
        - Confusion Matrix
        """
        if not self.is_trained:
            raise ValueError("Model has not been trained yet!")
        
        print("\n" + "="*60)
        print("MODEL EVALUATION")
        print("="*60)
        
        y_pred = self.model.predict(X_test)
        probabilities = self.model.predict_proba(X_test)
        
        # Accuracy
        accuracy = accuracy_score(y_test, y_pred)
        print(f"\nOverall Accuracy: {accuracy * 100:.2f}%")
        
        # Classification Report
        print("\nClassification Report:")
        print("-" * 60)
        target_names = [self.disease_mapping[i] for i in range(len(self.disease_mapping))]
        print(classification_report(y_test, y_pred, target_names=target_names))
        
        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        print("\nConfusion Matrix:")
        print(cm)
        
        # Cross-validation score
        cv_scores = cross_val_score(self.model, X_test, y_test, cv=5)
        print(f"\n5-Fold Cross-Validation Scores: {cv_scores}")
        print(f"Mean CV Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        return {
            'accuracy': accuracy,
            'confusion_matrix': cm,
            'cv_scores': cv_scores,
            'predictions': y_pred,
            'probabilities': probabilities
        }
    
    def hyperparameter_tuning(self, X_train, y_train):
        """
        Perform grid search for hyperparameter optimization.
        """
        print("\n" + "="*60)
        print("HYPERPARAMETER TUNING")
        print("="*60)
        
        param_grid = {
            'max_depth': [4, 6, 8],
            'learning_rate': [0.05, 0.1, 0.2],
            'n_estimators': [100, 200, 300],
            'min_child_weight': [1, 3, 5]
        }
        
        base_model = XGBClassifier(
            objective='multi:softprob',
            num_class=5,
            use_label_encoder=False,
            eval_metric='mlogloss',
            random_state=42
        )
        
        grid_search = GridSearchCV(
            base_model, param_grid, 
            cv=3, scoring='accuracy', 
            n_jobs=-1, verbose=1
        )
        
        grid_search.fit(X_train, y_train)
        
        print(f"\nBest Parameters: {grid_search.best_params_}")
        print(f"Best Cross-Validation Score: {grid_search.best_score_:.4f}")
        
        self.model = grid_search.best_estimator_
        self.is_trained = True
        
        return grid_search.best_params_
    
    def save_model(self, filepath='models/disease_predictor.joblib'):
        """Save the trained model to disk"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'feature_names': self.feature_names,
            'disease_mapping': self.disease_mapping,
            'is_trained': self.is_trained
        }
        
        joblib.dump(model_data, filepath)
        print(f"\nModel saved to {filepath}")
    
    def load_model(self, filepath='models/disease_predictor.joblib'):
        """Load a trained model from disk"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        model_data = joblib.load(filepath)
        self.model = model_data['model']
        self.feature_names = model_data['feature_names']
        self.disease_mapping = model_data['disease_mapping']
        self.is_trained = model_data['is_trained']
        
        print(f"Model loaded from {filepath}")
        return self


class RiskInterpreter:
    """
    Interprets disease risk predictions and provides
    clinically meaningful recommendations.
    """
    
    def __init__(self):
        self.risk_thresholds = {
            'low': 0.3,
            'moderate': 0.5,
            'high': 0.7
        }
        
    def interpret_risk(self, risk_scores):
        """
        Interpret risk scores and categorize risk levels using Green/Yellow/Red system.
        
        Parameters:
        -----------
        risk_scores : dict
            Dictionary with disease names as keys and probability (%) as values
            
        Returns:
        --------
        dict : Interpretation with risk levels and colors
        """
        interpretations = {}
        
        for disease, probability in risk_scores.items():
            prob = probability / 100.0  # Convert percentage to decimal
            
            if prob < 0.3:
                level = 'Low'
                color = '#10B981'  # Green
                recommendation = 'Maintain current healthy lifestyle.'
            elif prob < 0.7:
                level = 'Moderate'
                color = '#F59E0B'  # Yellow/Amber
                recommendation = 'Monitor symptoms and consider preventive diet.'
            else:
                level = 'High'
                color = '#EF4444'  # Red
                recommendation = 'Consult a healthcare professional immediately.'
            
            interpretations[disease] = {
                'probability': probability,
                'risk_level': level,
                'color': color,
                'recommendation': recommendation
            }
        
        return interpretations

    def generate_health_summary(self, prediction_result, patient_data):
        """
        Generate a natural language health summary explanation.
        Example: "You have a moderate risk of diabetes (62%) mainly due to family history and BMI."
        """
        primary_risk = prediction_result['class_name']
        risk_score = prediction_result['risk_scores'][primary_risk]
        
        # Determine risk level text
        if primary_risk == 'Healthy':
            level_text = "low risk"
        else:
            if risk_score < 30:
                level_text = "low risk"
            elif risk_score < 70:
                level_text = "moderate risk"
            else:
                level_text = "high risk"
            
        if primary_risk == 'Healthy':
            base_msg = f"Great news! You have a {level_text} profile. Maintaining your current lifestyle is recommended."
            if patient_data.get('diabetes_history') == 1:
                base_msg += " Note: Since you have a family history of diabetes, you also have increased chances of being a diabetic patient in the future."
            return base_msg

        # Identify contributing factors (simplified logic for explanation)
        reasons = []
        
        # Check standard risk factors from patient data
        if patient_data.get('family_history') == 1:
            reasons.append("family history")
        
        bmi = patient_data.get('bmi')
        if bmi and float(bmi) > 25:
            reasons.append("BMI")
            
        age = patient_data.get('age')
        if age and int(age) > 50:
            reasons.append("age factors")
            
        # Specific markers (if available and high)
        if patient_data.get('hemoglobin') and float(patient_data['hemoglobin']) < 12:
             reasons.append("hemoglobin levels")
             
        reason_text = ""
        if reasons:
            reason_text = " mainly due to " + " and ".join(reasons)
        else:
            reason_text = " based on your genetic and lifestyle markers"
            
        base_msg = f"You have a {level_text} of {primary_risk} ({risk_score:.1f}%){reason_text}."
        if patient_data.get('diabetes_history') == 1:
            base_msg += " Additionally, since you have a family history of diabetes, you also have increased chances of being a diabetic patient in the future."
            
        return base_msg
    
    def generate_report(self, prediction_result, patient_info=None):
        """
        Generate a comprehensive risk assessment report.
        """
        risk_scores = prediction_result['risk_scores']
        interpretations = self.interpret_risk(risk_scores)
        
        report = []
        report.append("=" * 60)
        report.append("PERSONALIZED DISEASE RISK ASSESSMENT REPORT")
        report.append("=" * 60)
        
        if patient_info:
            report.append(f"\nPatient Information:")
            for key, value in patient_info.items():
                report.append(f"  {key}: {value}")
        
        report.append(f"\nPrimary Prediction: {prediction_result['class_name']}")
        report.append("\nDetailed Risk Assessment:")
        report.append("-" * 40)
        
        for disease, interp in interpretations.items():
            report.append(f"\n{disease}:")
            report.append(f"  Risk Probability: {interp['probability']:.2f}%")
            report.append(f"  Risk Level: {interp['risk_level']}")
            report.append(f"  Recommendation: {interp['recommendation']}")
        
        report.append("\n" + "=" * 60)
        report.append("Note: This is a predictive model output and should not")
        report.append("replace professional medical diagnosis.")
        report.append("=" * 60)
        
        return "\n".join(report)


if __name__ == "__main__":
    # Test the disease predictor
    from data_preprocessing import GeneticDataPreprocessor
    
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Load and preprocess data
    preprocessor = GeneticDataPreprocessor()
    data = preprocessor.load_data(os.path.join(base_path, 'genetic_disease_dataset.csv'))
    preprocessor.explore_data(data)
    
    X, y, feature_names = preprocessor.preprocess(data)
    X_train, X_test, y_train, y_test = preprocessor.split_data(X, y)
    
    # Train and evaluate model
    predictor = DiseaseRiskPredictor()
    predictor.build_model()
    predictor.train(X_train, y_train, X_test, y_test, feature_names)
    
    evaluation_results = predictor.evaluate(X_test, y_test)
    
    # Save model
    predictor.save_model(os.path.join(base_path, 'models', 'disease_predictor.joblib'))
    
    # Test prediction
    sample = X_test[0:1]
    result = predictor.predict_risk(sample)
    print("\nSample Prediction:")
    print(result)
    
    # Generate report
    interpreter = RiskInterpreter()
    report = interpreter.generate_report(result)
    print(report)
