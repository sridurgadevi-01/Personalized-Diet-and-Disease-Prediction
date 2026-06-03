"""
Personalized Diet Recommendation Module
Uses Contextual Multi-Armed Bandit for adaptive diet recommendations
"""

import numpy as np
import pandas as pd
from collections import defaultdict
import random
import json
import os


class DietDatabase:
    """
    Database of diet options with nutritional information.
    Organized by dietary restrictions and health goals.
    """
    
    def __init__(self):
        self.diets = self._initialize_diets()
        
    def _initialize_diets(self):
        """Initialize comprehensive diet database"""
        diets = {
            # Heart-healthy diets (for cardiovascular risk)
            'mediterranean': {
                'name': 'Mediterranean Diet',
                'description': 'Rich in olive oil, fish, whole grains, fruits, and vegetables',
                'suitable_for': ['heart_health', 'diabetes', 'weight_loss', 'general_wellness'],
                'restrictions': ['vegetarian_friendly'],
                'meals': {
                    'breakfast': ['Greek yogurt with honey and walnuts', 'Whole grain toast with avocado', 'Fresh fruit salad'],
                    'lunch': ['Grilled fish with olive oil', 'Mediterranean salad with feta', 'Hummus with vegetables'],
                    'dinner': ['Baked salmon with herbs', 'Grilled chicken with quinoa', 'Vegetable stew with beans'],
                    'snacks': ['Mixed nuts', 'Fresh fruits', 'Olives']
                },
                'nutritional_focus': {
                    'omega_3': 'high',
                    'fiber': 'high',
                    'antioxidants': 'high',
                    'saturated_fat': 'low',
                    'sodium': 'moderate'
                }
            },
            
            'dash': {
                'name': 'DASH Diet',
                'description': 'Dietary Approaches to Stop Hypertension - low sodium, rich in potassium',
                'suitable_for': ['hypertension', 'heart_health', 'kidney_health'],
                'restrictions': ['vegetarian_friendly'],
                'meals': {
                    'breakfast': ['Oatmeal with berries', 'Low-fat milk with whole grain cereal', 'Banana smoothie'],
                    'lunch': ['Grilled chicken salad', 'Turkey sandwich on whole wheat', 'Vegetable soup'],
                    'dinner': ['Lean beef stir-fry', 'Baked fish with brown rice', 'Bean and vegetable curry'],
                    'snacks': ['Unsalted nuts', 'Low-fat yogurt', 'Fresh vegetables']
                },
                'nutritional_focus': {
                    'sodium': 'very_low',
                    'potassium': 'high',
                    'magnesium': 'high',
                    'calcium': 'high',
                    'fiber': 'high'
                }
            },
            
            # Iron-rich diets (for anemia)
            'iron_rich': {
                'name': 'Iron-Rich Diet',
                'description': 'High in iron and vitamin C to enhance absorption',
                'suitable_for': ['anemia', 'iron_deficiency', 'fatigue'],
                'restrictions': ['non_vegetarian'],
                'meals': {
                    'breakfast': ['Fortified cereal with orange juice', 'Spinach omelet', 'Iron-enriched toast'],
                    'lunch': ['Lean red meat with leafy greens', 'Lentil soup', 'Chicken liver salad'],
                    'dinner': ['Beef steak with broccoli', 'Shellfish pasta', 'Lamb chops with spinach'],
                    'snacks': ['Dried apricots', 'Pumpkin seeds', 'Dark chocolate']
                },
                'nutritional_focus': {
                    'iron': 'very_high',
                    'vitamin_c': 'high',
                    'vitamin_b12': 'high',
                    'folic_acid': 'high',
                    'protein': 'high'
                }
            },
            
            'vegetarian_iron': {
                'name': 'Vegetarian Iron-Boost Diet',
                'description': 'Plant-based iron sources with vitamin C for absorption',
                'suitable_for': ['anemia', 'iron_deficiency', 'vegetarian'],
                'restrictions': ['vegetarian'],
                'meals': {
                    'breakfast': ['Fortified oatmeal with strawberries', 'Tofu scramble with bell peppers', 'Spinach smoothie'],
                    'lunch': ['Lentil and spinach curry', 'Quinoa bowl with chickpeas', 'Bean burrito with salsa'],
                    'dinner': ['Tofu stir-fry with bok choy', 'Black bean tacos', 'Kidney bean chili'],
                    'snacks': ['Trail mix with dried fruits', 'Edamame', 'Hummus with vitamin C-rich peppers']
                },
                'nutritional_focus': {
                    'iron': 'high',
                    'vitamin_c': 'very_high',
                    'protein': 'moderate',
                    'fiber': 'high',
                    'b_vitamins': 'moderate'
                }
            },
            
            # Anti-cancer diets
            'anti_inflammatory': {
                'name': 'Anti-Inflammatory Diet',
                'description': 'Rich in antioxidants and anti-inflammatory compounds',
                'suitable_for': ['cancer_prevention', 'inflammation', 'autoimmune'],
                'restrictions': ['vegetarian_friendly'],
                'meals': {
                    'breakfast': ['Berry smoothie with turmeric', 'Green tea with whole grain toast', 'Chia pudding'],
                    'lunch': ['Salmon with leafy greens', 'Colorful vegetable bowl', 'Mushroom soup'],
                    'dinner': ['Grilled fatty fish with cruciferous vegetables', 'Turmeric chicken', 'Vegetable curry'],
                    'snacks': ['Blueberries', 'Green tea', 'Raw almonds']
                },
                'nutritional_focus': {
                    'antioxidants': 'very_high',
                    'omega_3': 'high',
                    'fiber': 'high',
                    'cruciferous': 'high',
                    'processed_foods': 'very_low'
                }
            },
            
            # Sickle cell supportive diet
            'sickle_cell_support': {
                'name': 'Sickle Cell Supportive Diet',
                'description': 'High in folic acid, zinc, and hydration focus',
                'suitable_for': ['sickle_cell', 'blood_disorders'],
                'restrictions': ['vegetarian_friendly'],
                'meals': {
                    'breakfast': ['Fortified cereal with fruits', 'Egg and vegetable wrap', 'Smoothie with leafy greens'],
                    'lunch': ['Grilled chicken with spinach salad', 'Bean and rice bowl', 'Turkey sandwich with vegetables'],
                    'dinner': ['Fish with sweet potato', 'Lean meat with dark leafy vegetables', 'Lentil stew'],
                    'snacks': ['Oranges', 'Nuts and seeds', 'Yogurt with granola']
                },
                'nutritional_focus': {
                    'folic_acid': 'very_high',
                    'zinc': 'high',
                    'hydration': 'very_high',
                    'vitamin_e': 'high',
                    'l_glutamine': 'moderate'
                }
            },
            
            # Low glycemic diet (diabetes prevention)
            'low_glycemic': {
                'name': 'Low Glycemic Diet',
                'description': 'Foods that minimize blood sugar spikes',
                'suitable_for': ['diabetes', 'pre_diabetes', 'weight_management'],
                'restrictions': ['vegetarian_friendly'],
                'meals': {
                    'breakfast': ['Steel-cut oats with nuts', 'Greek yogurt with berries', 'Vegetable omelet'],
                    'lunch': ['Grilled chicken with quinoa', 'Lentil soup with vegetables', 'Salmon salad'],
                    'dinner': ['Fish with non-starchy vegetables', 'Chicken with cauliflower rice', 'Bean stew'],
                    'snacks': ['Almonds', 'Cheese with vegetables', 'Apple with nut butter']
                },
                'nutritional_focus': {
                    'fiber': 'very_high',
                    'protein': 'high',
                    'complex_carbs': 'moderate',
                    'simple_sugars': 'very_low',
                    'healthy_fats': 'moderate'
                }
            },
            
            # General wellness
            'balanced_wellness': {
                'name': 'Balanced Wellness Diet',
                'description': 'Well-rounded nutrition for optimal health maintenance',
                'suitable_for': ['general_wellness', 'maintenance', 'prevention'],
                'restrictions': ['vegetarian_friendly'],
                'meals': {
                    'breakfast': ['Whole grain toast with eggs', 'Fruit smoothie with protein', 'Oatmeal with nuts'],
                    'lunch': ['Mixed salad with lean protein', 'Whole grain wrap with vegetables', 'Soup with whole grain bread'],
                    'dinner': ['Grilled protein with vegetables', 'Stir-fry with brown rice', 'Pasta with vegetable sauce'],
                    'snacks': ['Mixed fruits', 'Yogurt', 'Handful of nuts']
                },
                'nutritional_focus': {
                    'variety': 'high',
                    'moderation': 'key',
                    'whole_foods': 'high',
                    'processed_foods': 'low',
                    'hydration': 'high'
                }
            },
            
            # Vegan options
            'vegan_complete': {
                'name': 'Complete Vegan Diet',
                'description': 'Plant-based diet ensuring all nutritional needs are met',
                'suitable_for': ['vegan', 'plant_based', 'environmental'],
                'restrictions': ['vegan'],
                'meals': {
                    'breakfast': ['Fortified plant milk with granola', 'Tofu scramble', 'Smoothie with plant protein'],
                    'lunch': ['Buddha bowl with tempeh', 'Chickpea curry', 'Lentil soup with bread'],
                    'dinner': ['Tofu stir-fry with vegetables', 'Bean and vegetable casserole', 'Seitan with quinoa'],
                    'snacks': ['Nuts and seeds', 'Fresh fruits', 'Hummus with vegetables']
                },
                'nutritional_focus': {
                    'protein_combining': 'essential',
                    'b12_supplementation': 'recommended',
                    'iron': 'focus',
                    'omega_3': 'chia_flax_based',
                    'calcium': 'fortified_sources'
                }
            }
        }
        
        return diets
    
    def get_diet_by_health_condition(self, conditions):
        """Get suitable diets for given health conditions"""
        suitable_diets = []
        
        for diet_key, diet_info in self.diets.items():
            for condition in conditions:
                if condition in diet_info['suitable_for']:
                    suitable_diets.append({
                        'key': diet_key,
                        **diet_info
                    })
                    break
        
        return suitable_diets
    
    def get_all_diets(self):
        """Get all available diets"""
        return [{'key': k, **v} for k, v in self.diets.items()]


class ContextualBandit:
    """
    Contextual Multi-Armed Bandit for personalized diet recommendations.
    
    This class implements an adaptive learning mechanism that:
    - Leverages genetic risk scores, health goals, and body attributes
    - Continuously adapts recommendations based on user feedback
    - Balances exploration (trying new diets) and exploitation (using known preferences)
    """
    
    def __init__(self, n_arms=None, epsilon=0.1, learning_rate=0.1):
        """
        Initialize the contextual bandit.
        
        Parameters:
        -----------
        n_arms : int
            Number of diet options (arms)
        epsilon : float
            Exploration probability (0.1 = 10% exploration)
        learning_rate : float
            Learning rate for updating preferences
        """
        self.epsilon = epsilon
        self.learning_rate = learning_rate
        self.arm_values = defaultdict(lambda: defaultdict(float))
        self.arm_counts = defaultdict(lambda: defaultdict(int))
        self.feedback_history = []
        
    def _get_context_key(self, context):
        """Convert context to a hashable key"""
        if isinstance(context, dict):
            # Create a tuple of sorted key-value pairs
            return tuple(sorted(context.items()))
        return tuple(context)
    
    def select_arm(self, context, available_arms):
        """
        Select a diet (arm) based on context using epsilon-greedy strategy.
        
        Parameters:
        -----------
        context : dict
            User context (disease risk, preferences, etc.)
        available_arms : list
            List of available diet options
            
        Returns:
        --------
        selected_arm : dict
            Selected diet recommendation
        """
        context_key = self._get_context_key(context)
        
        # Epsilon-greedy exploration
        if random.random() < self.epsilon:
            # Explore: choose random arm
            return random.choice(available_arms)
        
        # Exploit: choose best known arm for this context
        best_arm = None
        best_value = -float('inf')
        
        for arm in available_arms:
            arm_key = arm['key']
            value = self.arm_values[context_key][arm_key]
            
            # Add optimistic bonus for unexplored arms (UCB-style)
            count = self.arm_counts[context_key][arm_key]
            if count == 0:
                value = float('inf')  # Prioritize unexplored arms
            else:
                # UCB bonus: sqrt(2 * log(total_tries) / arm_tries)
                total = sum(self.arm_counts[context_key].values())
                if total > 0:
                    ucb_bonus = np.sqrt(2 * np.log(total + 1) / (count + 1))
                    value += 0.5 * ucb_bonus
            
            if value > best_value:
                best_value = value
                best_arm = arm
        
        return best_arm if best_arm else random.choice(available_arms)
    
    def update(self, context, arm_key, reward):
        """
        Update arm values based on user feedback (reward).
        
        Parameters:
        -----------
        context : dict
            User context used for recommendation
        arm_key : str
            Key of the selected diet
        reward : float
            User feedback score (0-1 scale, 1 = positive, 0 = negative)
        """
        context_key = self._get_context_key(context)
        
        # Update count
        self.arm_counts[context_key][arm_key] += 1
        
        # Update value using incremental mean
        count = self.arm_counts[context_key][arm_key]
        current_value = self.arm_values[context_key][arm_key]
        
        # Incremental update with learning rate
        self.arm_values[context_key][arm_key] = current_value + \
            self.learning_rate * (reward - current_value)
        
        # Store feedback history
        self.feedback_history.append({
            'context': context,
            'arm': arm_key,
            'reward': reward
        })
    
    def get_arm_statistics(self, context):
        """Get statistics for all arms in given context"""
        context_key = self._get_context_key(context)
        
        stats = {}
        for arm_key in self.arm_values[context_key]:
            stats[arm_key] = {
                'value': self.arm_values[context_key][arm_key],
                'count': self.arm_counts[context_key][arm_key]
            }
        
        return stats


class PersonalizedDietRecommender:
    """
    Main diet recommendation system combining disease risk with bandit learning.
    
    Architecture:
    - Offline Phase: Uses genetic risk scores and health attributes
    - Online Phase: Adapts based on user feedback and preferences
    """
    
    def __init__(self):
        self.diet_db = DietDatabase()
        self.bandit = ContextualBandit(epsilon=0.15, learning_rate=0.1)
        self.disease_diet_mapping = {
            'Healthy': ['balanced_wellness', 'mediterranean'],
            'Iron Deficiency/Anemia': ['iron_rich', 'vegetarian_iron'],
            'Cancer Risk': ['anti_inflammatory', 'mediterranean'],
            'Sickle Cell Disease': ['sickle_cell_support', 'iron_rich'],
            'Cystic Fibrosis': ['balanced_wellness', 'dash']
        }
        
    def _build_context(self, disease_risks, user_profile):
        """
        Build context vector from disease risks and user profile.
        
        Parameters:
        -----------
        disease_risks : dict
            Disease risk probabilities from prediction model
        user_profile : dict
            User attributes (age, weight, preferences, etc.)
        """
        context = {
            'primary_risk': max(disease_risks, key=disease_risks.get),
            'age_group': self._categorize_age(user_profile.get('age', 30)),
            'activity_level': user_profile.get('activity_level', 'moderate'),
            'dietary_preference': user_profile.get('dietary_preference', 'any'),
            'health_goal': user_profile.get('health_goal', 'general_wellness')
        }
        
        # Add risk levels as binary features
        for disease, risk in disease_risks.items():
            risk_level = 'high' if risk > 50 else 'moderate' if risk > 30 else 'low'
            context[f'{disease.replace(" ", "_").replace("/", "_")}_risk'] = risk_level
        
        return context
    
    def _categorize_age(self, age):
        """Categorize age into groups"""
        if age < 18:
            return 'young'
        elif age < 35:
            return 'young_adult'
        elif age < 50:
            return 'middle_adult'
        elif age < 65:
            return 'mature_adult'
        else:
            return 'senior'
    
    def recommend(self, disease_risks, user_profile, n_recommendations=3):
        """
        Generate personalized diet recommendations.
        
        Parameters:
        -----------
        disease_risks : dict
            Disease risk probabilities (from prediction model)
        user_profile : dict
            User attributes and preferences
        n_recommendations : int
            Number of diet recommendations to return
            
        Returns:
        --------
        list : List of recommended diets with explanations
        """
        # Build context
        context = self._build_context(disease_risks, user_profile)
        
        # Get suitable diets based on primary risk
        primary_risk = context['primary_risk']
        suitable_diet_keys = self.disease_diet_mapping.get(primary_risk, ['balanced_wellness'])
        
        # Add general wellness options
        if 'balanced_wellness' not in suitable_diet_keys:
            suitable_diet_keys.append('balanced_wellness')
        
        # Filter by dietary preference
        all_diets = self.diet_db.get_all_diets()
        preference = user_profile.get('dietary_preference', 'any')
        
        if preference == 'vegetarian':
            filtered_diets = [d for d in all_diets if 'vegetarian' in d.get('restrictions', []) 
                            or 'vegetarian_friendly' in d.get('restrictions', [])]
        elif preference == 'vegan':
            filtered_diets = [d for d in all_diets if 'vegan' in d.get('restrictions', [])]
        else:
            filtered_diets = all_diets
        
        # Prioritize diets suitable for the condition
        prioritized_diets = []
        other_diets = []
        
        for diet in filtered_diets:
            if diet['key'] in suitable_diet_keys:
                prioritized_diets.append(diet)
            else:
                other_diets.append(diet)
        
        available_diets = prioritized_diets + other_diets
        
        # Use bandit to select recommendations
        recommendations = []
        selected_keys = set()
        
        for _ in range(min(n_recommendations, len(available_diets))):
            # Filter out already selected
            remaining = [d for d in available_diets if d['key'] not in selected_keys]
            if not remaining:
                break
            
            selected = self.bandit.select_arm(context, remaining)
            selected_keys.add(selected['key'])
            
            # Add explanation
            recommendation = {
                **selected,
                'explanation': self._generate_explanation(selected, disease_risks, user_profile),
                'match_score': self._calculate_match_score(selected, disease_risks, user_profile)
            }
            recommendations.append(recommendation)
        
        # Sort by match score
        recommendations.sort(key=lambda x: x['match_score'], reverse=True)
        
        return recommendations
    
    def _generate_explanation(self, diet, disease_risks, user_profile):
        """Generate personalized explanation for diet recommendation"""
        primary_risk = max(disease_risks, key=disease_risks.get)
        explanation_parts = []
        
        # 1. Nutritional Focus Explanation
        nutritional_focus = diet.get('nutritional_focus', {})
        
        # Helper to format low/high
        def format_focus(key, level):
            return f"{level.replace('_', ' ')} in {key.replace('_', ' ')}"

        focus_points = [format_focus(k, v) for k, v in nutritional_focus.items() 
                       if v in ['high', 'very_high', 'very_low']][:2]
        
        if focus_points:
            explanation_parts.append(f"Recommended because it is {', and '.join(focus_points)}")

        # 2. Disease Link
        if primary_risk != 'Healthy':
             explanation_parts.append(f"helps manage {primary_risk}")
        else:
             explanation_parts.append("optimizes general wellness")

        # 3. User Goal Link (if any)
        goal = user_profile.get('health_goal', '').replace('_', ' ')
        if goal and goal != 'general wellness':
            explanation_parts.append(f"aligns with your goal of {goal}")

        return ", which ".join(explanation_parts) + "."
    
    def _calculate_match_score(self, diet, disease_risks, user_profile):
        """Calculate how well a diet matches user's needs"""
        score = 0.5  # Base score
        
        primary_risk = max(disease_risks, key=disease_risks.get)
        
        # Check if diet is suitable for primary risk
        if primary_risk.lower().replace(' ', '_') in [s.lower() for s in diet.get('suitable_for', [])]:
            score += 0.3
        
        # Check dietary preference match
        preference = user_profile.get('dietary_preference', 'any')
        restrictions = diet.get('restrictions', [])
        
        if preference == 'any':
            score += 0.1
        elif preference in restrictions or f'{preference}_friendly' in restrictions:
            score += 0.2
        
        return min(score, 1.0)
    
    def process_feedback(self, context, diet_key, rating):
        """
        Process user feedback to improve future recommendations.
        
        Parameters:
        -----------
        context : dict
            Context used for the recommendation
        diet_key : str
            Key of the recommended diet
        rating : int
            User rating (1-5 scale)
        """
        # Convert 5-point scale to 0-1 reward
        reward = (rating - 1) / 4.0
        self.bandit.update(context, diet_key, reward)
    
    def get_sample_meal_plan(self, diet_key, days=7):
        """Generate a sample meal plan for the specified diet"""
        diet = self.diet_db.diets.get(diet_key)
        if not diet:
            return None
        
        meals = diet['meals']
        meal_plan = []
        
        for day in range(1, days + 1):
            daily_plan = {
                'day': day,
                'breakfast': random.choice(meals['breakfast']),
                'lunch': random.choice(meals['lunch']),
                'dinner': random.choice(meals['dinner']),
                'snacks': random.sample(meals['snacks'], min(2, len(meals['snacks'])))
            }
            meal_plan.append(daily_plan)
        
        return meal_plan


if __name__ == "__main__":
    # Test the diet recommender
    recommender = PersonalizedDietRecommender()
    
    # Sample disease risks (from prediction model)
    disease_risks = {
        'Healthy': 20.5,
        'Iron Deficiency/Anemia': 45.2,
        'Cancer Risk': 15.3,
        'Sickle Cell Disease': 12.0,
        'Cystic Fibrosis': 7.0
    }
    
    # Sample user profile
    user_profile = {
        'age': 35,
        'gender': 'female',
        'weight': 65,
        'height': 165,
        'activity_level': 'moderate',
        'dietary_preference': 'vegetarian',
        'health_goal': 'improve_energy'
    }
    
    # Get recommendations
    recommendations = recommender.recommend(disease_risks, user_profile)
    
    print("\n" + "="*60)
    print("PERSONALIZED DIET RECOMMENDATIONS")
    print("="*60)
    
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. {rec['name']}")
        print(f"   Description: {rec['description']}")
        print(f"   Match Score: {rec['match_score']*100:.1f}%")
        print(f"   Explanation: {rec['explanation']}")
    
    # Get sample meal plan
    if recommendations:
        meal_plan = recommender.get_sample_meal_plan(recommendations[0]['key'], days=3)
        print(f"\n\nSample 3-Day Meal Plan for {recommendations[0]['name']}:")
        print("-" * 40)
        for day in meal_plan:
            print(f"\nDay {day['day']}:")
            print(f"  Breakfast: {day['breakfast']}")
            print(f"  Lunch: {day['lunch']}")
            print(f"  Dinner: {day['dinner']}")
            print(f"  Snacks: {', '.join(day['snacks'])}")
