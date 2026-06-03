// Global State
let userProfile = {};
let riskChartInstance = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Check if logged in (mock)
    if (sessionStorage.getItem('isLoggedIn') === 'true') {
        document.getElementById('loginScreen').classList.add('hidden');
        document.getElementById('mainContent').classList.remove('hidden');
        setupApp();
        addDashboardLink();
    } else {
        // Ensure login screen is visible
        const loginScreen = document.getElementById('loginScreen');
        if (loginScreen) loginScreen.classList.remove('hidden');
        document.getElementById('mainContent').classList.add('hidden');
    }

    setupEventListeners();
});

async function handleLogin(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button');
    const originalText = btn.innerHTML;
    btn.innerHTML = 'Signing In...';

    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;

    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        const data = await response.json();

        if (data.success) {
            sessionStorage.setItem('isLoggedIn', 'true');
            sessionStorage.setItem('user_id', data.user_id);
            sessionStorage.setItem('user_name', data.name);
            sessionStorage.setItem('user_dob', data.dob);
            sessionStorage.setItem('user_age', data.age);

            const loginScreen = document.getElementById('loginScreen');
            loginScreen.style.opacity = '0';

            setTimeout(() => {
                loginScreen.classList.add('hidden');
                document.getElementById('mainContent').classList.remove('hidden');
                setupApp();
                showToast(`Welcome back, ${data.name}!`, 'success');

                // Add Dashboard Link
                addDashboardLink();

                // Prefill age if available
                if (data.age && document.getElementById('age')) {
                    document.getElementById('age').value = data.age;
                }

                btn.innerHTML = originalText;
                loginScreen.style.opacity = '1';
            }, 500);
        } else {
            showToast(data.error || 'Login failed', 'error');
            btn.innerHTML = originalText;
        }
    } catch (err) {
        console.error(err);
        showToast('Connection error', 'error');
        btn.innerHTML = originalText;
    }
}

async function handleRegister(e) {
    e.preventDefault();
    const btn = e.target.querySelector('button');
    const originalText = btn.innerHTML;
    btn.innerHTML = 'Creating Account...';

    const name = document.getElementById('regName').value;
    const email = document.getElementById('regEmail').value;
    const dob = document.getElementById('regDob').value;
    const password = document.getElementById('regPassword').value;

    // Calculate age roughly
    let age = 30;
    if (dob) {
        age = new Date().getFullYear() - new Date(dob).getFullYear();
    }

    try {
        const response = await fetch('/api/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email, password, dob, age })
        });
        const data = await response.json();

        if (data.success) {
            sessionStorage.setItem('isLoggedIn', 'true');
            sessionStorage.setItem('user_id', data.user_id);
            sessionStorage.setItem('user_name', data.name);
            sessionStorage.setItem('user_dob', dob);
            sessionStorage.setItem('user_age', age);

            const loginScreen = document.getElementById('loginScreen');
            loginScreen.style.opacity = '0';

            setTimeout(() => {
                loginScreen.classList.add('hidden');
                document.getElementById('mainContent').classList.remove('hidden');
                setupApp();
                showToast("Account created successfully!", "success");
                addDashboardLink();

                if (age && document.getElementById('age')) {
                    document.getElementById('age').value = age;
                }

                btn.innerHTML = originalText;
                loginScreen.style.opacity = '1';
            }, 500);
        } else {
            showToast(data.error || 'Registration failed', 'error');
            btn.innerHTML = originalText;
        }
    } catch (err) {
        console.error(err);
        showToast('Connection error', 'error');
        btn.innerHTML = originalText;
    }
}

function addDashboardLink() {
    const navLinks = document.querySelector('.nav-links');
    if (navLinks && !document.getElementById('dashLink')) {
        const link = document.createElement('a');
        link.href = '/static/user_dashboard.html';
        link.className = 'nav-link';
        link.id = 'dashLink';
        link.innerHTML = '<span class="nav-icon">👤</span>Dashboard';
        navLinks.appendChild(link);
    }
}

function toggleAuth(mode) {
    const loginCard = document.getElementById('loginCard');
    const registerCard = document.getElementById('registerCard');

    if (mode === 'register') {
        loginCard.classList.add('hidden');
        registerCard.classList.remove('hidden');
    } else {
        registerCard.classList.add('hidden');
        loginCard.classList.remove('hidden');
    }
}

function setupApp() {
    setupCounterAnimation();
    setupScrollObserver();
    setupTiltEffect();
    console.log('GeneDiet AI initialized');
}

function setupEventListeners() {
    // Login Form
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }

    // Prediction Form
    const predictionForm = document.getElementById('predictionForm');
    if (predictionForm) {
        predictionForm.addEventListener('submit', handlePrediction);
    }

    // Mobile Menu
    window.addEventListener('scroll', () => {
        const navbar = document.getElementById('navbar');
        if (navbar) {
            if (window.scrollY > 50) navbar.classList.add('scrolled');
            else navbar.classList.remove('scrolled');
        }
    });
}

// Navigation & Scrolling
function scrollToSection(sectionId) {
    const element = document.getElementById(sectionId);
    if (element) {
        element.scrollIntoView({ behavior: 'smooth' });
    }
}

function setupScrollObserver() {
    // Simple intersection observer for fade-ins
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('section').forEach(section => {
        observer.observe(section);
    });
}

function toggleMobileMenu() {
    const menu = document.getElementById('mobileMenu');
    if (menu) menu.classList.toggle('hidden');
}

function closeMobileMenu() {
    const menu = document.getElementById('mobileMenu');
    if (menu) menu.classList.add('hidden');
}

// Multi-step Form Logic
let currentStep = 1;

function nextStep(step) {
    // Validate current step
    if (!validateStep(currentStep)) return;

    // Animate transition
    const currentStepEl = document.querySelector(`.form-step[data-step="${currentStep}"]`);
    const nextStepEl = document.querySelector(`.form-step[data-step="${step}"]`);

    if (currentStepEl) currentStepEl.classList.remove('active');
    if (nextStepEl) nextStepEl.classList.add('active');

    // Update progress
    const nextProgress = document.querySelector(`.progress-step[data-step="${step}"]`);
    const currentProgress = document.querySelector(`.progress-step[data-step="${currentStep}"]`);

    if (nextProgress) nextProgress.classList.add('active');
    if (currentProgress) {
        currentProgress.classList.add('completed');
        currentProgress.classList.remove('active');
    }

    currentStep = step;
}

function prevStep(step) {
    const currentStepEl = document.querySelector(`.form-step[data-step="${currentStep}"]`);
    const prevStepEl = document.querySelector(`.form-step[data-step="${step}"]`);

    if (currentStepEl) currentStepEl.classList.remove('active');
    if (prevStepEl) prevStepEl.classList.add('active');

    const currentProgress = document.querySelector(`.progress-step[data-step="${currentStep}"]`);
    const prevProgress = document.querySelector(`.progress-step[data-step="${step}"]`);

    if (currentProgress) currentProgress.classList.remove('active');
    if (prevProgress) {
        prevProgress.classList.remove('completed');
        prevProgress.classList.add('active');
    }

    currentStep = step;
}

function validateStep(step) {
    let isValid = true;
    const currentStepEl = document.querySelector(`.form-step[data-step="${step}"]`);
    if (!currentStepEl) return true;

    const inputs = currentStepEl.querySelectorAll('input[required], select[required]');
    inputs.forEach(input => {
        if (!input.value) {
            isValid = false;
            input.classList.add('error'); // Assuming CSS has error class
            showToast(`Please fill out ${input.name || 'all fields'}`, 'error');
        } else {
            input.classList.remove('error');
        }
    });

    return isValid;
}

// Synthetic Data Generation
function calculateAge(dob) {
    if (!dob) return;
    const birthDate = new Date(dob);
    const today = new Date();
    let age = today.getFullYear() - birthDate.getFullYear();
    const m = today.getMonth() - birthDate.getMonth();
    if (m < 0 || (m === 0 && today.getDate() < birthDate.getDate())) {
        age--;
    }
    const ageInput = document.getElementById('age');
    if (ageInput) ageInput.value = age;
}

// Synthetic Data Generation
function generateSyntheticData(inputs) {
    // defaults (Healthy ranges)
    let profile = {
        name: inputs.name,
        age: parseInt(inputs.age),
        dob: inputs.dob,
        gender: parseInt(inputs.gender),
        height: parseFloat(inputs.height),
        weight: parseFloat(inputs.weight),
        family_history: parseInt(inputs.family_history || '0'),
        diabetes_history: parseInt(inputs.diabetes || '0'),
        hypertension_history: parseInt(inputs.hypertension || '0'),

        // Biomarkers (Default Healthy)
        hemoglobin: inputs.gender === '1' ? 15.0 : 13.5, // Male vs Female avg
        fetal_hemoglobin: 0.5,
        rdw_cv: 13.0,
        serum_ferritin: 150.0,
        brca1_expression: 0.3, // Normal
        p53_mutation: 0,
        sweat_chloride: 20.0,
        sickled_rbc_percent: 0.0,
        il6_level: 2.0,

        // UI Helpers
        bmi: (inputs.weight / Math.pow(inputs.height / 100, 2)).toFixed(1),
        lifestyle_score: 'Balanced'
    };

    // Helper to add random variance (noise)
    const noise = (val, range = 0.1) => {
        const variance = val * range;
        return parseFloat((val + (Math.random() * variance * 2 - variance)).toFixed(2));
    };

    // 1. Determine Target Disease Profile based on Inputs
    let target = 'Healthy';

    /* --- STRICT LIFESTYLE RULES (User Request) --- */
    const sleepHours = parseFloat(inputs.sleep);

    const isHealthyDiet = ['balanced', 'vegan', 'keto'].includes(inputs.diet_habits);
    const isHealthySleep = (sleepHours >= 5 && sleepHours <= 8);
    const isSedentary = inputs.physical_activity === 'sedentary';

    const isHealthyLifestyle = isHealthyDiet && isHealthySleep && !isSedentary;
    const isModerateLifestyle = isHealthyDiet && isHealthySleep && isSedentary;
    const isUnhealthyLifestyle = (inputs.diet_habits === 'fast_food' || !isHealthySleep || isSedentary) && !isModerateLifestyle;

    // Rule 1: Healthy Lifestyle
    if (isHealthyLifestyle) {
        target = 'Healthy Lifestyle';
    }
    // Rule 2: Moderate Lifestyle
    else if (isModerateLifestyle) {
        target = 'Moderate Lifestyle';
    }
    // Rule 3: Unhealthy Lifestyle
    else if (isUnhealthyLifestyle) {
        target = 'Unhealthy Lifestyle';
    }

    // Rule 3: Smoking or Alcohol -> Cancer Risk (High Priority)
    // "consuming either alcohol or smoking they may end up in cancer"
    else if (inputs.habits === 'alcohol' || inputs.habits === 'smoking' || inputs.habits === 'both') {
        target = 'Cancer';
    }

    /* --- EXISTING LOGIC (Fallback) --- */

    // Check for Anemia Risk (Dietary)
    else if (inputs.diet_habits === 'vegan' && inputs.gender === '0') {
        target = 'Anemia';
    }

    // Genetic / Age Factors
    else if (parseInt(inputs.age) > 45 && inputs.family_history === '1') {
        target = 'Cancer';
    }
    // Check for Genetic Specifics if Family History is explicitly checked
    else if (inputs.family_history === '1') {
        // If young and family history -> possibly Sickle Cell or CF or Anemia (genetic)
        if (parseInt(inputs.age) < 30) {
            // Randomly assign a genetic condition if not specified further
            // But let's use other implicit signals
            if (inputs.physical_activity === 'sedentary') {
                target = 'Sickle Cell'; // Fatigue/Pain limiting activity
            } else if (inputs.diet_habits === 'fast_food') {
                target = 'Cystic Fibrosis'; // Digestive issues correlation (loose logic)
            } else {
                target = Math.random() > 0.5 ? 'Sickle Cell' : 'Cystic Fibrosis';
            }
        } else {
            target = 'Cancer'; // Late onset genetic risk
        }
    }
    // General Lifestyle impact
    else if (inputs.diabetes === '1' || inputs.hypertension === '1') {
        // High inflammation profile
        profile.il6_level = 8.0;
    }

    console.log(`Targeting Profile: ${target}`);

    // 2. Apply Biomarker Adjustments based on Target
    switch (target) {
        case 'Healthy Lifestyle':
            profile.hemoglobin = inputs.gender === '1' ? noise(15.5, 0.05) : noise(13.5, 0.05);
            profile.fetal_hemoglobin = noise(0.5, 0.1);
            profile.rdw_cv = noise(12.5, 0.05);
            profile.serum_ferritin = noise(100.0, 0.2);
            profile.sweat_chloride = noise(20.0, 0.2);
            profile.il6_level = noise(2.0, 0.2);
            profile.lifestyle_score = 'Optimal';
            break;

        case 'Moderate Lifestyle':
            profile.il6_level = noise(4.0, 0.2); // slight inflammation due to sedentary nature
            profile.lifestyle_score = 'Needs Improvement';
            break;

        case 'Unhealthy Lifestyle':
            profile.il6_level = noise(8.0, 0.2); // Inflammation
            profile.lifestyle_score = 'Needs Improvement';
            break;

        case 'Anemia':
            profile.hemoglobin = noise(9.5, 0.1);       // Low (<12)
            profile.serum_ferritin = noise(15.0, 0.2);  // Low (<30)
            profile.rdw_cv = noise(16.0, 0.1);          // High (>14.5)
            profile.lifestyle_score = 'Risk Detected';
            break;

        case 'Cancer':
            profile.brca1_expression = noise(0.8, 0.2); // Abnormal High/Low depending on type, assuming deviation
            profile.p53_mutation = 1;                   // Mutation Present
            profile.il6_level = noise(10.0, 0.2);       // High Inflammation
            profile.lifestyle_score = 'High Risk';
            break;

        case 'Sickle Cell':
            profile.sickled_rbc_percent = noise(3.5, 0.3); // High (>1%)
            profile.fetal_hemoglobin = noise(6.0, 0.2);    // High compensation
            profile.hemoglobin = noise(9.0, 0.1);          // Anemic
            profile.lifestyle_score = 'Genetic Risk';
            break;

        case 'Cystic Fibrosis':
            profile.sweat_chloride = noise(70.0, 0.2);     // High (>60)
            profile.il6_level = noise(8.0, 0.2);           // Inflammation
            profile.weight = profile.weight * 0.9;         // Tend to be underweight (UI update implicit)
            profile.bmi = (parseFloat(profile.bmi) * 0.9).toFixed(1);
            profile.lifestyle_score = 'Genetic Risk';
            break;

        case 'Healthy':
        default:
            // Add slight "unhealthy" variance if lifestyle is bad, but stay in normal range
            if (inputs.habits !== 'none' || inputs.physical_activity === 'sedentary') {
                profile.il6_level = noise(6.0, 0.1);
                profile.hemoglobin = inputs.gender === '1' ? noise(14.0) : noise(12.5);
                profile.lifestyle_score = 'Needs Improvement';
            } else {
                // Perfect Health
                profile.hemoglobin = inputs.gender === '1' ? noise(15.5, 0.05) : noise(13.5, 0.05);
                profile.fetal_hemoglobin = noise(0.5, 0.1);
                profile.rdw_cv = noise(12.5, 0.05);
                profile.serum_ferritin = noise(100.0, 0.2);
                profile.sweat_chloride = noise(20.0, 0.2);
                profile.il6_level = noise(2.0, 0.2);
                profile.lifestyle_score = 'Optimal';
            }
            break;
    }

    // Add noise to all other untouched fields to look 'organic'
    // (This is already done by initializing with specific values, 
    // but let's just ensure no perfect integers remain except p53)
    profile.hemoglobin = noise(profile.hemoglobin, 0.05);
    profile.serum_ferritin = noise(profile.serum_ferritin, 0.1);

    return profile;
}

// Form Submission & Analysis
async function handlePrediction(e) {
    e.preventDefault();

    // Final validation
    if (!validateStep(currentStep)) return;

    const formData = new FormData(e.target);
    const rawInputs = Object.fromEntries(formData.entries());

    // Show Loading with Synthetic Data Steps
    const loader = document.getElementById('loadingOverlay');
    const loadText = document.getElementById('loadingText');
    const loadBar = document.getElementById('loadingBar');

    if (loader) loader.classList.remove('hidden');

    const steps = [
        { msg: "Generating synthetic genome...", time: 1000 },
        { msg: "Mapping family history...", time: 2000 },
        { msg: "Analyzing lifestyle factors...", time: 1500 },
        { msg: "Running XGBoost models...", time: 1500 }
    ];

    let totalTime = 0;

    // Animate loader text
    steps.forEach((step, i) => {
        setTimeout(() => {
            if (loadText) loadText.innerText = step.msg;
            if (loadBar) loadBar.style.width = `${((i + 1) / steps.length) * 100}%`;
        }, totalTime);
        totalTime += step.time;
    });

    // Generate Data
    const syntheticProfile = generateSyntheticData(rawInputs);
    // Needed by diet recommender logic later
    userProfile = { ...rawInputs, ...syntheticProfile };

    // Wait for animations then fetch
    setTimeout(async () => {
        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(syntheticProfile)
            });

            const result = await response.json();

            if (response.ok && result.success) {
                // Apply Lifestyle diagnosis based on user metrics
                const sleepHours = parseFloat(userProfile.sleep);
                const isHealthyDiet = ['balanced', 'vegan', 'keto'].includes(userProfile.diet_habits);
                const isHealthySleep = (sleepHours >= 5 && sleepHours <= 8);
                const isSedentary = userProfile.physical_activity === 'sedentary';

                const isHealthyLifestyle = isHealthyDiet && isHealthySleep && !isSedentary;
                const isModerateLifestyle = isHealthyDiet && isHealthySleep && isSedentary;
                const isUnhealthyLifestyle = (userProfile.diet_habits === 'fast_food' || !isHealthySleep || isSedentary) && !isModerateLifestyle;

                if (isHealthyLifestyle) {
                    result.prediction.primary_diagnosis = 'Healthy Lifestyle';
                    result.prediction.summary = "Great news! You have a low risk profile. Maintaining your current lifestyle is recommended." +
                        (userProfile.family_history === '1' ? " However, since you have a family history, you might have chances of related conditions in the future, so keep maintaining your current lifestyle pattern." : "");
                } else if (isModerateLifestyle) {
                    result.prediction.primary_diagnosis = 'Moderate Lifestyle';
                    result.prediction.summary = "You have a generally healthy background, but your low physical activity increases your risk slightly. We suggest you to have moderate or active physical activity." +
                        (userProfile.family_history === '1' ? " Additionally, since you have a family history, you might have chances of related conditions in the future." : "");
                } else if (isUnhealthyLifestyle) {
                    result.prediction.primary_diagnosis = 'Unhealthy Lifestyle';
                    result.prediction.summary = "You have to adapt to a healthy lifestyle because your current lifestyle pattern is bad/poor." +
                        (userProfile.family_history === '1' ? " Additionally, since you have a family history, you might have chances of related conditions in the future." : "");
                }

                // Store global risk scores for later use in diet recommendations
                window.lastRiskScores = result.prediction.risk_scores;
                renderResults(result.prediction, syntheticProfile);

                // Save to History (new)
                const userId = sessionStorage.getItem('user_id');
                if (userId) {
                    fetch('/api/history', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            user_id: userId,
                            patient_name: syntheticProfile.name || 'Patient',
                            date: new Date().toLocaleDateString('en-GB'),
                            diagnosis: result.prediction.primary_diagnosis,
                            risk_level: (result.prediction.primary_diagnosis === 'Healthy') ? 'Low' : (result.prediction.confidence > 0.7 ? 'High' : 'Moderate'),
                            risk_score: result.prediction.confidence * 100,
                            details: {
                                profile: syntheticProfile,
                                prediction: result.prediction
                            }
                        })
                    }).catch(err => console.error("Failed to save history", err));
                }

            } else {
                showToast(result.error || 'Prediction failed', 'error');
            }
        } catch (error) {
            console.error(error);
            showToast('Network error - ensuring demo mode', 'error');
            // Fallback for demo if backend fails
            const demoRisk = { "Healthy": 85, "Diabetes": 10, "Hypertension": 5 };
            window.lastRiskScores = demoRisk;
            renderResults({
                primary_diagnosis: "Healthy (Demo)",
                confidence: 0.85,
                risk_scores: demoRisk,
                interpretation: { "Healthy": { recommendation: "Keep it up!", clinical_significance: "No issues." } }
            }, syntheticProfile);
        } finally {
            if (loader) loader.classList.add('hidden');
        }
    }, totalTime + 500);
}


function renderResults(prediction, profile) {
    document.getElementById('formContainer').style.display = 'none';
    const resultsDiv = document.getElementById('results');
    resultsDiv.classList.remove('hidden');
    resultsDiv.classList.add('animate-slideUp');

    // Get User Details
    const name = profile.name || sessionStorage.getItem('user_name') || 'Patient';
    let dob = profile.dob || sessionStorage.getItem('user_dob') || 'Not on file';
    if (dob !== 'Not on file' && /^\d{4}-\d{2}-\d{2}$/.test(dob)) {
        const [y, m, d] = dob.split('-');
        dob = `${d}/${m}/${y}`;
    }
    const age = (profile.age !== undefined && profile.age !== null && !isNaN(profile.age)) ? profile.age : sessionStorage.getItem('user_age');
    const date = new Date().toLocaleDateString('en-GB'); // DD/MM/YYYY format like image

    // Determine Status Logic
    const riskScore = prediction.confidence * 100;
    let status = 'LOW RISK';
    let statusClass = 'risk-low';

    if (prediction.primary_diagnosis === 'Unhealthy Lifestyle') {
        status = 'HIGH RISK';
        statusClass = 'risk-high';
    } else if (prediction.primary_diagnosis === 'Moderate Lifestyle') {
        status = 'MODERATE RISK';
        statusClass = 'risk-moderate';
    } else if (prediction.primary_diagnosis !== 'Healthy' && prediction.primary_diagnosis !== 'Healthy Lifestyle' && prediction.primary_diagnosis !== 'Healthy (Demo)') {
        if (riskScore > 70) {
            status = 'HIGH RISK';
            statusClass = 'risk-high';
        } else {
            status = 'MODERATE RISK';
            statusClass = 'risk-moderate';
        }
    }

    // Build Risk Factors List
    let riskListHtml = '';
    const sortedRisks = Object.entries(prediction.risk_scores).sort(([, a], [, b]) => b - a);

    // Add top 3 risks as factors if significant
    sortedRisks.slice(0, 3).forEach(([disease, score]) => {
        if (score > 15) { // Threshold
            riskListHtml += `<li>Elevated risk of ${disease} (${score.toFixed(1)}%)</li>`;
        }
    });

    if (profile.bmi > 25) riskListHtml += `<li>Overweight (BMI: ${profile.bmi})</li>`;
    if (profile.family_history === 1) riskListHtml += `<li>Family History of Genetic Conditions</li>`;
    if (profile.diabetes_history === 1) {
        riskListHtml += `<li>Family History of Diabetes</li>`;
        riskListHtml += `<li>Family history of diabetes increases the chances of being a diabetic patient in the future.</li>`;
    }
    if (profile.hypertension_history === 1) riskListHtml += `<li>Family History of Hypertension</li>`;
    if (profile.lifestyle_score !== 'Optimal') riskListHtml += `<li>Lifestyle factors need improvement</li>`;

    // Clinical Insights
    const topRisk = sortedRisks[0][0];
    const interpretation = (prediction.interpretation && prediction.interpretation[topRisk])
        ? prediction.interpretation[topRisk].clinical_significance
        : "Standard metabolic profile.";

    const recommendation = (prediction.interpretation && prediction.interpretation[topRisk])
        ? prediction.interpretation[topRisk].recommendation
        : "Maintain rigorous health screening.";

    // Render HTML directly into results div (Replacing old layout)
    resultsDiv.innerHTML = `
        <div class="medical-report-container" id="printableReport">
            <!-- Header -->
            <div class="report-header">
                <div class="report-logo">GeneDietAI</div>
                <div class="report-icon">
                    <svg viewBox="0 0 24 24" fill="currentColor">
                        <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
                        <path d="M0 0h24v24H0z" fill="none"/>
                        <polyline points="0 12 5 12 8 5 12 18 16 9 20 12 24 12" fill="none" stroke="white" stroke-width="2" style="mix-blend-mode: overlay;"/>
                    </svg>
                </div>
            </div>

            <!-- Patient Info -->
            <div class="patient-info-grid">
                <div class="patient-info-row">
                    <span class="info-label">Patient Name:</span>
                    <span class="info-value">${name}</span>
                </div>
                <div class="patient-info-row">
                    <span class="info-label">Date of Birth:</span>
                    <span class="info-value">${dob}</span>
                </div>
                <div class="patient-info-row">
                    <span class="info-label">Age:</span>
                    <span class="info-value">${age} Years</span>
                </div>
                <div class="patient-info-row">
                    <span class="info-label">Report Date:</span>
                    <span class="info-value">${date}</span>
                </div>
                <!-- Added Physiological Metrics -->
                <div class="patient-info-row">
                    <span class="info-label">Gender:</span>
                    <span class="info-value">${profile.gender === 1 ? 'Male' : 'Female'}</span>
                </div>
                <div class="patient-info-row">
                    <span class="info-label">Height:</span>
                    <span class="info-value">${profile.height} cm</span>
                </div>
                <div class="patient-info-row">
                    <span class="info-label">Weight:</span>
                    <span class="info-value">${profile.weight.toFixed(1)} kg</span>
                </div>
            </div>

            <!-- Status Banner -->
            <div class="status-banner ${statusClass}">
                HEALTH STATUS: ${status}
            </div>

            <!-- Health Summary Module -->
            <div class="health-summary-panel">
                <h3>📋 Health Summary</h3>
                <p>${prediction.summary || "Summary not available."}</p>
            </div>

            <!-- Key Risk Factors -->
            <div class="report-section">
                <h3>KEY RISK FACTORS (Impact Analysis):</h3>
                <div class="chart-container" style="position: relative; height: 300px; width: 100%; margin-bottom: 20px;">
                     <canvas id="featureImportanceChart"></canvas>
                </div>
                <ul class="report-list">
                    ${riskListHtml || '<li>No significant risk factors identified.</li>'}
                </ul>
            </div>

            <!-- Clinical Insights -->
            <div class="report-section">
                <h3>CLINICAL INSIGHTS:</h3>
                <ul class="report-list">
                    <li>Primary Analysis: ${prediction.primary_diagnosis}</li>
                    <li>Confidence Level: ${prediction.confidence.toFixed(2) * 100}%</li>
                    <li>${interpretation}</li>
                    ${profile.il6_level > 5 ? '<li>Elevated inflammatory markers detected.</li>' : ''}
                </ul>
            </div>

            <!-- Action Plan -->
            <div class="report-section">
                <h3>ACTION PLAN:</h3>
                <ul class="report-list">
                    <li>${recommendation}</li>
                    <li>Schedule follow-up specific to ${topRisk}.</li>
                    <li>Monitor biomarkers associated with ${topRisk}.</li>
                </ul>
            </div>

            <!-- Diet (Placeholder until Diet Generated) -->
            <div class="report-section">
                <h3>RECOMMENDED PERSONALISED DIET:</h3>
                <ul class="report-list" id="reportDietList">
                    <li>(Generate diet plan below to populate this section)</li>
                </ul>
            </div>
        </div>

        <!-- Action Buttons (No Print) -->
        <div style="display: flex; gap: 20px; justify-content: center; margin-top: 40px;" class="no-print">
            <button class="btn btn-primary btn-glow" onclick="getDietRecommendations()">
                Generate Detailed Diet Plan
            </button>
             <button id="btnDownloadReport" class="btn btn-secondary" onclick="handlePrintRequest()" style="opacity: 0.5; cursor: not-allowed;">
                Download PDF (Select Diet First)
            </button>
             <button class="btn btn-outline" onclick="resetForm()">
                New Assessment
            </button>
        </div>
    `;

    // Reset selection state
    window.hasSelectedDiet = false;


    // Add specific no-print style for buttons
    const style = document.createElement('style');
    style.innerHTML = `@media print { .no-print { display: none !important; } }`;
    document.head.appendChild(style);

    // Draw Charts
    requestAnimationFrame(() => {
        renderRiskChart(prediction.risk_scores);
        if (prediction.feature_importance) {
            renderFeatureImportance(prediction.feature_importance);
        }
    });
}

function renderFeatureImportance(features) {
    const canvas = document.getElementById('featureImportanceChart');
    if (!canvas) return;

    if (window.featureChartInstance) window.featureChartInstance.destroy();

    // Top 8 features (reverse order for horizontal bar chart)
    const topFeatures = features.slice(0, 8);
    const labels = topFeatures.map(f => f.Feature);
    const data = topFeatures.map(f => f.Importance);

    const ctx = canvas.getContext('2d');
    window.featureChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Features Impact',
                data: data,
                backgroundColor: 'rgba(54, 162, 235, 0.7)',
                borderColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            indexAxis: 'y', // Horizontal bars
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: 'rgba(0,0,0,0.05)' }
                },
                y: {
                    grid: { display: false }
                }
            },
            plugins: {
                legend: { display: false },
                title: { display: true, text: 'Top Contributing Factors' }
            }
        }
    });
}

function getBMIStatus(bmi) {
    if (bmi < 18.5) return "Underweight";
    if (bmi < 25) return "Normal";
    if (bmi < 30) return "Overweight";
    return "Obese";
}

function renderRiskChart(riskScores) {
    const canvas = document.getElementById('riskChartCanvas');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (riskChartInstance) riskChartInstance.destroy();

    const labels = Object.keys(riskScores);
    const data = Object.values(riskScores);

    riskChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Risk Probability (%)',
                data: data,
                backgroundColor: data.map(s => {
                    if (s > 70) return '#EF4444'; // Red - High
                    if (s > 30) return '#F59E0B'; // Yellow - Moderate
                    return '#10B981'; // Green - Low
                }),
                borderColor: data.map(s => {
                    if (s > 70) return '#EF4444';
                    if (s > 30) return '#F59E0B';
                    return '#10B981';
                }),
                borderWidth: 1,
                borderRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: { legend: { display: false } },
            scales: {
                x: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#bbb' },
                    max: 100
                },
                y: {
                    ticks: { color: '#fff' },
                    grid: { display: false }
                }
            }
        }
    });
}

async function getDietRecommendations() {
    scrollToSection('diet');
    const dietSection = document.getElementById('diet');
    if (dietSection) dietSection.classList.remove('hidden');

    const prefs = {
        dietary_restriction: document.getElementById('dietary_preference')?.value || 'any',
        activity_level: document.getElementById('activity_level')?.value || 'moderate'
    };

    // Ensure we have risk scores
    const riskScores = window.lastRiskScores || {};

    try {
        const response = await fetch('/api/recommend-diet', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                risk_scores: riskScores,
                user_profile: { ...userProfile, ...prefs },
                feedback_score: 0.5
            })
        });

        const diets = await response.json();
        renderDietCards(diets.recommendations || diets); // Handle both {recommendations: []} and [] formats if API varies
    } catch (e) {
        console.error(e);
        showToast("Error loading diet plans", 'error');
    }
}

function renderDietCards(diets) {
    const reportListCtx = document.getElementById('reportDietList');

    // If we are in "Report Mode" (professional view)
    if (reportListCtx) {
        // Initially show instruction
        reportListCtx.innerHTML = '<li><em>Please review the recommended diets below and select one to generate your personalized plan.</em></li>';

        // Check if we have an external container
        let dietCardsContainer = document.getElementById('dietCardsExternal');
        if (!dietCardsContainer) {
            const resultsDiv = document.getElementById('results');
            dietCardsContainer = document.createElement('div');
            dietCardsContainer.id = 'dietCardsExternal';
            dietCardsContainer.className = 'diet-grid no-print';
            dietCardsContainer.style.marginTop = '40px';
            resultsDiv.appendChild(dietCardsContainer);
        }

        if (!Array.isArray(diets)) diets = [diets];

        dietCardsContainer.innerHTML = '';
        diets.forEach((diet, i) => {
            const card = document.createElement('div');
            card.className = 'diet-card';
            card.innerHTML = `
                <div class="diet-header">
                    <h3>${diet.name || 'Personalized Diet'}</h3>
                    <span class="diet-score">${Math.round((diet.match_score || 0.9) * 100)}% Match</span>
                </div>
                
                <!-- Why This Diet Module -->
                <div class="diet-why-module">
                    <strong>✨ Why This Diet?</strong>
                    <p>${diet.explanation || diet.description}</p>
                </div>

                <p style="opacity: 0.8; font-size: 0.9em;">${diet.description || 'A healthy diet plan catered to your genetic profile.'}</p>
                
                <div style="margin-top:1rem;">
                    <button class="btn btn-sm btn-primary" onclick="viewMealPlan('${diet.key || 'balanced'}', '${diet.name || 'Personalized Diet'}', '${(diet.description || '').replace(/'/g, "\\'")}')">View Plan</button>
                </div>
            `;
            dietCardsContainer.appendChild(card);
        });

        setupTiltEffect();
        return;
    }

    // Fallback to original behavior if not in report mode
    const container = document.getElementById('dietResults');
    if (!container) return;

    container.innerHTML = '';

    // Handle if diets is not an array (fallback)
    if (!Array.isArray(diets)) {
        diets = [diets];
    }

    diets.forEach((diet, i) => {
        const card = document.createElement('div');
        card.className = 'diet-card';
        card.innerHTML = `
            <div class="diet-header">
                <h3>${diet.name || 'Personalized Diet'}</h3>
                <span class="diet-score">${Math.round((diet.match_score || 0.9) * 100)}% Match</span>
            </div>

             <!-- Why This Diet Module -->
            <div class="diet-why-module">
                <strong>✨ Why This Diet?</strong>
                <p>${diet.explanation || diet.description}</p>
            </div>

            <p style="opacity: 0.8; font-size: 0.9em;">${diet.description || 'A healthy diet plan catered to your genetic profile.'}</p>

            <div style="margin-top:1rem;">
                <button class="btn btn-sm btn-primary" onclick="viewMealPlan('${diet.key || 'balanced'}', '${diet.name || 'Personalized Diet'}')">View Plan</button>
            </div>
        `;
        container.appendChild(card);
    });
    setupTiltEffect();
}

async function viewMealPlan(dietKey, dietName, dietDesc) {
    const container = document.getElementById('mealPlan');
    if (!container) return;

    container.classList.remove('hidden');
    container.innerHTML = `
        <div class="processing-indicator">
            <div class="loader-core"></div>
            <p>Generating 7-Day Meal Plan for ${dietName}...</p>
        </div>
    `;
    container.scrollIntoView({ behavior: 'smooth' });

    try {
        const response = await fetch('/api/meal-plan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ diet_key: dietKey, days: 7 })
        });

        if (!response.ok) throw new Error('Failed to fetch plan');

        const data = await response.json();
        const plan = data.meal_plan;

        // Update REPORT LIST to show ONLY selected diet
        const reportListCtx = document.getElementById('reportDietList');
        if (reportListCtx) {
            reportListCtx.innerHTML = `
                <li><strong>${dietName}:</strong> ${dietDesc || 'Selected personalized plan.'}</li>
             `;
        }

        // Enable Print Button
        window.hasSelectedDiet = true;
        const printBtn = document.getElementById('btnDownloadReport');
        if (printBtn) {
            printBtn.style.opacity = '1';
            printBtn.style.cursor = 'pointer';
            printBtn.innerText = 'Download PDF';
            printBtn.classList.add('btn-glow'); // visual cue
            showToast('Diet Plan updated in Report.', 'success');
        }

        let html = `
            <div class="meal-plan-header">
                <h3>📅 7-Day Protocol: ${dietName}</h3>
                <button class="btn btn-sm btn-outline" onclick="document.getElementById('mealPlan').classList.add('hidden')">Close</button>
            </div>
            <div class="meal-plan-grid">
        `;

        // Check availability of snacks across the week
        let hasSnacks = false;
        for (const meals of Object.values(plan)) {
            if (meals.snack && meals.snack !== '-' && meals.snack !== '') {
                hasSnacks = true;
                break;
            }
        }

        // Render each day
        let weeklyTableHtml = `
            <div class="printable-meal-plan" style="margin-top:20px; border-top: 1px solid #ccc; padding-top:20px;">
                <h3>Weekly Meal Protocol: ${dietName}</h3>
                <table style="width:100%; border-collapse: collapse; margin-top:10px; font-size: 0.9rem;">
                    <thead>
                        <tr style="background:#f0f0f0; border-bottom:2px solid #333;">
                            <th style="padding:8px; text-align:left;">Day</th>
                            <th style="padding:8px; text-align:left;">Breakfast</th>
                            <th style="padding:8px; text-align:left;">Lunch</th>
                            <th style="padding:8px; text-align:left;">Dinner</th>
                            ${hasSnacks ? '<th style="padding:8px; text-align:left;">Snack</th>' : ''}
                        </tr>
                    </thead>
                    <tbody>
        `;

        for (const [day, meals] of Object.entries(plan)) {
            weeklyTableHtml += `
                <tr style="border-bottom:1px solid #eee;">
                     <td style="padding:8px; font-weight: bold;">${day.charAt(0).toUpperCase() + day.slice(1)}</td>
                     <td style="padding:8px;">${meals.breakfast || '-'}</td>
                     <td style="padding:8px;">${meals.lunch || '-'}</td>
                     <td style="padding:8px;">${meals.dinner || '-'}</td>
                     ${hasSnacks ? `<td style="padding:8px;">${meals.snack || '-'}</td>` : ''}
                </tr>
            `;

            html += `
                <div class="day-card">
                    <h4 class="day-title">${day.charAt(0).toUpperCase() + day.slice(1)}</h4>
                    <div class="day-meals">
                        <div class="meal-row">
                            <span class="meal-icon">🌅</span>
                            <span class="meal-content">${meals.breakfast || 'Overview'}</span>
                        </div>
                        <div class="meal-row">
                            <span class="meal-icon">☀️</span>
                            <span class="meal-content">${meals.lunch || 'Balanced Meal'}</span>
                        </div>
                        <div class="meal-row">
                            <span class="meal-icon">🌙</span>
                            <span class="meal-content">${meals.dinner || 'Light Meal'}</span>
                        </div>
                        ${meals.snack ? `
                        <div class="meal-row snack-row">
                            <span class="meal-icon">🍎</span>
                            <span class="meal-content">${meals.snack}</span>
                        </div>` : ''}
                    </div>
                </div>
            `;
        }

        weeklyTableHtml += `</tbody></table></div>`;

        html += '</div>';

        // Add specific CSS for this section from main UI perspective
        const style = document.createElement('style');
        style.innerHTML = `
            .meal-plan-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin-top: 20px; }
            .day-card { background: rgba(255,255,255,0.03); border-radius: 16px; padding: 20px; border: 1px solid rgba(255,255,255,0.05); }
            .day-title { color: var(--accent-cyan); margin-bottom: 15px; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 8px; }
            .meal-row { display: flex; gap: 10px; margin-bottom: 10px; font-size: 0.9rem; align-items: start; }
            .snack-row { opacity: 0.7; font-size: 0.85rem; }
            .meal-plan-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
        `;

        // Render UI
        container.innerHTML = html;
        container.appendChild(style);

        // Render PRINTABLE section into the report container
        const reportContainer = document.querySelector('.medical-report-container');
        if (reportContainer) {
            // Check if we already have a plan container
            let planCtx = document.getElementById('reportMealPlan');
            if (!planCtx) {
                planCtx = document.createElement('div');
                planCtx.id = 'reportMealPlan';
                planCtx.className = 'report-section';
                reportContainer.appendChild(planCtx);
            }
            planCtx.innerHTML = weeklyTableHtml;
        }

    } catch (e) {
        console.error(e);
        container.innerHTML = `
            <div class="error-message">
                <p>⚠️ Could not load meal plan. Using offline demo.</p>
                <button class="btn btn-primary" onclick="renderDemoMealPlan('${dietName}')">Load Demo</button>
            </div>
        `;
    }
}

function renderDemoMealPlan(dietName) {
    const container = document.getElementById('mealPlan');
    container.innerHTML = `
        <div class="meal-plan-header">
            <h3>Example Plan: ${dietName}</h3>
             <button class="btn btn-sm btn-outline" onclick="document.getElementById('mealPlan').classList.add('hidden')">Close</button>
        </div>
        <div class="meal-plan-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 15px;">
            <div class="day-card" style="background:rgba(255,255,255,0.05); padding:15px; border-radius:12px;">
                <h4>Monday</h4><p>Oatmeal, Grilled Chicken Salad, Salmon</p>
            </div>
            <div class="day-card" style="background:rgba(255,255,255,0.05); padding:15px; border-radius:12px;">
                <h4>Tuesday</h4><p>Eggs, Quinoa Bowl, Stir Fry</p>
            </div>
             <div class="day-card" style="background:rgba(255,255,255,0.05); padding:15px; border-radius:12px;">
                <h4>Wednesday</h4><p>Smoothie, Turkey Wrap, Pasta</p>
            </div>
        </div>
    `;
}

function showToast(msg, type = 'info') {
    const toast = document.getElementById('toast');
    if (!toast) return;

    toast.className = `toast ${type} show`;
    toast.innerText = msg;
    setTimeout(() => {
        toast.classList.remove('show');
        toast.classList.add('hidden');
    }, 3000);
}

function setupTiltEffect() {
    if (typeof VanillaTilt !== 'undefined') {
        const elements = document.querySelectorAll(".feature-card, .diet-card");
        if (elements.length > 0) {
            VanillaTilt.init(elements, {
                max: 10, speed: 400, glare: true, "max-glare": 0.2
            });
        }
    }
}

function setupCounterAnimation() {
    // Optional: Add counter animations if needed
}

function downloadReport() {
    // Simple print as PDF
    window.print();
}


function handlePrintRequest() {
    if (window.hasSelectedDiet) {
        window.print();
    } else {
        showToast("Please select specific Diet Plan to include it in the report before downloading.", "error");

        // Guide user
        const dietSec = document.getElementById('diet');
        const resultsSec = document.getElementById('results');

        if (dietSec && !dietSec.classList.contains('hidden')) {
            dietSec.scrollIntoView({ behavior: 'smooth' });
        } else if (resultsSec && !resultsSec.classList.contains('hidden')) {
            // If recommendations haven't been generated yet
            getDietRecommendations();
        }
    }
}

function resetForm() {
    // Hide results and diet sections
    const resultsDiv = document.getElementById('results');
    const dietSection = document.getElementById('diet');
    const formContainer = document.getElementById('formContainer');

    if (resultsDiv) {
        resultsDiv.classList.add('hidden');
        resultsDiv.classList.remove('animate-slideUp');
    }
    if (dietSection) dietSection.classList.add('hidden');

    // Show form
    if (formContainer) {
        formContainer.style.display = 'block';
    }

    // Reset to Step 1 - Personal Details
    currentStep = 1;
    document.querySelectorAll('.form-step').forEach(el => el.classList.remove('active'));
    document.querySelector('.form-step[data-step="1"]').classList.add('active');

    document.querySelectorAll('.progress-step').forEach(el => {
        el.classList.remove('active', 'completed');
        if (el.dataset.step === '1') el.classList.add('active');
    });

    // Reset selection states
    window.hasSelectedDiet = false;
    const externalCards = document.getElementById('dietCardsExternal');
    if (externalCards) externalCards.remove();

    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}
