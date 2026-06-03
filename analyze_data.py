import pandas as pd
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)
pd.set_option('display.width', 1000)

df = pd.read_csv('genetic_disease_dataset.csv')
print("Mappings: 0:Healthy, 1:Anemia, 2:Cancer, 3:Sickle, 4:Cystic")
print("-" * 50)
print(df.groupby('Disease')[['Hemoglobin', 'Fetal_Hemoglobin', 'RDW_CV', 'Serum_Ferritin', 'BRCA1_Expression', 'p53_Mutation', 'Sweat_Chloride', 'Sickled_RBC_Percent', 'IL6_Level']].mean().T)
