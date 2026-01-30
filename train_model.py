# train_model_advanced.py
import pandas as pd
import numpy as np
import pickle
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import json

print("🚀 ADVANCED Placement Model Training...")

# Create comprehensive training data
def create_advanced_data():
    """Create realistic training data with multiple features"""
    
    data = {
        # Skills
        'skills': [
            'Python,ML,SQL,Data Analysis',
            'Java,Spring,Hibernate,MySQL',
            'JavaScript,React,Node.js,HTML',
            'Python,Django,PostgreSQL,API',
            'C++,Algorithms,Data Structures',
            'Python,Flask,MongoDB,REST',
            'JavaScript,Angular,TypeScript',
            'Python,Pandas,Numpy,ML',
            'Java,Microservices,AWS,Docker',
            'React,Redux,CSS,Webpack',
            'SQL,Database,ETL,Data Warehousing',
            'Python,Automation,Selenium',
            'DevOps,Kubernetes,CI/CD,Linux',
            'Cloud,AWS,Azure,Infrastructure',
            'Full Stack,MERN,API,Deployment'
        ],
        
        # Experience in months
        'experience': [0, 12, 6, 24, 0, 6, 12, 0, 36, 6, 24, 12, 36, 24, 18],
        
        # Branch
        'branch': ['CSE', 'IT', 'CSE', 'CSE', 'CSE', 'IT', 'CSE', 'CSE', 'IT', 
                  'CSE', 'IT', 'CSE', 'ECE', 'CSE', 'IT'],
        
        # Test scores (0-100)
        'test_score': [75, 82, 68, 88, 72, 70, 78, 80, 85, 65, 83, 77, 87, 90, 79],
        
        # Actual packages (LPA)
        'package': [6.5, 12.0, 8.5, 15.0, 7.0, 9.0, 10.5, 7.5, 20.0, 8.0, 
                   18.0, 11.0, 22.0, 25.0, 14.0]
    }
    
    return pd.DataFrame(data)

# Feature Engineering
def prepare_features(df):
    """Create features from raw data"""
    
    # 1. Skills features
    df['skills_list'] = df['skills'].apply(lambda x: [s.strip() for s in x.split(',')])
    
    # Get all skills and create binary features
    all_skills = set()
    for skills in df['skills_list']:
        all_skills.update(skills)
    all_skills = sorted(list(all_skills))
    
    # Create binary columns for each skill
    for skill in all_skills:
        df[f'skill_{skill}'] = df['skills_list'].apply(lambda x: 1 if skill in x else 0)
    
    # 2. Skill count
    df['skill_count'] = df['skills_list'].apply(len)
    
    # 3. Experience in years
    df['experience_years'] = df['experience'] / 12
    
    # 4. Branch encoding
    branch_encoder = LabelEncoder()
    df['branch_encoded'] = branch_encoder.fit_transform(df['branch'])
    
    # 5. High-demand skills bonus
    high_demand_skills = ['Python', 'ML', 'AWS', 'React', 'Java', 'SQL']
    df['high_demand_count'] = df['skills_list'].apply(
        lambda x: sum(1 for skill in x if skill in high_demand_skills)
    )
    
    # 6. Test score categories
    df['test_category'] = pd.cut(df['test_score'], 
                                 bins=[0, 60, 75, 90, 100],
                                 labels=['Low', 'Medium', 'High', 'Excellent'])
    
    # 7. Experience level
    df['exp_level'] = pd.cut(df['experience'],
                             bins=[-1, 0, 12, 36, 100],
                             labels=['Fresher', 'Junior', 'Mid', 'Senior'])
    
    # Prepare feature matrix
    skill_cols = [f'skill_{s}' for s in all_skills]
    feature_cols = skill_cols + [
        'skill_count', 'experience_years', 'branch_encoded',
        'high_demand_count', 'test_score'
    ]
    
    X = df[feature_cols]
    y = df['package']
    
    return X, y, all_skills, branch_encoder, df

# Train model
def train_model(X, y):
    """Train Random Forest model"""
    
    print("🤖 Training Random Forest Regressor...")
    
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X, y)
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n📊 Top 10 Important Features:")
    print(feature_importance.head(10).to_string(index=False))
    
    return model

# Create prediction pipeline
class AdvancedPlacementPredictor:
    """Advanced predictor with multiple features"""
    
    def __init__(self, model, all_skills, branch_encoder, feature_cols):
        self.model = model
        self.all_skills = all_skills
        self.branch_encoder = branch_encoder
        self.feature_cols = feature_cols
        
        # Skill weights based on market demand
        self.skill_weights = {
            'Python': 1.3, 'ML': 1.4, 'AI': 1.5, 'Data Science': 1.4,
            'Java': 1.2, 'Spring': 1.25, 'JavaScript': 1.15,
            'React': 1.2, 'AWS': 1.35, 'Cloud': 1.3,
            'SQL': 1.1, 'Database': 1.1, 'DevOps': 1.25
        }
        
        # Branch multipliers
        self.branch_multipliers = {
            'CSE': 1.2, 'IT': 1.15, 'ECE': 1.1,
            'EEE': 1.0, 'ME': 0.95, 'CE': 0.9
        }
    
    def prepare_features(self, skills, experience, branch, test_score):
        """Prepare features for prediction"""
        
        # Start with zeros
        features = {col: 0 for col in self.feature_cols}
        
        # 1. Skills encoding
        for skill in skills:
            skill_col = f'skill_{skill}'
            if skill_col in features:
                features[skill_col] = 1
        
        # 2. Skill count
        features['skill_count'] = len(skills)
        
        # 3. Experience
        features['experience_years'] = experience / 12
        
        # 4. Branch encoding
        try:
            features['branch_encoded'] = self.branch_encoder.transform([branch])[0]
        except:
            features['branch_encoded'] = 0  # Default to CSE
        
        # 5. High demand skills
        high_demand = ['Python', 'ML', 'AI', 'Data Science', 'AWS', 'Cloud', 'DevOps']
        features['high_demand_count'] = sum(1 for s in skills if s in high_demand)
        
        # 6. Test score
        features['test_score'] = test_score
        
        # Convert to array in correct order
        feature_array = np.array([features[col] for col in self.feature_cols])
        
        return feature_array.reshape(1, -1)
    
    def predict(self, skills, experience, branch, test_score):
        """Make prediction with business logic"""
        
        try:
            # Prepare features
            X = self.prepare_features(skills, experience, branch, test_score)
            
            # Get base prediction
            base_prediction = self.model.predict(X)[0]
            
            # Apply business rules
            final_prediction = self.apply_business_rules(
                base_prediction, skills, experience, branch, test_score
            )
            
            return round(max(4.0, final_prediction), 2)  # Minimum 4 LPA
            
        except Exception as e:
            print(f"Prediction error: {e}")
            # Fallback
            return self.fallback_prediction(skills, experience, branch, test_score)
    
    def apply_business_rules(self, base_pred, skills, experience, branch, test_score):
        """Apply business rules to prediction"""
        
        # 1. Test score adjustment (0-100 → 0.8-1.2 multiplier)
        test_multiplier = 0.8 + (test_score / 100) * 0.4
        
        # 2. Experience adjustment
        exp_years = experience / 12
        exp_bonus = min(exp_years * 0.3, 3.0)  # Max 3 LPA bonus
        
        # 3. Branch multiplier
        branch_mult = self.branch_multipliers.get(branch, 1.0)
        
        # 4. Skill weight bonus
        skill_weight_sum = 0
        for skill in skills:
            skill_weight_sum += self.skill_weights.get(skill, 1.0)
        
        avg_skill_weight = skill_weight_sum / max(1, len(skills))
        
        # Calculate final prediction
        adjusted = base_pred * test_multiplier * branch_mult * avg_skill_weight
        final = adjusted + exp_bonus
        
        return final
    
    def fallback_prediction(self, skills, experience, branch, test_score):
        """Fallback prediction if model fails"""
        base = 5.0 + len(skills) * 0.4 + (experience / 12) * 0.5
        test_bonus = (test_score / 100) * 3.0
        branch_bonus = {'CSE': 1.5, 'IT': 1.3, 'ECE': 1.0}.get(branch, 0.5)
        
        return round(base + test_bonus + branch_bonus, 2)

# Main execution
def main():
    print("="*60)
    print("🤖 ADVANCED PLACEMENT PREDICTOR - MODEL TRAINING")
    print("="*60)
    
    # Create data
    print("\n📊 Creating training data...")
    df = create_advanced_data()
    print(f"   Samples: {len(df)}")
    print(f"   Package range: ₹{df['package'].min()} to ₹{df['package'].max()} LPA")
    
    # Prepare features
    print("\n🔧 Preparing features...")
    X, y, all_skills, branch_encoder, processed_df = prepare_features(df)
    print(f"   Features: {X.shape[1]}")
    print(f"   Skills: {len(all_skills)} unique")
    
    # Train model
    print("\n🎯 Training model...")
    model = train_model(X, y)
    
    # Create predictor
    print("\n⚙️ Creating predictor...")
    predictor = AdvancedPlacementPredictor(model, all_skills, branch_encoder, X.columns.tolist())
    
    # Save everything
    print("\n💾 Saving model...")
    model_data = {
        'model': model,
        'predictor': predictor,
        'all_skills': all_skills,
        'branch_encoder': branch_encoder,
        'feature_cols': X.columns.tolist(),
        'training_data': processed_df.to_dict('records'),
        'model_info': {
            'n_samples': len(df),
            'features': X.shape[1],
            'avg_package': df['package'].mean(),
            'created_at': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    }
    
    with open('advanced_placement_model.pkl', 'wb') as f:
        pickle.dump(model_data, f)
    
    # Also save as JSON for inspection
    with open('model_info.json', 'w') as f:
        json.dump({
            'skills': all_skills,
            'sample_count': len(df),
            'feature_count': X.shape[1],
            'avg_package': float(df['package'].mean())
        }, f, indent=2)
    
    print("✅ Model saved: advanced_placement_model.pkl")
    print("✅ Info saved: model_info.json")
    
    # Test predictions
    print("\n🧪 Testing predictions:")
    print("-" * 50)
    
    test_cases = [
        (['Python', 'ML', 'SQL'], 0, 'CSE', 75),
        (['Java', 'Spring', 'AWS'], 24, 'IT', 85),
        (['React', 'JavaScript', 'HTML'], 12, 'CSE', 68),
        (['Python', 'Django', 'PostgreSQL'], 6, 'CSE', 80),
        ([], 0, 'CSE', 50)  # Empty skills case
    ]
    
    for i, (skills, exp, branch, score) in enumerate(test_cases, 1):
        pred = predictor.predict(skills, exp, branch, score)
        print(f"Case {i}:")
        print(f"  Skills: {skills}")
        print(f"  Exp: {exp}m, Branch: {branch}, Test: {score}%")
        print(f"  Prediction: ₹{pred} LPA")
        print()
    
    print("="*60)
    print("🎉 ADVANCED MODEL TRAINING COMPLETE!")
    print("="*60)

if __name__ == '__main__':
    main()