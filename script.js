// Configuration
const API_BASE_URL = 'http://localhost:5000';

// Global State
let currentUser = null;
let userProfile = null;
let currentTest = null;
let testAnswers = {};
let testTimer = null;
let timeLeft = 600; // 10 minutes

// DOM Elements
const loadingScreen = document.getElementById('loadingScreen');
const authModal = document.getElementById('authModal');
const loginBtn = document.getElementById('loginBtn');
const logoutBtn = document.getElementById('logoutBtn');
const userInfo = document.getElementById('userInfo');
const userName = document.getElementById('userName');
const startDemoBtn = document.getElementById('startDemo');
const startNowBtn = document.getElementById('startNow');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initApp();
});

function initApp() {
    setTimeout(() => {
        loadingScreen.style.display = 'none';
        checkUserSession();
    }, 1500);
    
    setupEventListeners();
}

function checkUserSession() {
    const savedUser = localStorage.getItem('placement_user');
    if (savedUser) {
        currentUser = JSON.parse(savedUser);
        updateUserUI();
        showSection('profile');
    } else {
        setTimeout(() => {
            authModal.style.display = 'flex';
        }, 500);
    }
}

function setupEventListeners() {
    // Auth
    if (loginBtn) loginBtn.addEventListener('click', () => {
        authModal.style.display = 'flex';
    });
    
    if (startDemoBtn) startDemoBtn.addEventListener('click', startDemo);
    if (startNowBtn) startNowBtn.addEventListener('click', startDemo);
    
    // Profile form
    const generateTestBtn = document.getElementById('generateTestBtn');
    const getPredictionBtn = document.getElementById('getPredictionBtn');
    
    if (generateTestBtn) generateTestBtn.addEventListener('click', generateAITest);
    if (getPredictionBtn) getPredictionBtn.addEventListener('click', getPlacementPrediction);
    
    // Experience slider
    const expSlider = document.getElementById('experience');
    const expValue = document.getElementById('expValue');
    if (expSlider && expValue) {
        expSlider.addEventListener('input', (e) => {
            expValue.textContent = `${e.target.value} months`;
        });
    }
    
    // Skills input
    setupSkillsInput();
    
    // Navigation
    setupNavigation();
}

function startDemo() {
    const userNameInput = document.getElementById('userNameInput');
    const userEmail = document.getElementById('userEmail');
    
    if (!userNameInput) return;
    
    const name = userNameInput.value || 'Demo User';
    const email = userEmail?.value || 'demo@example.com';
    
    // Create user
    currentUser = {
        name: name,
        email: email,
        isDemo: true
    };
    
    // Save to localStorage
    localStorage.setItem('placement_user', JSON.stringify(currentUser));
    
    // Update UI
    updateUserUI();
    
    // Hide auth modal
    authModal.style.display = 'none';
    
    // Show profile section
    showSection('profile');
    
    showNotification(`Welcome ${name}! Let's build your profile.`, 'success');
}

function updateUserUI() {
    if (currentUser) {
        // Update user info
        if (userName) userName.textContent = currentUser.name;
        if (userInfo) userInfo.style.display = 'flex';
        if (loginBtn) loginBtn.style.display = 'none';
        
        // Setup logout
        if (logoutBtn) {
            logoutBtn.onclick = () => {
                localStorage.removeItem('placement_user');
                localStorage.removeItem('last_test_score');
                currentUser = null;
                location.reload();
            };
        }
    } else {
        if (userInfo) userInfo.style.display = 'none';
        if (loginBtn) loginBtn.style.display = 'block';
    }
}

function setupSkillsInput() {
    const skillsInput = document.getElementById('skillsInput');
    const skillChips = document.querySelectorAll('.chip');
    
    if (!skillsInput) return;
    
    // Enter key to add skill
    skillsInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            const skill = skillsInput.value.trim();
            if (skill) {
                addSkillTag(skill);
                skillsInput.value = '';
            }
        }
    });
    
    // Comma to add skill
    skillsInput.addEventListener('input', (e) => {
        const value = e.target.value;
        if (value.includes(',')) {
            const skills = value.split(',').map(s => s.trim()).filter(s => s);
            skills.forEach(skill => addSkillTag(skill));
            skillsInput.value = '';
        }
    });
    
    // Skill chips
    skillChips.forEach(chip => {
        chip.addEventListener('click', () => {
            const skill = chip.dataset.skill || chip.textContent;
            addSkillTag(skill);
        });
    });
}

function addSkillTag(skill) {
    const skillsTags = document.getElementById('skillsTags');
    if (!skillsTags) return;
    
    // Check if already exists
    const existing = Array.from(skillsTags.querySelectorAll('.skill-tag span'))
        .map(span => span.textContent.toLowerCase());
    
    if (existing.includes(skill.toLowerCase())) {
        showNotification('Skill already added', 'warning');
        return;
    }
    
    // Create tag
    const tag = document.createElement('div');
    tag.className = 'skill-tag';
    tag.innerHTML = `
        <span>${skill}</span>
        <span class="remove">&times;</span>
    `;
    
    // Remove button
    tag.querySelector('.remove').addEventListener('click', () => {
        tag.remove();
    });
    
    skillsTags.appendChild(tag);
}

function getSkills() {
    const skillsTags = document.getElementById('skillsTags');
    if (!skillsTags) return ['Python', 'JavaScript'];
    
    return Array.from(skillsTags.querySelectorAll('.skill-tag span:first-child'))
        .map(span => span.textContent.trim())
        .filter(skill => skill.length > 0);
}

function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const sectionId = link.getAttribute('href').substring(1);
            
            // Update active link
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            
            // Show section
            showSection(sectionId);
        });
    });
}

function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('section').forEach(section => {
        section.style.display = 'none';
    });
    
    // Hide test interface
    const testInterface = document.getElementById('testInterface');
    const testResults = document.getElementById('testResults');
    
    if (testInterface) testInterface.style.display = 'none';
    if (testResults) testResults.style.display = 'none';
    
    // Show target section
    const targetSection = document.getElementById(sectionId);
    if (targetSection) {
        targetSection.style.display = 'block';
    }
}

// ============ AI TEST GENERATION ============
async function generateAITest() {
    const skills = getSkills();
    
    if (skills.length < 1) {
        showNotification('Please add at least one skill', 'error');
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/generate-test`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                user_id: currentUser?.email || 'guest',
                skills: skills,
                num_questions: 5
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Store test data
            currentTest = {
                id: data.test_id,
                questions: data.questions,
                currentQuestion: 0,
                skills: skills
            };
            
            // Reset answers
            testAnswers = {};
            timeLeft = 600;
            
            // Show test interface
            showTestInterface();
        } else {
            showNotification(data.message || 'Failed to generate test', 'error');
        }
    } catch (error) {
        console.error('Test generation error:', error);
        showNotification('Failed to generate test. Using demo questions.', 'warning');
        
        // Use demo questions
        currentTest = {
            id: 'demo_test_' + Date.now(),
            questions: [
                {
                    question: 'What does HTML stand for?',
                    options: ['Hyper Text Markup Language', 'High Tech Modern Language', 
                             'Hyper Transfer Markup Language', 'Home Tool Markup Language'],
                    correct: 0,
                    difficulty: 'easy',
                    skill: 'Web Development'
                },
                {
                    question: 'Which language is used for styling web pages?',
                    options: ['HTML', 'JavaScript', 'Python', 'CSS'],
                    correct: 3,
                    difficulty: 'easy',
                    skill: 'Web Development'
                },
                {
                    question: 'What is the output of 2 + "2" in JavaScript?',
                    options: ['4', '22', 'Error', 'NaN'],
                    correct: 1,
                    difficulty: 'medium',
                    skill: 'JavaScript'
                },
                {
                    question: 'What is a primary key in SQL?',
                    options: ['A key that opens the database', 'A unique identifier for each record', 
                             'The main password for the database', 'The first column in a table'],
                    correct: 1,
                    difficulty: 'medium',
                    skill: 'SQL'
                },
                {
                    question: 'What is polymorphism in OOP?',
                    options: ['Multiple forms of a function', 'Inheritance between classes', 
                             'Data hiding', 'Object creation'],
                    correct: 0,
                    difficulty: 'hard',
                    skill: 'OOP'
                }
            ],
            currentQuestion: 0,
            skills: skills
        };
        
        testAnswers = {};
        timeLeft = 300;
        showTestInterface();
    } finally {
        showLoading(false);
    }
}

function showTestInterface() {
    // Hide other sections
    document.querySelectorAll('section').forEach(s => s.style.display = 'none');
    
    // Create test interface
    const testHTML = `
        <div class="test-container">
            <div class="test-header">
                <div class="test-info">
                    <h3><i class="fas fa-file-alt"></i> AI Skill Assessment</h3>
                    <div class="test-stats">
                        <div class="stat">
                            <i class="fas fa-clock"></i>
                            <span id="testTimer">10:00</span>
                        </div>
                        <div class="stat">
                            <i class="fas fa-question-circle"></i>
                            <span id="questionCounter">1/${currentTest.questions.length}</span>
                        </div>
                        <div class="stat">
                            <i class="fas fa-brain"></i>
                            <span>${currentTest.skills.length} skills</span>
                        </div>
                    </div>
                </div>
                <div class="test-actions">
                    <button id="submitTestBtn" class="btn btn-primary">
                        <i class="fas fa-paper-plane"></i> Submit Test
                    </button>
                </div>
            </div>
            
            <div class="test-body">
                <!-- Question Navigation -->
                <div class="question-nav" id="questionNav">
                    ${currentTest.questions.map((_, idx) => `
                        <button class="q-nav-btn ${idx === 0 ? 'active' : ''}" 
                                onclick="goToQuestion(${idx})">
                            ${idx + 1}
                        </button>
                    `).join('')}
                </div>
                
                <!-- Current Question -->
                <div class="question-card">
                    <div class="question-header">
                        <span class="difficulty ${currentTest.questions[0].difficulty || 'medium'}">
                            ${(currentTest.questions[0].difficulty || 'medium').toUpperCase()}
                        </span>
                        <span class="skill-badge">
                            <i class="fas fa-code"></i> ${currentTest.questions[0].skill || 'Technical'}
                        </span>
                    </div>
                    
                    <div class="question-text" id="questionText">
                        ${currentTest.questions[0].question}
                    </div>
                    
                    <div class="options-container" id="optionsContainer">
                        ${currentTest.questions[0].options.map((opt, idx) => `
                            <div class="option" onclick="selectAnswer(${idx})">
                                <span class="option-letter">${String.fromCharCode(65 + idx)}</span>
                                <span class="option-text">${opt}</span>
                            </div>
                        `).join('')}
                    </div>
                </div>
                
                <!-- Test Controls -->
                <div class="test-controls">
                    <button id="prevQuestion" class="btn btn-outline" onclick="prevQuestion()" disabled>
                        <i class="fas fa-arrow-left"></i> Previous
                    </button>
                    <button id="nextQuestion" class="btn btn-primary" onclick="nextQuestion()">
                        Next <i class="fas fa-arrow-right"></i>
                    </button>
                </div>
            </div>
        </div>
    `;
    
    // Show test interface
    const testInterface = document.getElementById('testInterface');
    if (testInterface) {
        testInterface.innerHTML = testHTML;
        testInterface.style.display = 'block';
    }
    
    // Start timer
    startTestTimer();
    
    // Setup event listeners
    setTimeout(() => {
        const submitBtn = document.getElementById('submitTestBtn');
        if (submitBtn) {
            submitBtn.addEventListener('click', submitTest);
        }
    }, 100);
}

function startTestTimer() {
    clearInterval(testTimer);
    
    testTimer = setInterval(() => {
        timeLeft--;
        
        // Update timer display
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;
        const timerElement = document.getElementById('testTimer');
        if (timerElement) {
            timerElement.textContent = 
                `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        }
        
        // Auto-submit when time's up
        if (timeLeft <= 0) {
            clearInterval(testTimer);
            submitTest();
        }
    }, 1000);
}

function selectAnswer(answerIndex) {
    const questionIndex = currentTest.currentQuestion;
    testAnswers[questionIndex] = answerIndex;
    
    // Update UI
    const options = document.querySelectorAll('.option');
    options.forEach((opt, idx) => {
        opt.classList.toggle('selected', idx === answerIndex);
    });
    
    // Update navigation button
    const navBtn = document.querySelector(`.q-nav-btn:nth-child(${questionIndex + 1})`);
    if (navBtn) navBtn.classList.add('answered');
}

function goToQuestion(index) {
    if (currentTest && index >= 0 && index < currentTest.questions.length) {
        currentTest.currentQuestion = index;
        renderQuestion(index);
    }
}

function prevQuestion() {
    if (currentTest && currentTest.currentQuestion > 0) {
        goToQuestion(currentTest.currentQuestion - 1);
    }
}

function nextQuestion() {
    if (currentTest && currentTest.currentQuestion < currentTest.questions.length - 1) {
        goToQuestion(currentTest.currentQuestion + 1);
    }
}

function renderQuestion(index) {
    if (!currentTest) return;
    
    const question = currentTest.questions[index];
    
    // Update question text
    const questionText = document.getElementById('questionText');
    if (questionText) questionText.textContent = question.question;
    
    // Update options
    const optionsContainer = document.getElementById('optionsContainer');
    if (optionsContainer) {
        optionsContainer.innerHTML = question.options.map((opt, idx) => `
            <div class="option ${testAnswers[index] === idx ? 'selected' : ''}" 
                 onclick="selectAnswer(${idx})">
                <span class="option-letter">${String.fromCharCode(65 + idx)}</span>
                <span class="option-text">${opt}</span>
            </div>
        `).join('');
    }
    
    // Update question counter
    const questionCounter = document.getElementById('questionCounter');
    if (questionCounter) {
        questionCounter.textContent = `${index + 1}/${currentTest.questions.length}`;
    }
    
    // Update difficulty badge
    const difficultyBadge = document.querySelector('.difficulty');
    if (difficultyBadge) {
        difficultyBadge.className = `difficulty ${question.difficulty || 'medium'}`;
        difficultyBadge.textContent = (question.difficulty || 'medium').toUpperCase();
    }
    
    // Update skill badge
    const skillBadge = document.querySelector('.skill-badge');
    if (skillBadge) {
        skillBadge.innerHTML = `<i class="fas fa-code"></i> ${question.skill || 'Technical'}`;
    }
    
    // Update navigation
    document.querySelectorAll('.q-nav-btn').forEach((btn, idx) => {
        btn.classList.toggle('active', idx === index);
    });
    
    // Update button states
    const prevBtn = document.getElementById('prevQuestion');
    const nextBtn = document.getElementById('nextQuestion');
    
    if (prevBtn) prevBtn.disabled = index === 0;
    if (nextBtn) nextBtn.disabled = index === currentTest.questions.length - 1;
}

async function submitTest() {
    clearInterval(testTimer);
    
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/submit-test`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                test_id: currentTest?.id,
                answers: testAnswers,
                user_id: currentUser?.email || 'guest'
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Store test score for prediction
            localStorage.setItem('last_test_score', data.results.score);
            
            // Show results
            showTestResults(data.results, data.company_recommendations);
            
            // Auto-show prediction if score is good
            if (data.results.score >= 60) {
                setTimeout(() => {
                    showNotification(`Great score! Getting your placement prediction...`, 'success');
                    setTimeout(() => getPlacementPrediction(), 1500);
                }, 1000);
            }
        } else {
            showNotification(data.message || 'Failed to submit test', 'error');
        }
    } catch (error) {
        console.error('Test submission error:', error);
        showNotification('Connection error', 'error');
    } finally {
        showLoading(false);
    }
}

function showTestResults(results, companyRecs) {
    // Hide test interface
    const testInterface = document.getElementById('testInterface');
    if (testInterface) testInterface.style.display = 'none';
    
    // Calculate skill percentages
    const skillItems = Object.entries(results.skill_wise || {}).map(([skill, stats]) => {
        const percent = stats.percentage || (stats.correct / stats.total) * 100;
        return `
            <div class="skill-item">
                <div class="skill-header">
                    <span class="skill-name">${skill}</span>
                    <span class="skill-percent">${percent.toFixed(1)}%</span>
                </div>
                <div class="skill-bar">
                    <div class="skill-fill" style="width: ${percent}%"></div>
                </div>
            </div>
        `;
    }).join('');
    
    // Create results HTML
    const resultsHTML = `
        <div class="results-card">
            <div class="score-display">
                <div class="score-value">${results.score.toFixed(1)}%</div>
                <div class="score-label">AI Evaluated Score</div>
                <div style="margin-top: 1rem; font-size: 1.1rem;">
                    ${results.correct}/${results.total} Correct Answers
                </div>
                <div style="margin-top: 0.5rem; font-size: 0.9rem; color: rgba(255,255,255,0.8);">
                    Gemini AI evaluated your answers
                </div>
            </div>
            
            ${skillItems ? `
                <h3 style="margin-top: 2rem;"><i class="fas fa-trophy"></i> Skill Performance</h3>
                <div class="skill-performance">
                    ${skillItems}
                </div>
            ` : ''}
            
            <div class="ai-feedback">
                <h4><i class="fas fa-robot"></i> AI Feedback</h4>
                <p>${results.ai_feedback || 'No feedback available.'}</p>
            </div>
            
            ${results.recommendations && results.recommendations.length > 0 ? `
                <div style="margin-top: 1.5rem; padding: 1rem; background: #f0f9ff; border-radius: 8px;">
                    <h4><i class="fas fa-lightbulb"></i> AI Recommendations</h4>
                    <ul style="margin-top: 0.5rem; padding-left: 1.5rem;">
                        ${results.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                    </ul>
                </div>
            ` : ''}
            
            <div style="margin-top: 2rem;">
                <h4><i class="fas fa-building"></i> Company Recommendations</h4>
                <div class="company-tags">
                    ${companyRecs.split('\n').filter(line => line.trim()).map(line => 
                        `<span class="company-tag">${line.trim()}</span>`
                    ).join('')}
                </div>
            </div>
            
            <div class="test-controls" style="margin-top: 2rem; border: none;">
                <button onclick="getPlacementPrediction()" class="btn btn-primary">
                    <i class="fas fa-chart-line"></i> Get Placement Prediction
                </button>
                <button onclick="generateAITest()" class="btn btn-outline">
                    <i class="fas fa-redo"></i> Retake Test
                </button>
            </div>
        </div>
    `;
    
    // Show results
    const testResults = document.getElementById('testResults');
    const resultsContainer = document.getElementById('resultsContainer');
    
    if (testResults && resultsContainer) {
        resultsContainer.innerHTML = resultsHTML;
        testResults.style.display = 'block';
        testResults.scrollIntoView({behavior: 'smooth'});
        
        // Update navigation
        document.querySelectorAll('.nav-link').forEach(link => link.classList.remove('active'));
        const resultsLink = document.querySelector('a[href="#testResults"]');
        if (resultsLink) resultsLink.classList.add('active');
    }
}

// ============ PLACEMENT PREDICTION ============
async function getPlacementPrediction() {
    const skills = getSkills();
    const branch = document.getElementById('branch')?.value || 'CSE';
    const course = document.getElementById('course')?.value || 'BTech';
    const experience = document.getElementById('experience')?.value || 0;
    
    if (skills.length < 1) {
        showNotification('Please add at least one skill', 'error');
        return;
    }
    
    showLoading(true);
    
    // Get test score
    const lastTestScore = localStorage.getItem('last_test_score') || 50;
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/predict`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                skills: skills,
                experience: parseInt(experience),
                branch: branch,
                course: course,
                user: currentUser,
                test_score: parseFloat(lastTestScore)
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showPredictionResults(data.data);
        } else {
            showNotification(data.message || 'Failed to get prediction', 'error');
            showMockPrediction(skills, experience, branch, lastTestScore);
        }
    } catch (error) {
        console.error('Prediction error:', error);
        showNotification('Failed to get prediction. Showing estimate.', 'warning');
        showMockPrediction(skills, experience, branch, lastTestScore);
    } finally {
        showLoading(false);
    }
}

function showMockPrediction(skills, experience, branch, testScore) {
    const base = 6.0 + (experience / 12) * 1.5 + skills.length * 0.5;
    
    // Adjust based on test score
    const scoreFactor = 0.5 + (parseFloat(testScore) / 100);
    const adjusted = base * scoreFactor;
    
    const branchMultiplier = {
        'CSE': 1.2, 'IT': 1.1, 'ECE': 1.0, 'EEE': 0.9, 'ME': 0.85, 'CE': 0.8
    };
    
    const packageValue = adjusted * (branchMultiplier[branch] || 1.0);
    
    const mockData = {
        package: Math.round(packageValue * 100) / 100,
        accuracy: 85.0 + (parseFloat(testScore) / 100) * 10,
        skill_count: skills.length,
        experience: experience,
        branch: branch,
        course: 'BTech',
        job_roles: getMockJobRoles(skills, testScore),
        companies: getMockCompanies(branch, testScore),
        test_score_used: parseFloat(testScore),
        test_influence: testScore >= 70 ? 'High' : testScore >= 50 ? 'Medium' : 'Low',
        strengths: ['Technical Knowledge', 'Problem Solving Skills'],
        improvements: ['More Practical Experience', 'Communication Skills'],
        prediction_notes: 'Based on AI test evaluation and profile analysis'
    };
    
    showPredictionResults(mockData);
}

function getMockJobRoles(skills, testScore) {
    const roles = [];
    const skillSet = new Set(skills.map(s => s.toLowerCase()));
    
    if (testScore >= 80) {
        if (skillSet.has('python') || skillSet.has('machine learning')) {
            roles.push('Senior Data Scientist');
        }
        if (skillSet.has('java') || skillSet.has('spring')) {
            roles.push('Lead Backend Engineer');
        }
    }
    
    if (skillSet.has('react') || skillSet.has('javascript')) {
        roles.push('Frontend Developer');
    }
    
    if (skillSet.has('sql') || skillSet.has('database')) {
        roles.push('Database Administrator');
    }
    
    if (skillSet.has('aws') || skillSet.has('cloud')) {
        roles.push('Cloud Engineer');
    }
    
    if (roles.length === 0) {
        roles.push('Software Engineer');
    }
    
    return roles.slice(0, 4);
}

function getMockCompanies(branch, testScore) {
    const companies = [];
    
    if (testScore >= 80) {
        companies.push('Google', 'Microsoft', 'Amazon');
    }
    
    if (branch === 'CSE' || branch === 'IT') {
        companies.push('Infosys', 'TCS', 'Wipro', 'HCL');
    }
    
    if (testScore >= 60) {
        companies.push('Accenture', 'Capgemini');
    }
    
    if (companies.length === 0) {
        companies.push('Startups', 'IT Service Companies');
    }
    
    return companies.slice(0, 6);
}

function showPredictionResults(prediction) {
    const predictionHTML = `
        <div class="results-card">
            <div class="score-display" style="background: linear-gradient(135deg, #10b981 0%, #059669 100%);">
                <div class="score-value">₹${prediction.package} LPA</div>
                <div class="score-label">AI Predicted Package</div>
                <div style="margin-top: 1rem; font-size: 1.1rem;">
                    Accuracy: ${prediction.accuracy}%
                    <br>Based on test score: ${prediction.test_score_used}%
                </div>
            </div>
            
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.5rem; margin: 2rem 0;">
                <div class="stat-card">
                    <h4><i class="fas fa-tools"></i> Skills</h4>
                    <p>${prediction.skill_count} skills</p>
                </div>
                <div class="stat-card">
                    <h4><i class="fas fa-briefcase"></i> Experience</h4>
                    <p>${prediction.experience} months</p>
                </div>
                <div class="stat-card">
                    <h4><i class="fas fa-chart-line"></i> Test Influence</h4>
                    <p>${prediction.test_influence || 'Medium'}</p>
                </div>
            </div>
            
            ${prediction.strengths && prediction.strengths.length > 0 ? `
                <div style="margin-top: 1.5rem; padding: 1rem; background: #dcfce7; border-radius: 8px;">
                    <h4><i class="fas fa-check-circle"></i> Key Strengths</h4>
                    <div class="company-tags" style="margin-top: 0.5rem;">
                        ${prediction.strengths.map(strength => 
                            `<span class="company-tag" style="background: #22c55e; color: white;">${strength}</span>`
                        ).join('')}
                    </div>
                </div>
            ` : ''}
            
            <div style="margin-top: 2rem;">
                <h4><i class="fas fa-briefcase"></i> Recommended Job Roles</h4>
                <div class="company-tags" style="margin-top: 1rem;">
                    ${prediction.job_roles.map(role => 
                        `<span class="company-tag">${role}</span>`
                    ).join('')}
                </div>
            </div>
            
            <div style="margin-top: 2rem;">
                <h4><i class="fas fa-building"></i> Top Companies for You</h4>
                <div class="company-tags" style="margin-top: 1rem;">
                    ${prediction.companies.map(company => 
                        `<span class="company-tag">${company}</span>`
                    ).join('')}
                </div>
            </div>
            
            ${prediction.improvements && prediction.improvements.length > 0 ? `
                <div style="margin-top: 1.5rem; padding: 1rem; background: #fef3c7; border-radius: 8px;">
                    <h4><i class="fas fa-exclamation-triangle"></i> Areas for Improvement</h4>
                    <ul style="margin-top: 0.5rem; padding-left: 1.5rem;">
                        ${prediction.improvements.map(imp => `<li>${imp}</li>`).join('')}
                    </ul>
                </div>
            ` : ''}
            
            ${prediction.prediction_notes ? `
                <div style="margin-top: 1rem; padding: 1rem; background: #e0f2fe; border-radius: 8px; font-size: 0.9rem;">
                    <strong>📝 Note:</strong> ${prediction.prediction_notes}
                </div>
            ` : ''}
            
            <div class="test-controls" style="margin-top: 2rem; border: none;">
                <button onclick="generateAITest()" class="btn btn-primary">
                    <i class="fas fa-file-alt"></i> Retake Test for Better Prediction
                </button>
                <button onclick="generateStudyPlan()" class="btn btn-outline">
                    <i class="fas fa-book"></i> Get Study Plan
                </button>
            </div>
            
            ${prediction.test_score_used < 60 ? `
                <div style="margin-top: 1rem; padding: 1rem; background: #fef3c7; border-radius: 8px;">
                    <strong>💡 Tip:</strong> Your test score (${prediction.test_score_used}%) is affecting your prediction. 
                    Retake the test for a more accurate prediction.
                </div>
            ` : ''}
            
            ${prediction.test_score_used >= 80 ? `
                <div style="margin-top: 1rem; padding: 1rem; background: #d1fae5; border-radius: 8px;">
                    <strong>🎉 Excellent!</strong> Your test score of ${prediction.test_score_used}% gives high confidence in this prediction.
                </div>
            ` : ''}
        </div>
    `;
    
    // Show prediction section
    const predictionSection = document.getElementById('predict');
    const predictionResults = document.getElementById('predictionResults');
    
    if (predictionSection && predictionResults) {
        predictionResults.innerHTML = predictionHTML;
        predictionSection.style.display = 'block';
        
        // Update navigation
        document.querySelectorAll('.nav-link').forEach(link => link.classList.remove('active'));
        const predictLink = document.querySelector('a[href="#predict"]');
        if (predictLink) predictLink.classList.add('active');
        
        predictionSection.scrollIntoView({behavior: 'smooth'});
    }
}

// ============ STUDY PLAN ============
async function generateStudyPlan() {
    const skills = getSkills();
    
    if (skills.length < 1) {
        showNotification('Please add skills first', 'error');
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/generate-study-plan`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                skills: skills,
                test_results: {score: localStorage.getItem('last_test_score') || 50}
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showStudyPlan(data.study_plan);
        } else {
            showNotification(data.message, 'error');
        }
    } catch (error) {
        console.error('Study plan error:', error);
        showNotification('Failed to generate study plan', 'error');
    } finally {
        showLoading(false);
    }
}

function showStudyPlan(plan) {
    const resourcesHTML = `
        <div class="resource-card">
            <h3><i class="fas fa-calendar-alt"></i> Personalized Study Plan</h3>
            <div style="white-space: pre-line; margin-top: 1rem; line-height: 1.6; padding: 1rem; background: #f8fafc; border-radius: 8px;">
                ${plan}
            </div>
        </div>
        
        <div class="resource-card">
            <h3><i class="fas fa-book"></i> Recommended Resources</h3>
            <div class="resource-list">
                <a href="https://leetcode.com" target="_blank" class="resource-item">
                    <i class="fas fa-code"></i>
                    <div>
                        <strong>LeetCode</strong>
                        <p>Practice coding problems</p>
                    </div>
                </a>
                <a href="https://freecodecamp.org" target="_blank" class="resource-item">
                    <i class="fas fa-laptop-code"></i>
                    <div>
                        <strong>freeCodeCamp</strong>
                        <p>Free coding tutorials</p>
                    </div>
                </a>
                <a href="https://coursera.org" target="_blank" class="resource-item">
                    <i class="fas fa-graduation-cap"></i>
                    <div>
                        <strong>Coursera</strong>
                        <p>Online courses</p>
                    </div>
                </a>
                <a href="https://github.com" target="_blank" class="resource-item">
                    <i class="fab fa-github"></i>
                    <div>
                        <strong>GitHub</strong>
                        <p>Project repositories</p>
                    </div>
                </a>
            </div>
        </div>
    `;
    
    const resourcesContainer = document.getElementById('resourcesContainer');
    if (resourcesContainer) {
        resourcesContainer.innerHTML = resourcesHTML;
        showSection('resources');
    }
}

// ============ PROGRESS DASHBOARD ============
async function loadProgressDashboard() {
    if (!currentUser) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/test-history/${currentUser.email || 'guest'}`);
        const data = await response.json();
        
        if (data.success) {
            showProgressDashboard(data);
        }
    } catch (error) {
        console.error('Progress load error:', error);
    }
}

function showProgressDashboard(data) {
    const progressHTML = `
        <div class="progress-chart">
            <h3><i class="fas fa-chart-line"></i> Your Test History</h3>
            <div style="margin-top: 1rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem;">
                <div style="padding: 1rem; background: #e0f2fe; border-radius: 8px;">
                    <div style="font-size: 0.9rem; color: #0369a1;">Average Score</div>
                    <div style="font-size: 2rem; font-weight: bold; color: #0c4a6e;">${data.stats.avg_score}%</div>
                </div>
                <div style="padding: 1rem; background: #dcfce7; border-radius: 8px;">
                    <div style="font-size: 0.9rem; color: #166534;">Best Score</div>
                    <div style="font-size: 2rem; font-weight: bold; color: #14532d;">${data.stats.best_score}%</div>
                </div>
                <div style="padding: 1rem; background: #fef3c7; border-radius: 8px;">
                    <div style="font-size: 0.9rem; color: #92400e;">Total Tests</div>
                    <div style="font-size: 2rem; font-weight: bold; color: #713f12;">${data.stats.total_tests}</div>
                </div>
            </div>
            
            ${data.history.length > 0 ? `
                <div style="margin-top: 2rem;">
                    <h4>Recent Tests</h4>
                    <div style="display: flex; flex-direction: column; gap: 1rem; margin-top: 1rem;">
                        ${data.history.slice(0, 5).map(test => `
                            <div style="padding: 1rem; background: #f8fafc; border-radius: 8px; border-left: 4px solid #6366f1;">
                                <div style="display: flex; justify-content: space-between; align-items: center;">
                                    <span style="font-size: 0.9rem; color: #64748b;">${test.timestamp ? test.timestamp.split(' ')[0] : 'Recent'}</span>
                                    <span style="font-weight: bold; color: #6366f1;">${test.score}%</span>
                                </div>
                                <div style="margin-top: 0.5rem; font-size: 0.9rem; color: #475569;">
                                    Score: ${test.correct || 0}/${test.total || 0} correct
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            ` : '<p style="margin-top: 2rem; color: #64748b; text-align: center;">No test history yet. Take a test to see your progress!</p>'}
        </div>
    `;
    
    const progressDashboard = document.getElementById('progressDashboard');
    if (progressDashboard) {
        progressDashboard.innerHTML = progressHTML;
    }
}

// ============ UTILITY FUNCTIONS ============
function showLoading(show) {
    if (show) {
        loadingScreen.style.display = 'flex';
    } else {
        loadingScreen.style.display = 'none';
    }
}

function showNotification(message, type = 'info') {
    const notificationArea = document.getElementById('notificationArea');
    if (!notificationArea) return;
    
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : 
                         type === 'error' ? 'exclamation-circle' : 
                         type === 'warning' ? 'exclamation-triangle' : 'info-circle'}"></i>
        <span>${message}</span>
        <button onclick="this.parentElement.remove()" style="margin-left: auto; background: none; border: none; cursor: pointer; color: #666;">
            &times;
        </button>
    `;
    
    notificationArea.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

async function exportData() {
    const skills = getSkills();
    const branch = document.getElementById('branch')?.value || 'CSE';
    const course = document.getElementById('course')?.value || 'BTech';
    const experience = document.getElementById('experience')?.value || 0;
    const testScore = localStorage.getItem('last_test_score') || 0;
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/export-data`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                name: currentUser?.name,
                email: currentUser?.email,
                skills: skills,
                branch: branch,
                course: course,
                experience: experience,
                test_score: testScore
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showNotification('Data exported successfully!', 'success');
        } else {
            showNotification('Export failed', 'error');
        }
    } catch (error) {
        console.error('Export error:', error);
        showNotification('Export failed', 'error');
    }
}

// Make functions globally available
window.goToQuestion = goToQuestion;
window.prevQuestion = prevQuestion;
window.nextQuestion = nextQuestion;
window.selectAnswer = selectAnswer;
window.generateStudyPlan = generateStudyPlan;
window.showSection = showSection;