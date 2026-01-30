# app.py - COMPLETE GEMINI AI VERSION
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import json
import os
import random
from datetime import datetime
import csv
import re

app = Flask(__name__, static_folder='.')
CORS(app)

# Gemini AI Configuration
GEMINI_API_KEY = "AIzaSyBoy6SggG3JaU3_AlFOi9kiBsABXGnlaF0"

try:
    import google.generativeai as genai
    print("✅ Using google-generativeai package")
    genai.configure(api_key=GEMINI_API_KEY)
    GEMINI_AVAILABLE = True
    model = genai.GenerativeModel('gemini-pro')
except:
    print("❌ Gemini AI not available")
    GEMINI_AVAILABLE = False

# Data files
user_data_file = 'user_data.csv'
test_scores_file = 'test_scores.csv'
questions_history_file = 'questions_history.json'

# Initialize files
if not os.path.exists(user_data_file):
    with open(user_data_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'user_id', 'name', 'email', 'branch', 'course', 
                        'experience', 'skills', 'predicted_package', 'test_score'])

if not os.path.exists(test_scores_file):
    with open(test_scores_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['timestamp', 'test_id', 'user_id', 'skills', 'score', 
                        'total', 'correct', 'ai_feedback'])

if not os.path.exists(questions_history_file):
    with open(questions_history_file, 'w') as f:
        json.dump({}, f)

# Serve static files
@app.route('/<path:filename>')
def serve_static(filename):
    try:
        return send_file(filename)
    except:
        return "File not found", 404

# ============ GEMINI AI QUESTION GENERATION ============
def generate_unique_questions_with_gemini(skills, num_questions=5):
    """Generate unique questions using Gemini AI"""
    if not GEMINI_AVAILABLE:
        return generate_fallback_questions(skills, num_questions)
    
    try:
        # Load question history
        with open(questions_history_file, 'r') as f:
            question_history = json.load(f)
        
        # Create prompt for unique questions
        prompt = f"""
        Generate {num_questions} UNIQUE and CHALLENGING multiple choice questions to test technical skills in: {', '.join(skills)}
        
        IMPORTANT:
        1. Each question must be COMPLETELY DIFFERENT from common interview questions
        2. Focus on practical, real-world scenarios
        3. Include 4 options (A, B, C, D)
        4. Mark the CORRECT answer with the letter
        5. Add difficulty level: easy, medium, or hard
        6. Specify which specific skill each question tests
        
        FORMAT each question EXACTLY like this:
        ### Question 1
        Question: [The question text here]
        Options:
        A) [Option A text]
        B) [Option B text]
        C) [Option C text]
        D) [Option D text]
        Correct Answer: [Only the letter: A, B, C, or D]
        Difficulty: [easy/medium/hard]
        Skill: [Specific skill name]
        
        Make questions challenging and relevant to actual job requirements.
        """
        
        response = model.generate_content(prompt)
        questions_text = response.text
        
        # Parse the response
        questions = parse_gemini_questions(questions_text)
        
        # Save new questions to history
        for q in questions:
            q_hash = hash(q['question'][:50])
            question_history[str(q_hash)] = datetime.now().isoformat()
        
        # Keep only last 1000 questions in history
        if len(question_history) > 1000:
            # Remove oldest questions
            sorted_items = sorted(question_history.items(), key=lambda x: x[1])
            question_history = dict(sorted_items[-1000:])
        
        with open(questions_history_file, 'w') as f:
            json.dump(question_history, f)
        
        return questions[:num_questions]
        
    except Exception as e:
        print(f"Gemini question generation error: {e}")
        return generate_fallback_questions(skills, num_questions)

def parse_gemini_questions(text):
    """Parse Gemini response into structured questions"""
    questions = []
    blocks = text.split('### Question')
    
    for block in blocks[1:]:  # Skip first empty block
        lines = block.strip().split('\n')
        question_data = {}
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('Question:'):
                question_data['question'] = line.replace('Question:', '').strip()
            
            elif line.startswith('A)'):
                options = []
                current_option = line
                options.append(current_option[2:].strip())
                
                # Look for B, C, D in subsequent lines
                for next_line in lines[lines.index(line)+1:]:
                    if next_line.startswith(('B)', 'C)', 'D)')):
                        options.append(next_line[2:].strip())
                    else:
                        break
                
                question_data['options'] = options[:4]  # Ensure only 4 options
            
            elif line.startswith('Correct Answer:'):
                correct = line.replace('Correct Answer:', '').strip()
                letter_to_index = {'A': 0, 'B': 1, 'C': 2, 'D': 3}
                question_data['correct'] = letter_to_index.get(correct.upper(), 0)
            
            elif line.startswith('Difficulty:'):
                difficulty = line.replace('Difficulty:', '').strip().lower()
                question_data['difficulty'] = difficulty if difficulty in ['easy', 'medium', 'hard'] else 'medium'
            
            elif line.startswith('Skill:'):
                question_data['skill'] = line.replace('Skill:', '').strip()
        
        if 'question' in question_data and 'options' in question_data:
            # Ensure we have exactly 4 options
            while len(question_data['options']) < 4:
                question_data['options'].append(f"Option {chr(65 + len(question_data['options']))}")
            
            questions.append(question_data)
    
    return questions

def generate_fallback_questions(skills, num_questions):
    """Generate fallback questions if Gemini fails"""
    questions = []
    
    question_templates = [
        "How would you optimize a {skill} application for high traffic?",
        "What are the security best practices when implementing {skill}?",
        "Explain the main advantages of using {skill} over alternatives.",
        "How does {skill} handle error handling and logging?",
        "What design patterns are commonly used with {skill}?",
        "How would you implement caching in a {skill} application?",
        "What are the performance considerations for {skill}?",
        "How does {skill} integrate with microservices architecture?"
    ]
    
    option_sets = [
        ["Using load balancers", "Increasing server RAM", "Optimizing database queries", "All of the above"],
        ["Input validation", "Encryption", "Authentication", "All are important"],
        ["Better performance", "Easier maintenance", "Stronger community", "All of these"],
        ["Try-catch blocks", "Logging frameworks", "Custom error pages", "All of these"],
        ["Singleton", "Factory", "Observer", "Depends on use case"],
        ["Redis", "Memcached", "In-memory cache", "All can be used"],
        ["Memory usage", "CPU utilization", "Network latency", "All of these"],
        ["API Gateway", "Service Discovery", "Message Queues", "All of these"]
    ]
    
    for i in range(num_questions):
        skill = skills[i % len(skills)] if skills else 'Programming'
        question_text = random.choice(question_templates).format(skill=skill)
        options = random.choice(option_sets)
        correct = random.randint(0, 3)
        
        questions.append({
            'question': f"{i+1}. {question_text}",
            'options': options,
            'correct': correct,
            'difficulty': random.choice(['easy', 'medium', 'hard']),
            'skill': skill
        })
    
    return questions

# ============ GEMINI AI ANSWER CHECKING ============
def evaluate_answers_with_gemini(questions, user_answers):
    """Use Gemini AI to evaluate answers and provide feedback"""
    if not GEMINI_AVAILABLE:
        return evaluate_answers_manually(questions, user_answers)
    
    try:
        # Prepare questions and answers for Gemini
        evaluation_prompt = "Evaluate the following test answers and provide detailed feedback:\n\n"
        
        for i, (question, user_answer_idx) in enumerate(user_answers.items()):
            q = questions[int(i)]
            user_answer = q['options'][user_answer_idx] if user_answer_idx < len(q['options']) else "No answer"
            correct_answer = q['options'][q['correct']]
            
            evaluation_prompt += f"Question {i+1}: {q['question']}\n"
            evaluation_prompt += f"User's Answer: {user_answer}\n"
            evaluation_prompt += f"Correct Answer: {correct_answer}\n"
            evaluation_prompt += f"Skill: {q.get('skill', 'Technical')}\n"
            evaluation_prompt += "---\n"
        
        evaluation_prompt += """
        Based on the above answers, provide:
        1. Overall score (percentage)
        2. Detailed feedback on strengths and weaknesses
        3. Skill-wise performance analysis
        4. Recommendations for improvement
        
        Format your response as JSON:
        {
            "score": 85.5,
            "feedback": "Detailed feedback here...",
            "skill_analysis": {
                "Python": {"strengths": "...", "weaknesses": "..."},
                "JavaScript": {"strengths": "...", "weaknesses": "..."}
            },
            "recommendations": ["Recommendation 1", "Recommendation 2"]
        }
        """
        
        response = model.generate_content(evaluation_prompt)
        
        try:
            # Try to extract JSON from response
            text = response.text
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                evaluation = json.loads(json_match.group())
                
                # Calculate actual score based on correct answers
                total = len(user_answers)
                correct = 0
                for i, user_answer_idx in user_answers.items():
                    q = questions[int(i)]
                    if user_answer_idx == q['correct']:
                        correct += 1
                
                actual_score = (correct / total * 100) if total > 0 else 0
                
                return {
                    'score': round(actual_score, 1),
                    'total': total,
                    'correct': correct,
                    'ai_feedback': evaluation.get('feedback', 'No feedback provided.'),
                    'skill_wise': evaluation.get('skill_analysis', {}),
                    'recommendations': evaluation.get('recommendations', [])
                }
        
        except json.JSONDecodeError:
            pass
        
        # If JSON parsing fails, use manual evaluation
        return evaluate_answers_manually(questions, user_answers)
        
    except Exception as e:
        print(f"Gemini evaluation error: {e}")
        return evaluate_answers_manually(questions, user_answers)

def evaluate_answers_manually(questions, user_answers):
    """Manual evaluation if Gemini fails"""
    total = len(user_answers)
    correct = 0
    
    for i, user_answer_idx in user_answers.items():
        q = questions[int(i)]
        if user_answer_idx == q['correct']:
            correct += 1
    
    score = (correct / total * 100) if total > 0 else 0
    
    # Generate feedback based on score
    if score >= 90:
        feedback = "Outstanding performance! You have excellent technical knowledge and problem-solving skills."
    elif score >= 75:
        feedback = "Very good! You have strong fundamentals and good understanding of concepts."
    elif score >= 60:
        feedback = "Good performance. You have decent knowledge but need more practice in some areas."
    elif score >= 40:
        feedback = "Needs improvement. Focus on core concepts and practice regularly."
    else:
        feedback = "Requires significant improvement. Start with fundamentals and build up gradually."
    
    # Simple skill analysis
    skill_counts = {}
    for i, q in enumerate(questions):
        skill = q.get('skill', 'General')
        if i in user_answers and user_answers[i] == q['correct']:
            if skill not in skill_counts:
                skill_counts[skill] = {'correct': 0, 'total': 0}
            skill_counts[skill]['correct'] += 1
        if skill not in skill_counts:
            skill_counts[skill] = {'correct': 0, 'total': 0}
        skill_counts[skill]['total'] += 1
    
    skill_wise = {}
    for skill, counts in skill_counts.items():
        skill_wise[skill] = {
            'correct': counts['correct'],
            'total': counts['total'],
            'percentage': round((counts['correct'] / counts['total'] * 100), 1) if counts['total'] > 0 else 0
        }
    
    return {
        'score': round(score, 1),
        'total': total,
        'correct': correct,
        'ai_feedback': feedback,
        'skill_wise': skill_wise,
        'recommendations': [
            "Practice more coding problems",
            "Review fundamental concepts",
            "Take mock interviews",
            "Work on real projects"
        ]
    }

# ============ GEMINI AI PLACEMENT PREDICTION ============
def generate_placement_prediction_with_gemini(skills, experience, branch, test_score, user_answers_analysis):
    """Use Gemini AI to generate placement prediction"""
    if not GEMINI_AVAILABLE:
        return generate_prediction_manually(skills, experience, branch, test_score)
    
    try:
        prompt = f"""
        Based on the following candidate profile, generate a detailed placement prediction:
        
        Candidate Skills: {', '.join(skills)}
        Experience: {experience} months
        Education Branch: {branch}
        Technical Test Score: {test_score}%
        
        Skill-wise Performance:
        {json.dumps(user_answers_analysis, indent=2)}
        
        Please provide:
        1. Expected salary package (in LPA - Lakhs Per Annum)
        2. Accuracy confidence percentage
        3. Suitable job roles
        4. Recommended companies to apply to
        5. Key strengths to highlight
        6. Areas for improvement
        
        Format as JSON:
        {{
            "package": 12.5,
            "accuracy": 88.5,
            "job_roles": ["Role 1", "Role 2"],
            "companies": ["Company 1", "Company 2"],
            "strengths": ["Strength 1", "Strength 2"],
            "improvements": ["Area 1", "Area 2"],
            "prediction_notes": "Additional notes here..."
        }}
        
        Be realistic and based on current market trends.
        """
        
        response = model.generate_content(prompt)
        
        try:
            text = response.text
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                prediction = json.loads(json_match.group())
                
                # Ensure all required fields exist
                required_fields = ['package', 'accuracy', 'job_roles', 'companies']
                for field in required_fields:
                    if field not in prediction:
                        if field == 'package':
                            prediction[field] = calculate_package_manual(skills, experience, test_score, branch)
                        elif field == 'accuracy':
                            prediction[field] = min(95.0, max(75.0, test_score))
                        elif field == 'job_roles':
                            prediction[field] = get_default_job_roles(skills, test_score)
                        elif field == 'companies':
                            prediction[field] = get_default_companies(branch, test_score)
                
                return prediction
        
        except json.JSONDecodeError:
            pass
        
        # If JSON parsing fails, use manual prediction
        return generate_prediction_manually(skills, experience, branch, test_score)
        
    except Exception as e:
        print(f"Gemini prediction error: {e}")
        return generate_prediction_manually(skills, experience, branch, test_score)

def calculate_package_manual(skills, experience, test_score, branch):
    """Manual package calculation"""
    # Base components
    base = 4.0
    skill_bonus = min(len(skills) * 0.5, 3.0)
    exp_bonus = min(experience / 12, 5) * 0.8
    
    # Test score multiplier (0.7 to 1.3 range)
    score_multiplier = 0.7 + (test_score / 100) * 0.6
    
    # Branch multiplier
    branch_multipliers = {
        'CSE': 1.3, 'IT': 1.2, 'ECE': 1.1,
        'EEE': 1.0, 'ME': 0.9, 'CE': 0.85
    }
    
    # Calculate
    calculated = (base + skill_bonus + exp_bonus) * score_multiplier
    adjusted = calculated * branch_multipliers.get(branch, 1.0)
    
    # Add some randomness
    final = adjusted * random.uniform(0.95, 1.05)
    
    return round(final, 2)

def generate_prediction_manually(skills, experience, branch, test_score):
    """Manual prediction if Gemini fails"""
    package = calculate_package_manual(skills, experience, test_score, branch)
    
    accuracy = min(95.0, max(75.0, test_score * 0.9))
    
    job_roles = get_default_job_roles(skills, test_score)
    companies = get_default_companies(branch, test_score)
    
    return {
        'package': package,
        'accuracy': round(accuracy, 1),
        'job_roles': job_roles,
        'companies': companies,
        'strengths': ['Technical knowledge', 'Problem-solving ability'],
        'improvements': ['Need more practical experience', 'Improve communication skills'],
        'prediction_notes': 'Based on technical test performance and profile analysis.'
    }

def get_default_job_roles(skills, test_score):
    """Get default job roles"""
    roles = []
    
    prefix = "Senior " if test_score >= 80 else "" if test_score >= 60 else "Junior "
    
    skill_set = set(s.lower() for s in skills)
    
    if any(s in skill_set for s in ['python', 'java', 'c++', 'go']):
        roles.append(f"{prefix}Software Engineer")
    
    if any(s in skill_set for s in ['python', 'machine learning', 'ai', 'data science']):
        roles.append(f"{prefix}Data Scientist" if test_score >= 70 else "Data Analyst")
    
    if any(s in skill_set for s in ['react', 'angular', 'vue', 'javascript']):
        roles.append(f"{prefix}Frontend Developer")
    
    if any(s in skill_set for s in ['node', 'django', 'flask', 'spring']):
        roles.append(f"{prefix}Backend Developer")
    
    if not roles:
        roles.append(f"{prefix}Software Engineer")
    
    return roles[:4]

def get_default_companies(branch, test_score):
    """Get default companies"""
    companies = []
    
    if test_score >= 80:
        companies.extend(['Google', 'Microsoft', 'Amazon', 'Adobe'])
    
    if branch in ['CSE', 'IT']:
        companies.extend(['Infosys', 'TCS', 'Wipro', 'HCL', 'Accenture'])
    elif branch in ['ECE', 'EEE']:
        companies.extend(['Intel', 'Qualcomm', 'Texas Instruments'])
    elif branch in ['ME']:
        companies.extend(['TATA Motors', 'Mahindra'])
    
    if len(companies) < 4:
        companies.extend(['Capgemini', 'Tech Mahindra', 'IBM'])
    
    return list(set(companies))[:6]

# ============ API ENDPOINTS ============
@app.route('/api/generate-test', methods=['POST'])
def generate_test():
    """Generate unique test questions using Gemini AI"""
    try:
        data = request.json
        skills = data.get('skills', [])
        user_id = data.get('user_id', 'guest')
        num_questions = min(data.get('num_questions', 5), 10)
        
        if not skills:
            return jsonify({'success': False, 'message': 'Please add skills first'})
        
        print(f"🧠 Generating AI test for: {skills}")
        
        # Generate questions using Gemini AI
        questions = generate_unique_questions_with_gemini(skills, num_questions)
        
        # Create test ID
        test_id = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{user_id[:5]}_{random.randint(1000, 9999)}"
        
        # Store questions temporarily (in production use database)
        test_data = {
            'test_id': test_id,
            'questions': questions,
            'skills': skills,
            'timestamp': datetime.now().isoformat()
        }
        
        # Save to temp file
        temp_file = f"temp_test_{test_id}.json"
        with open(temp_file, 'w') as f:
            json.dump(test_data, f)
        
        return jsonify({
            'success': True,
            'test_id': test_id,
            'questions': questions
        })
        
    except Exception as e:
        print(f"Test generation error: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/submit-test', methods=['POST'])
def submit_test():
    """Submit test answers and get evaluated by Gemini AI"""
    try:
        data = request.json
        test_id = data.get('test_id')
        answers = data.get('answers', {})
        user_id = data.get('user_id', 'guest')
        
        if not test_id:
            return jsonify({'success': False, 'message': 'Test ID required'})
        
        # Load test questions
        temp_file = f"temp_test_{test_id}.json"
        if not os.path.exists(temp_file):
            return jsonify({'success': False, 'message': 'Test not found'})
        
        with open(temp_file, 'r') as f:
            test_data = json.load(f)
        
        questions = test_data['questions']
        skills = test_data['skills']
        
        # Evaluate answers using Gemini AI
        evaluation = evaluate_answers_with_gemini(questions, answers)
        
        # Generate company recommendations
        companies = get_company_recommendations(evaluation['score'])
        
        # Save test results
        save_test_results(test_id, user_id, evaluation, skills)
        
        # Clean up temp file
        try:
            os.remove(temp_file)
        except:
            pass
        
        return jsonify({
            'success': True,
            'results': evaluation,
            'company_recommendations': companies,
            'test_score': evaluation['score']
        })
        
    except Exception as e:
        print(f"Test submission error: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/predict', methods=['POST'])
def predict():
    """Get placement prediction based on test score and profile"""
    try:
        data = request.json
        skills = data.get('skills', [])
        experience = data.get('experience', 0)
        branch = data.get('branch', 'CSE')
        course = data.get('course', 'BTech')
        user_id = data.get('user', {}).get('email', 'guest')
        test_score = data.get('test_score', 50)
        
        if not skills:
            return jsonify({'success': False, 'message': 'Skills required'})
        
        print(f"🔮 Generating placement prediction for {user_id}")
        
        # Get user's test history for skill analysis
        skill_analysis = get_user_skill_analysis(user_id)
        
        # Generate prediction using Gemini AI
        prediction = generate_placement_prediction_with_gemini(
            skills, experience, branch, test_score, skill_analysis
        )
        
        # Save user data
        save_user_data(data, prediction['package'], test_score)
        
        return jsonify({
            'success': True,
            'data': {
                'package': prediction['package'],
                'accuracy': prediction['accuracy'],
                'skill_count': len(skills),
                'experience': experience,
                'branch': branch,
                'course': course,
                'job_roles': prediction['job_roles'],
                'companies': prediction['companies'],
                'strengths': prediction.get('strengths', []),
                'improvements': prediction.get('improvements', []),
                'test_score_used': test_score,
                'prediction_notes': prediction.get('prediction_notes', '')
            }
        })
        
    except Exception as e:
        print(f"Prediction error: {e}")
        return jsonify({'success': False, 'message': str(e)})

# ============ HELPER FUNCTIONS ============
def get_company_recommendations(score):
    """Get company recommendations based on score"""
    if score >= 85:
        return "Google\nMicrosoft\nAmazon\nAdobe\nNetflix\nMeta\nUber\nAirbnb"
    elif score >= 70:
        return "Infosys\nTCS\nWipro\nHCL\nAccenture\nCognizant\nCapgemini\nTech Mahindra"
    elif score >= 50:
        return "Wipro\nHCL\nTech Mahindra\nMphasis\nHexaware\nPersistent\nZensar\nMindtree"
    else:
        return "Focus on skill improvement\nConsider internships\nBuild projects\nNetwork with professionals"

def get_user_skill_analysis(user_id):
    """Get user's skill analysis from test history"""
    # Simplified version - in production, analyze actual test history
    return {
        'Overall': {'percentage': 75, 'strengths': ['Problem solving'], 'weaknesses': ['Time management']}
    }

def save_test_results(test_id, user_id, evaluation, skills):
    """Save test results to CSV"""
    try:
        with open(test_scores_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                test_id,
                user_id,
                ', '.join(skills),
                evaluation['score'],
                evaluation['total'],
                evaluation['correct'],
                evaluation['ai_feedback'][:500]  # Limit feedback length
            ])
    except Exception as e:
        print(f"Save test results error: {e}")

def save_user_data(data, package, test_score):
    """Save user data to CSV"""
    try:
        with open(user_data_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                data.get('user', {}).get('email', 'guest'),
                data.get('user', {}).get('name', 'Guest'),
                data.get('user', {}).get('email', ''),
                data.get('branch', ''),
                data.get('course', ''),
                data.get('experience', 0),
                ', '.join(data.get('skills', [])),
                package,
                test_score
            ])
    except Exception as e:
        print(f"Save user data error: {e}")

# ============ OTHER ENDPOINTS ============
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'gemini_available': GEMINI_AVAILABLE,
        'api_key': 'Configured' if GEMINI_API_KEY else 'Missing',
        'endpoints': ['/api/generate-test', '/api/submit-test', '/api/predict']
    })

@app.route('/api/generate-study-plan', methods=['POST'])
def generate_study_plan():
    data = request.json
    skills = data.get('skills', ['Python'])
    test_score = data.get('test_results', {}).get('score', 50)
    
    if GEMINI_AVAILABLE:
        try:
            prompt = f"""
            Create a personalized 4-week study plan for someone with {test_score}% test score 
            wanting to improve skills in: {', '.join(skills)}
            
            Include:
            1. Weekly learning objectives
            2. Daily practice schedule
            3. Recommended resources
            4. Project ideas
            5. Interview preparation
            
            Make it practical and actionable.
            """
            
            response = model.generate_content(prompt)
            study_plan = response.text
        except:
            study_plan = get_default_study_plan(skills, test_score)
    else:
        study_plan = get_default_study_plan(skills, test_score)
    
    return jsonify({'success': True, 'study_plan': study_plan})

def get_default_study_plan(skills, test_score):
    """Default study plan"""
    return f"""
    Personalized Study Plan for {', '.join(skills)}
    Current Level: {test_score}%
    
    Week 1: Fundamentals Review
    - Daily: 2 hours of core concepts
    - Practice: Basic coding problems
    - Project: Simple calculator app
    
    Week 2: Intermediate Concepts
    - Study: Advanced topics
    - Practice: Medium level problems
    - Project: Todo app with database
    
    Week 3: Advanced Topics
    - Learn: System design basics
    - Practice: Complex algorithms
    - Project: API integration project
    
    Week 4: Interview Preparation
    - Mock interviews
    - Resume review
    - Company research
    
    Resources: FreeCodeCamp, LeetCode, YouTube tutorials
    """

@app.route('/api/test-history/<user_id>', methods=['GET'])
def get_test_history(user_id):
    """Get user's test history"""
    try:
        if os.path.exists(test_scores_file):
            import pandas as pd
            df = pd.read_csv(test_scores_file)
            user_tests = df[df['user_id'] == user_id].tail(5)
            
            history = []
            for _, row in user_tests.iterrows():
                history.append({
                    'timestamp': row.get('timestamp', ''),
                    'score': row.get('score', 0),
                    'total': row.get('total', 0),
                    'correct': row.get('correct', 0)
                })
            
            stats = {
                'avg_score': round(user_tests['score'].mean(), 1) if not user_tests.empty else 0,
                'best_score': user_tests['score'].max() if not user_tests.empty else 0,
                'total_tests': len(user_tests)
            }
            
            return jsonify({'success': True, 'history': history, 'stats': stats})
    except:
        pass
    
    return jsonify({'success': True, 'history': [], 'stats': {}})

@app.route('/')
def home():
    return '''
    <html>
    <head>
        <title>AI Placement Predictor</title>
        <style>
            body { font-family: Arial; padding: 20px; max-width: 800px; margin: 0 auto; }
            .card { background: #f5f5f5; padding: 20px; border-radius: 10px; margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>🤖 AI Placement Predictor</h1>
        <p>✅ Backend is running with Gemini AI integration</p>
        <p>👉 <a href="/index.html">Go to Frontend</a></p>
        
        <div class="card">
            <h3>Features:</h3>
            <ul>
                <li>Gemini AI generates unique questions</li>
                <li>AI evaluates answers and gives scores</li>
                <li>Test score based placement prediction</li>
                <li>Personalized study plans</li>
            </ul>
        </div>
        
        <p>🔧 <a href="/api/health">API Health Check</a></p>
    </body>
    </html>
    '''

if __name__ == '__main__':
    print("🚀 AI Placement Predictor with Gemini AI")
    print(f"🔗 URL: http://localhost:5000")
    print(f"🤖 Gemini AI: {'✅ Available' if GEMINI_AVAILABLE else '❌ Not available'}")
    print(f"🔑 API Key: {'✅ Configured' if GEMINI_API_KEY else '❌ Missing'}")
    
    app.run(debug=True, port=5000, host='0.0.0.0')