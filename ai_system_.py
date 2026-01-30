import google.generativeai as genai
import os
from dotenv import load_dotenv
import json
import random
import re

# Load environment variables
load_dotenv()

# Configure Gemini with your API key
API_KEY = "AIzaSyBoy6SggG3JaU3_AlFOi9kiBsABXGnlaF0"
genai.configure(api_key=API_KEY)

# Initialize model
model = genai.GenerativeModel('gemini-pro')

def generate_mcq_questions(skills, num_questions=10):
    """
    Generate MCQ questions based on skills using Gemini AI
    """
    try:
        print(f"🤖 Generating {num_questions} questions for skills: {skills}")
        
        # Create prompt for AI
        prompt = f"""
        You are a technical interview question generator. Generate {num_questions} multiple choice questions (MCQs) for these technical skills: {', '.join(skills)}
        
        IMPORTANT FORMAT REQUIREMENTS:
        1. Return ONLY valid JSON, no additional text
        2. Each question must have:
           - "question": string
           - "options": list of 4 strings [A, B, C, D]
           - "correct": integer (0-3 index)
           - "difficulty": "easy", "medium", or "hard"
           - "skill": string (which skill it tests)
           - "explanation": string (brief explanation of answer)
        
        3. Questions should be practical, test real-world knowledge
        4. Distribute difficulties: 40% easy, 40% medium, 20% hard
        5. Make questions diverse (concepts, syntax, problem-solving)
        
        Example format:
        {{
            "questions": [
                {{
                    "question": "What is time complexity of binary search?",
                    "options": ["O(n)", "O(log n)", "O(n²)", "O(1)"],
                    "correct": 1,
                    "difficulty": "easy",
                    "skill": "Algorithms",
                    "explanation": "Binary search halves search space each time"
                }}
            ]
        }}
        
        Now generate questions for: {', '.join(skills)}
        """
        
        # Generate response
        response = model.generate_content(prompt)
        response_text = response.text
        
        print(f"📝 AI Response received")
        
        # Extract JSON from response
        try:
            # Find JSON in response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                data = json.loads(json_str)
                
                if "questions" in data and len(data["questions"]) > 0:
                    print(f"✅ Generated {len(data['questions'])} questions")
                    return data["questions"]
                else:
                    print("⚠️ No questions in response, using fallback")
                    return create_fallback_questions(skills, num_questions)
            else:
                print("⚠️ No JSON found in response, using fallback")
                return create_fallback_questions(skills, num_questions)
                
        except json.JSONDecodeError as e:
            print(f"❌ JSON parsing error: {e}")
            print(f"Response was: {response_text[:200]}...")
            return create_fallback_questions(skills, num_questions)
            
    except Exception as e:
        print(f"❌ AI Generation Error: {e}")
        return create_fallback_questions(skills, num_questions)

def create_fallback_questions(skills, num_questions):
    """
    Create template questions when AI fails
    """
    print(f"🔄 Using fallback questions for: {skills}")
    
    questions = []
    question_bank = {
        "python": [
            {
                "question": "What does the 'self' keyword represent in Python classes?",
                "options": [
                    "Reference to the class itself",
                    "Reference to the instance of the class",
                    "Reference to the parent class",
                    "Reference to the module"
                ],
                "correct": 1,
                "difficulty": "easy",
                "skill": "Python",
                "explanation": "'self' refers to the instance of the class"
            },
            {
                "question": "Which method is used to add an element to a list in Python?",
                "options": ["add()", "insert()", "append()", "push()"],
                "correct": 2,
                "difficulty": "easy",
                "skill": "Python",
                "explanation": "append() adds element to end of list"
            },
            {
                "question": "What is the output of: print(2 ** 3 ** 2)",
                "options": ["64", "512", "72", "256"],
                "correct": 1,
                "difficulty": "medium",
                "skill": "Python",
                "explanation": "Exponentiation is right-associative: 2 ** (3 ** 2) = 2 ** 9 = 512"
            }
        ],
        "java": [
            {
                "question": "Which keyword is used to define a constant in Java?",
                "options": ["const", "final", "static", "constant"],
                "correct": 1,
                "difficulty": "easy",
                "skill": "Java",
                "explanation": "'final' makes a variable constant"
            },
            {
                "question": "What is the default value of a boolean variable in Java?",
                "options": ["true", "false", "null", "0"],
                "correct": 1,
                "difficulty": "easy",
                "skill": "Java",
                "explanation": "boolean defaults to false"
            }
        ],
        "sql": [
            {
                "question": "Which SQL clause is used to filter rows?",
                "options": ["FILTER", "WHERE", "HAVING", "CONDITION"],
                "correct": 1,
                "difficulty": "easy",
                "skill": "SQL",
                "explanation": "WHERE clause filters rows"
            },
            {
                "question": "Which join returns all rows from both tables?",
                "options": ["INNER JOIN", "LEFT JOIN", "FULL OUTER JOIN", "CROSS JOIN"],
                "correct": 2,
                "difficulty": "medium",
                "skill": "SQL",
                "explanation": "FULL OUTER JOIN returns all rows"
            }
        ],
        "javascript": [
            {
                "question": "What does '===' operator check in JavaScript?",
                "options": [
                    "Value equality only",
                    "Value and type equality",
                    "Reference equality",
                    "Assignment"
                ],
                "correct": 1,
                "difficulty": "easy",
                "skill": "JavaScript",
                "explanation": "'===' checks both value and type"
            }
        ],
        "react": [
            {
                "question": "Which hook is used to manage state in functional components?",
                "options": ["useEffect()", "useState()", "useContext()", "useReducer()"],
                "correct": 1,
                "difficulty": "easy",
                "skill": "React",
                "explanation": "useState() manages state"
            }
        ],
        "machine learning": [
            {
                "question": "Which algorithm is used for classification problems?",
                "options": ["Linear Regression", "K-Means", "Logistic Regression", "PCA"],
                "correct": 2,
                "difficulty": "medium",
                "skill": "Machine Learning",
                "explanation": "Logistic Regression is for classification"
            }
        ]
    }
    
    # Generate questions
    for i in range(num_questions):
        # Pick a random skill
        skill = random.choice(skills).lower()
        
        # Get questions for this skill or default to Python
        skill_questions = question_bank.get(skill, question_bank.get("python", []))
        
        if skill_questions:
            # Pick a random question template
            template = random.choice(skill_questions)
            
            # Create variation
            question = template.copy()
            question["question_id"] = f"q_{i+1}_{skill}"
            
            # Randomize order of options (but keep correct answer)
            options = question["options"]
            correct_answer = options[question["correct"]]
            
            # Shuffle options
            random.shuffle(options)
            
            # Update correct index
            question["correct"] = options.index(correct_answer)
            question["options"] = options
            
            questions.append(question)
        else:
            # Create generic question
            questions.append({
                "question": f"What is the main use of {skill} in software development?",
                "options": [
                    "Frontend development",
                    "Backend development",
                    "Database management",
                    f"{skill.capitalize()} is used for {random.choice(['web development', 'data analysis', 'mobile apps', 'system design'])}"
                ],
                "correct": 3,
                "difficulty": random.choice(["easy", "medium"]),
                "skill": skill.capitalize(),
                "explanation": f"{skill.capitalize()} has various applications in software development",
                "question_id": f"q_{i+1}_{skill}"
            })
    
    return questions

def evaluate_answers_with_ai(questions, user_answers):
    """
    Evaluate answers using AI for detailed feedback
    """
    try:
        # Prepare evaluation data
        evaluation_data = []
        for i, q in enumerate(questions):
            user_ans = user_answers.get(str(i))
            evaluation_data.append({
                "question": q["question"],
                "correct_answer": q["options"][q["correct"]],
                "user_answer": q["options"][user_ans] if user_ans is not None else "Not attempted",
                "explanation": q.get("explanation", ""),
                "skill": q["skill"],
                "difficulty": q["difficulty"]
            })
        
        # Calculate basic scores
        total = len(questions)
        correct = 0
        skill_scores = {}
        
        for i, q in enumerate(questions):
            user_ans = user_answers.get(str(i))
            if user_ans == q["correct"]:
                correct += 1
                # Update skill scores
                skill = q["skill"]
                if skill not in skill_scores:
                    skill_scores[skill] = {"correct": 0, "total": 0}
                skill_scores[skill]["correct"] += 1
                skill_scores[skill]["total"] += 1
            else:
                skill = q["skill"]
                if skill not in skill_scores:
                    skill_scores[skill] = {"correct": 0, "total": 0}
                skill_scores[skill]["total"] += 1
        
        score = (correct / total) * 100 if total > 0 else 0
        
        # Generate AI feedback
        ai_feedback = generate_ai_feedback(evaluation_data, score, skill_scores)
        
        return {
            "total": total,
            "correct": correct,
            "score": round(score, 2),
            "skill_wise": skill_scores,
            "ai_feedback": ai_feedback,
            "detailed_feedback": evaluation_data
        }
        
    except Exception as e:
        print(f"❌ Evaluation error: {e}")
        return {
            "total": len(questions),
            "correct": 0,
            "score": 0,
            "skill_wise": {},
            "ai_feedback": "Evaluation failed. Please try again.",
            "detailed_feedback": []
        }

def generate_ai_feedback(evaluation_data, score, skill_scores):
    """
    Generate personalized AI feedback
    """
    try:
        # Prepare summary
        strengths = []
        weaknesses = []
        
        for skill, stats in skill_scores.items():
            accuracy = (stats["correct"] / stats["total"]) * 100
            if accuracy >= 70:
                strengths.append(f"{skill} ({accuracy:.1f}%)")
            else:
                weaknesses.append(f"{skill} ({accuracy:.1f}%)")
        
        prompt = f"""
        A student completed a technical assessment with score: {score:.1f}%
        
        Performance Summary:
        - Overall Score: {score:.1f}%
        - Strong Areas: {', '.join(strengths) if strengths else 'None identified'}
        - Weak Areas: {', '.join(weaknesses) if weaknesses else 'None identified'}
        
        Provide constructive feedback in this EXACT format:
        
        OVERALL ASSESSMENT: [2-3 sentences about overall performance]
        
        STRENGTHS: [List 2-3 strong points]
        
        IMPROVEMENT AREAS: [List 2-3 areas to improve]
        
        RECOMMENDATIONS: [2-3 actionable study recommendations]
        
        ENCOURAGEMENT: [1 encouraging sentence]
        
        Keep it positive, specific, and actionable. Use bullet points for lists.
        """
        
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        print(f"❌ AI Feedback error: {e}")
        return "Detailed feedback unavailable. Focus on practicing your weak areas."

def generate_study_plan_with_ai(skills, test_results):
    """
    Generate personalized study plan using AI
    """
    try:
        prompt = f"""
        Create a 2-week study plan for a student with these skills: {', '.join(skills)}
        
        Test Results:
        - Overall Score: {test_results.get('score', 0)}%
        - Skill Performance: {json.dumps(test_results.get('skill_wise', {}), indent=2)}
        
        Create a structured study plan with:
        1. DAILY SCHEDULE (Monday-Sunday for 2 weeks)
        2. FOCUS AREAS for each day
        3. SPECIFIC TOPICS to cover
        4. PRACTICE EXERCISES
        5. RESOURCE SUGGESTIONS
        6. WEEKLY GOALS
        
        Format the response clearly with sections and bullet points.
        Make it practical and achievable.
        """
        
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        print(f"❌ Study plan error: {e}")
        return "Unable to generate study plan. Focus on practicing regularly."

def generate_company_recommendations(score, skills):
    """
    Generate company recommendations based on score and skills
    """
    try:
        prompt = f"""
        Recommend companies for a student with:
        - Technical Skills: {', '.join(skills)}
        - Assessment Score: {score}%
        
        Provide recommendations in this format:
        
        TOP TIER COMPANIES (Score > 80%): [List 3-4 companies]
        
        MID TIER COMPANIES (Score 60-80%): [List 4-5 companies]
        
        ENTRY LEVEL COMPANIES (Score < 60%): [List 3-4 companies]
        
        SKILL-SPECIFIC COMPANIES: [List companies that specifically hire for these skills]
        
        Include both Indian and international companies.
        """
        
        response = model.generate_content(prompt)
        return response.text
        
    except Exception as e:
        print(f"❌ Company recommendations error: {e}")
        return "Google, Microsoft, Amazon, Infosys, TCS, Wipro, Accenture"

# Test the AI system
if __name__ == "__main__":
    print("🧪 Testing AI System...")
    
    # Test question generation
    test_skills = ["Python", "SQL"]
    questions = generate_mcq_questions(test_skills, 3)
    
    print(f"\n✅ Generated {len(questions)} questions")
    for i, q in enumerate(questions):
        print(f"\nQ{i+1}: {q['question']}")
        print(f"Options: {q['options']}")
        print(f"Correct: {q['options'][q['correct']]}")
    
    # Test evaluation
    test_answers = {"0": 1, "1": 2, "2": 0}
    results = evaluate_answers_with_ai(questions, test_answers)
    
    print(f"\n📊 Test Results: {results['score']}%")
    print(f"AI Feedback: {results['ai_feedback'][:100]}...")