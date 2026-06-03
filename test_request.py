import requests

url = "http://127.0.0.1:5000/api/predict"
data = {
    "age": 35,
    "gender": 1,
    "family_history": 1,
    "diabetes_history": 1,
    "hypertension_history": 0,
    "hemoglobin": 12.5,
    "fetal_hemoglobin": 1.2,
    "rdw_cv": 14.5,
    "serum_ferritin": 80.0,
    "brca1_expression": 0.3,
    "p53_mutation": 0,
    "sweat_chloride": 25.0,
    "sickled_rbc_percent": 0.5,
    "il6_level": 5.0,
    "bmi": 26.5
}
try:
    response = requests.post(url, json=data)
    print("Status:", response.status_code)
    print("Response:", response.json())
except Exception as e:
    print(f"Error: {e}")
