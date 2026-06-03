# GeneDiet AI: Project Workflow & Architecture Notes

This document provides a comprehensive overview of the architecture, tech stack, machine learning models, algorithms, and application workflow used in the GeneDiet AI system.

---

## 🏗️ System Architecture & Tech Stack

The application follows a decoupled client-server architecture serving a machine learning inference pipeline.

### Frontend (Client-Side)
- **Core Languages:** HTML5, CSS3, Vanilla JavaScript (No heavy frameworks like React/Angular).
- **Styling:** Custom CSS implementing a modern UI with Deep Glassmorphism, CSS variables for theming, and responsive flexbox/grid layouts.
- **Typography:** Google Fonts (`Inter` for data/UI text, `Space Grotesk` for headings).
- **Libraries/Tools:**
  - **Chart.js:** Used for rendering dynamic, animated data visualizations (e.g., Disease Probability Distribution charts and Feature Importance bar charts).
  - **Vanilla-tilt.js:** Provides 3D tilt hover effects across UI modules to enhance interactivity.
- **State Management:** Uses browser `sessionStorage` for handling authentication sessions gracefully.

### Backend (Server-Side)
- **Framework:** **Flask (Python)** acts as the lightweight web server and API gateway.
- **Routing & Networking:** RESTful API architecture accepting JSON payloads. `Flask-CORS` is used to manage Cross-Origin requests.
- **Database:** **SQLite** (`sqlite3` module). It stores user credentials securely (using `hashlib.sha256` for password hashing) and logs their historical assessment records.

---

## 🧠 Machine Learning & Data Science Core

The backend runs an intelligent data pipeline bridging standard user inputs to complex medical predictions and diets.

### 1. Data Processing Toolkit
- **Libraries:** Pandas, NumPy, Scikit-Learn.
- **Preprocessing Forms:** 
  - `StandardScaler` for normalizing feature limits.
  - `LabelEncoder` for categorizing text data (e.g., diet types, gender).
  - Missing value imputation dynamically replaces nulls with population means.

### 2. Disease Risk Prediction (`disease_predictor.py`)
Predicts the probabilities of 5 target classes: *Healthy, Iron Deficiency/Anemia, Cancer Risk, Sickle Cell Disease, Cystic Fibrosis*.
- **Primary Model:** **XGBoost Classifier** (`XGBClassifier`). Uses a `multi:softprob` objective to output an array of probabilities rather than a rigid single class.
- **Secondary/Fallback Model:** **LightGBM** (`lgb.LGBMClassifier`). Built for fast, high-performance training—preferred for deriving accurate feature importance parameters efficiently.
- **Explainable AI (XAI):** Uses **SHAP (SHapley Additive exPlanations)**. A `TreeExplainer` maps output predictions back to individual input capabilities so the system can explain *why* it made a prediction (e.g., telling the user that their hemoglobin levels drove the anemia prediction).
- **Hyperparameter Tuning:** Utilizes `GridSearchCV` implementing a 3-fold cross-validation mechanism to mathematically find the optimal depth, learning rates, and estimator counts.
- **Natural Language Parsing:** A `RiskInterpreter` dynamically parses the XGBoost predictions into plain English text summaries utilizing thresholding (e.g., <30% low risk, >70% high risk) combined with user-specific flag insertions (e.g., appending a diabetes risk warning based on family history).

### 3. Diet Recommendation Engine (`diet_recommender.py`)
Instead of static rules, the diet engine uses a Reinforcement Learning methodology.
- **Algorithm:** **Contextual Multi-Armed Bandit**.
- **Strategy:** Employs an **Epsilon-Greedy Strategy**. The algorithm balances:
  - **Exploitation:** Giving the user the diet historically known to perform best for their specific disease context.
  - **Exploration:** Allocating precisely ~15% (`epsilon=0.15`) of traffic to test new or lesser-used diets.
- **Mathematics (UCB):** It calculates an Upper Confidence Bound (UCB) bonus using the formula `sqrt(2 * log(total_tries) / arm_tries)` to encourage the model to try diets it hasn't gathered feedback on yet.
- **Context Vectoring:** Translates the user's predicted disease scores, age, and activity levels into a "hashable context" string. It then matches that context to a comprehensive hardcoded database encompassing diets like DASH, Mediterranean, Iron-Rich, etc.

---

## 🔄 End-to-End Application Workflow

Here is exactly how data moves through the system when a user interacts with it:

1. **Authentication:** 
   User loads the app. If no session is found, they are shown the login/register screen. Passwords are SHA-256 hashed and matched against the local SQLite `users.db`.
2. **Data Collection (Frontend):** 
   User fills out a 3-step dynamic form collecting Personal, Lifestyle, and Family History details.
3. **Synthetic Biomarker Generation:** 
   Instead of asking users for lab tests they don't have (like BRCA1 expression or Serum Ferritin), the frontend JS fires `generateSyntheticData()`. This function evaluates their lifestyle (e.g., bad sleep, smoking, diabetes history) and injects mathematical "noise" into baseline healthy values to synthesize a highly realistic, complete medical genome payload.
4. **API Transmission:** 
   The synthesized JSON payload is POSTed to the `/api/predict` endpoint.
5. **Preprocessing & Inference:** 
   - Backend receives the JSON.
   - `GeneticDataPreprocessor` scales the inputs so they map cleanly to the trained parameters.
   - The tuned `XGBoost` model predicts the risk percentages for all 5 diseases simultaneously.
   - The `RiskInterpreter` processes these matrix outputs into a human-readable diagnosis and writes an NLP summary.
6. **Results Rendering:** 
   The backend returns the JSON response. The frontend updates DOM visibility to hide the form and reveal the report. `Chart.js` visually animates the probability curves and the top contributing factors (feature importance).
7. **Diet Selection:** 
   The user clicks "Generate Detailed Diet Plan". The `/api/recommend-diet` endpoint evaluates the calculated disease probabilities against the `ContextualBandit` learning engine, referencing previous feedback to construct a tailored 3-item diet regimen alongside a sample daily meal plan.
8. **Logging / Feedback:**
   The entire assessment result array is saved asynchronously to the SQLite `assessments` table for the user's historical dashboard review, enabling the cycle to continue.
