import pandas as pd
import numpy as np
import shutil
import os

# Backup
if os.path.exists('genetic_disease_dataset.csv'):
    shutil.copy('genetic_disease_dataset.csv', 'genetic_disease_dataset.bak')

# Constants
N_SAMPLES = 2000
np.random.seed(42)

# Helper for truncating normal distribution
def generate_samples(n, mean, std, min_val, max_val):
    data = np.random.normal(mean, std, n)
    data = np.clip(data, min_val, max_val)
    return data

# 1. Healthy (Class 0)
# Normal logic: Hb 12-16, Ferritin 30-200, p53 ~0, Sweat <30
n0 = 800
c0 = {
    'Disease': np.zeros(n0),
    'Age': np.random.randint(18, 70, n0),
    'Gender': np.random.randint(0, 2, n0),
    'Family_History': np.zeros(n0), # Mostly 0
    'Hemoglobin': generate_samples(n0, 14.5, 1.2, 12.0, 17.5),
    'Fetal_Hemoglobin': generate_samples(n0, 0.5, 0.2, 0.0, 1.5),
    'RDW_CV': generate_samples(n0, 13.0, 0.8, 11.0, 14.5),
    'Serum_Ferritin': generate_samples(n0, 100, 40, 30, 250),
    'BRCA1_Expression': generate_samples(n0, 0.3, 0.1, 0.1, 0.5),
    'p53_Mutation': np.zeros(n0), # Rare
    'Sweat_Chloride': generate_samples(n0, 20, 5, 10, 35),
    'Sickled_RBC_Percent': generate_samples(n0, 0.0, 0.1, 0.0, 0.5),
    'IL6_Level': generate_samples(n0, 3.0, 1.5, 0.0, 7.0)
}

# 2. Anemia (Class 1)
# Logic: Low Hb, Low Ferritin
n1 = 300
c1 = {
    'Disease': np.ones(n1),
    'Age': np.random.randint(18, 80, n1),
    'Gender': np.random.choice([0, 1], n1, p=[0.7, 0.3]), # More females
    'Family_History': np.random.choice([0, 1], n1, p=[0.8, 0.2]),
    'Hemoglobin': generate_samples(n1, 9.5, 1.0, 6.0, 11.5),
    'Fetal_Hemoglobin': generate_samples(n1, 0.6, 0.3, 0.0, 2.0),
    'RDW_CV': generate_samples(n1, 16.5, 1.5, 15.0, 22.0), # High RDW
    'Serum_Ferritin': generate_samples(n1, 15, 8, 2, 25), # Very Low
    'BRCA1_Expression': generate_samples(n1, 0.3, 0.1, 0.1, 0.5),
    'p53_Mutation': np.zeros(n1),
    'Sweat_Chloride': generate_samples(n1, 22, 6, 10, 35),
    'Sickled_RBC_Percent': generate_samples(n1, 0.0, 0.1, 0.0, 0.5),
    'IL6_Level': generate_samples(n1, 4.0, 2.0, 1.0, 9.0)
}

# 3. Cancer Risk (Class 2)
# Logic: High IL6, p53 mutation often 1, BRCA often high
n2 = 300
c2 = {
    'Disease': np.full(n2, 2),
    'Age': np.random.randint(40, 90, n2),
    'Gender': np.random.randint(0, 2, n2),
    'Family_History': np.ones(n2), # Highly correlated
    'Hemoglobin': generate_samples(n2, 12.0, 1.5, 9.0, 15.0), # Varied
    'Fetal_Hemoglobin': generate_samples(n2, 1.5, 1.0, 0.0, 5.0),
    'RDW_CV': generate_samples(n2, 14.5, 1.5, 12.0, 18.0),
    'Serum_Ferritin': generate_samples(n2, 180, 80, 50, 400), # Inflammation
    'BRCA1_Expression': generate_samples(n2, 0.8, 0.3, 0.4, 2.0), # High
    'p53_Mutation': np.random.choice([0, 1], n2, p=[0.3, 0.7]), # High mutation rate
    'Sweat_Chloride': generate_samples(n2, 25, 8, 10, 40),
    'Sickled_RBC_Percent': generate_samples(n2, 0.0, 0.1, 0.0, 0.5),
    'IL6_Level': generate_samples(n2, 15.0, 5.0, 8.0, 30.0) # High
}

# 4. Sickle Cell (Class 3)
# Logic: HbS (Sickle %) High, Fetal Hb High (often), Low Hb (Anemia)
n3 = 300
c3 = {
    'Disease': np.full(n3, 3),
    'Age': np.random.randint(18, 50, n3),
    'Gender': np.random.randint(0, 2, n3),
    'Family_History': np.ones(n3),
    'Hemoglobin': generate_samples(n3, 8.5, 1.5, 6.0, 11.0), # Anemic
    'Fetal_Hemoglobin': generate_samples(n3, 8.0, 3.0, 2.0, 20.0), # Elevated
    'RDW_CV': generate_samples(n3, 18.0, 2.0, 15.0, 25.0),
    'Serum_Ferritin': generate_samples(n3, 200, 100, 50, 500), # Transfusion load etc
    'BRCA1_Expression': generate_samples(n3, 0.3, 0.1, 0.1, 0.5),
    'p53_Mutation': np.zeros(n3),
    'Sweat_Chloride': generate_samples(n3, 22, 6, 10, 35),
    'Sickled_RBC_Percent': generate_samples(n3, 5.0, 2.0, 1.0, 15.0), # HIGH !!
    'IL6_Level': generate_samples(n3, 8.0, 3.0, 4.0, 15.0)
}

# 5. Cystic Fibrosis (Class 4)
# Logic: Sweat Chloride VERY HIGH
n4 = 300
c4 = {
    'Disease': np.full(n4, 4),
    'Age': np.random.randint(18, 45, n4),
    'Gender': np.random.randint(0, 2, n4),
    'Family_History': np.ones(n4),
    'Hemoglobin': generate_samples(n4, 13.0, 1.5, 10.0, 16.0),
    'Fetal_Hemoglobin': generate_samples(n4, 0.5, 0.3, 0.0, 2.0),
    'RDW_CV': generate_samples(n4, 13.5, 1.0, 12.0, 16.0),
    'Serum_Ferritin': generate_samples(n4, 60, 20, 20, 150),
    'BRCA1_Expression': generate_samples(n4, 0.3, 0.1, 0.1, 0.5),
    'p53_Mutation': np.zeros(n4),
    'Sweat_Chloride': generate_samples(n4, 80.0, 15.0, 60.0, 120.0), # HIGH !!
    'Sickled_RBC_Percent': generate_samples(n4, 0.0, 0.1, 0.0, 0.5),
    'IL6_Level': generate_samples(n4, 10.0, 4.0, 5.0, 20.0) # Elevated due to infections
}

# Combine
dfs = []
for c in [c0, c1, c2, c3, c4]:
    dfs.append(pd.DataFrame(c))

final_df = pd.concat(dfs, ignore_index=True)

# Shuffle
final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
final_df.to_csv('genetic_disease_dataset.csv', index=False)
print(f"Generated clean dataset with {len(final_df)} samples.")
print(final_df.groupby('Disease').mean())
