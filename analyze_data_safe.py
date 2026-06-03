import pandas as pd
import sys

pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

df = pd.read_csv('genetic_disease_dataset.csv')

with open('analysis_clean.txt', 'w', encoding='utf-8') as f:
    f.write("Disease Means:\n")
    means = df.groupby('Disease')[['Hemoglobin', 'Fetal_Hemoglobin', 'RDW_CV', 'Serum_Ferritin', 'BRCA1_Expression', 'p53_Mutation', 'Sweat_Chloride', 'Sickled_RBC_Percent', 'IL6_Level']].mean()
    f.write(str(means))
