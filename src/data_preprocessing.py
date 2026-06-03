"""
Data Preprocessing Module
Handles data loading, cleaning, and feature engineering for genetic disease prediction
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import os


class GeneticDataPreprocessor:
    """
    Preprocessor for genetic disease dataset.
    Handles synthetic DNA data with genetic markers and lifestyle attributes.
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_columns = None
        self.disease_mapping = {
            0: 'Healthy',
            1: 'Iron Deficiency/Anemia',
            2: 'Cancer Risk',
            3: 'Sickle Cell Disease',
            4: 'Cystic Fibrosis'
        }
        
    def load_data(self, filepath):
        """Load the genetic disease dataset"""
        df = pd.read_csv(filepath)
        print(f"Loaded dataset with {len(df)} records and {len(df.columns)} features")
        return df
    
    def explore_data(self, df):
        """Explore and display dataset statistics"""
        print("\n" + "="*60)
        print("DATASET EXPLORATION")
        print("="*60)
        
        print("\nFeature Columns:")
        print(df.columns.tolist())
        
        print("\nDataset Shape:", df.shape)
        
        print("\nDisease Distribution:")
        disease_counts = df['Disease'].value_counts().sort_index()
        for disease_id, count in disease_counts.items():
            print(f"  {self.disease_mapping[disease_id]}: {count} ({100*count/len(df):.2f}%)")
        
        print("\nFeature Statistics:")
        print(df.describe())
        
        print("\nMissing Values:")
        print(df.isnull().sum())
        
        return disease_counts
    
    def preprocess(self, df, fit_scaler=True):
        """
        Preprocess the dataset for model training.
        
        Parameters:
        -----------
        df : pd.DataFrame
            Input dataframe with genetic markers and labels
        fit_scaler : bool
            Whether to fit the scaler (True for training, False for inference)
            
        Returns:
        --------
        X_scaled : np.ndarray
            Scaled feature matrix
        y : np.ndarray
            Target labels
        """
        # Define feature columns (excluding target)
        self.feature_columns = [col for col in df.columns if col != 'Disease']
        
        # Extract features and target
        X = df[self.feature_columns].copy()
        y = df['Disease'].values if 'Disease' in df.columns else None
        
        # Handle missing values (if any)
        X = X.fillna(X.mean())
        
        # Scale features
        if fit_scaler:
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X)
            
        return X_scaled, y, self.feature_columns
    
    def split_data(self, X, y, test_size=0.2, random_state=42):
        """Split data into training and testing sets"""
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        print(f"\nTraining set size: {len(X_train)}")
        print(f"Testing set size: {len(X_test)}")
        return X_train, X_test, y_train, y_test
    
    def create_synthetic_patient(self, age, gender, family_history, 
                                  hemoglobin=None, fetal_hb=None, rdw_cv=None,
                                  serum_ferritin=None, brca1_expr=None, p53_mut=None,
                                  sweat_chloride=None, sickled_rbc=None, il6_level=None):
        """
        Create a synthetic patient record for prediction.
        Missing values are filled with population averages.
        """
        # Default values based on typical healthy ranges
        defaults = {
            'Hemoglobin': 14.5,
            'Fetal_Hemoglobin': 0.5,
            'RDW_CV': 13.0,
            'Serum_Ferritin': 100.0,
            'BRCA1_Expression': 0.3,
            'p53_Mutation': 0,
            'Sweat_Chloride': 20.0,
            'Sickled_RBC_Percent': 0.0,
            'IL6_Level': 3.0
        }
        
        patient_data = {
            'Age': age,
            'Gender': gender,
            'Family_History': family_history,
            'Hemoglobin': hemoglobin or defaults['Hemoglobin'],
            'Fetal_Hemoglobin': fetal_hb or defaults['Fetal_Hemoglobin'],
            'RDW_CV': rdw_cv or defaults['RDW_CV'],
            'Serum_Ferritin': serum_ferritin or defaults['Serum_Ferritin'],
            'BRCA1_Expression': brca1_expr or defaults['BRCA1_Expression'],
            'p53_Mutation': p53_mut or defaults['p53_Mutation'],
            'Sweat_Chloride': sweat_chloride or defaults['Sweat_Chloride'],
            'Sickled_RBC_Percent': sickled_rbc or defaults['Sickled_RBC_Percent'],
            'IL6_Level': il6_level or defaults['IL6_Level']
        }
        
        return pd.DataFrame([patient_data])


class CognitiveDataPreprocessor:
    """
    Preprocessor for cognitive performance dataset.
    Used for diet recommendation based on lifestyle factors.
    """
    
    def __init__(self):
        self.diet_encoder = LabelEncoder()
        self.exercise_encoder = LabelEncoder()
        self.gender_encoder = LabelEncoder()
        
    def load_data(self, filepath):
        """Load the cognitive performance dataset"""
        df = pd.read_csv(filepath)
        print(f"Loaded cognitive dataset with {len(df)} records")
        return df
    
    def preprocess(self, df):
        """Preprocess cognitive performance data"""
        df_processed = df.copy()
        
        # Encode categorical variables
        df_processed['Diet_Type_Encoded'] = self.diet_encoder.fit_transform(df['Diet_Type'])
        df_processed['Exercise_Frequency_Encoded'] = self.exercise_encoder.fit_transform(df['Exercise_Frequency'])
        df_processed['Gender_Encoded'] = self.gender_encoder.fit_transform(df['Gender'])
        
        return df_processed
    
    def get_diet_types(self):
        """Return available diet types"""
        return ['Non-Vegetarian', 'Vegetarian', 'Vegan']
    
    def get_exercise_levels(self):
        """Return exercise frequency levels"""
        return ['Low', 'Medium', 'High']


if __name__ == "__main__":
    # Test the preprocessor
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Test genetic data preprocessor
    genetic_preprocessor = GeneticDataPreprocessor()
    genetic_data = genetic_preprocessor.load_data(os.path.join(base_path, 'genetic_disease_dataset.csv'))
    genetic_preprocessor.explore_data(genetic_data)
    
    X, y, features = genetic_preprocessor.preprocess(genetic_data)
    print(f"\nProcessed features shape: {X.shape}")
    print(f"Feature names: {features}")
