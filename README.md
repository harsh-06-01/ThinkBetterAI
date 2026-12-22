
# 🧠 ThinkBetter AI

### Better thinking. Better decisions.

An AI-powered coaching platform that helps individuals develop independent reasoning, challenge assumptions and make more informed decisions without direct communication between the coach and learner.

Built as a working prototype for the Wysa Technical Product Intern assignment.

## 1. Problem Statement

Traditional coaching relies heavily on direct communication between a coach and a learner.

But can a coach improve someone's thinking without ever having a direct conversation with them?

ThinkBetter AI explores this challenge by introducing an intelligent intermediary that translates a coach's intent into personalised, reflective coaching conversations.

## 2. Proposed Solution

The platform connects two distinct users:

### Coach (User A)

- Defines a coaching objective.
- Selects thinking principles.
- Creates and updates coaching frameworks.
- Monitors learner progress.
- Cannot access private learner conversations through the coach dashboard.

### Learner (User B)

- Receives a personalised coaching framework.
- Describes a problem or decision.
- Participates in AI-guided reflective conversations.
- Challenges assumptions and explores alternatives.
- Submits a final reflection.
- Receives detailed reasoning feedback.

The coach and learner never communicate directly.

## 3. Core Product Features

- Role-based authentication.
- Separate coach and learner dashboards.
- Customisable coaching frameworks.
- Framework versioning.
- Context-aware AI coaching conversations.
- Persistent conversation history.
- Baseline and final reasoning evaluation.
- Five-dimensional evaluation rubric.
- Coach progress analytics.
- Privacy-conscious data retrieval.
- Persistent session and evaluation storage.

## 4. Product Architecture

```mermaid
graph TD
    A["Coach"] --> B["Coaching Framework"]
    B --> C["AI Coaching Engine"]
    D["Learner"] --> C
    C --> E["Reflective Conversation"]
    E --> F["Final Reflection"]
    F --> G["Evaluation Engine"]
    G --> H["Learner Feedback"]
    G --> I["Coach Progress Dashboard"]
    B --> J[("SQLite Database")]
    E --> J
    G --> J
```

The AI acts as an intermediary between the coach's intent and the learner's experience.

Each session is linked to a specific framework version so that subsequent framework updates do not change the original coaching context.

## 5. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| User interface | Streamlit |
| AI model | Gemini 3.5 Flash-Lite |
| AI integration | Google GenAI SDK |
| Database | SQLite |
| Data processing | Pandas |
| Visualisation | Altair |
| Configuration | python-dotenv |
| Password hashing | PBKDF2-HMAC-SHA256 |

## 6. Measuring Thinking Progress

The evaluation engine compares the learner's initial problem statement with their final reflection.

Both are assessed using the same five-dimensional rubric.

| Dimension | Maximum score |
|---|---:|
| Identifying assumptions | 20 |
| Evidence-based reasoning | 20 |
| Considering alternatives | 20 |
| Logical reasoning | 20 |
| Decision clarity | 20 |
| Total | 100 |

### Example Demonstration

A fictional learner assumes that receiving no interview calls means they should change their career.

Through guided questioning, the learner considers alternative explanations, identifies missing evidence and develops an action plan.

| Metric | Demonstration result |
|---|---:|
| Baseline score | 6/100 |
| Final score | 88/100 |
| Score change | +82 points |

These results illustrate the evaluation workflow using one demonstration session.

They do not establish scientifically validated improvement in critical thinking.

## 7. Key Product Decisions

### Guided questioning instead of direct advice

The AI encourages learners to examine their reasoning rather than simply providing solutions.

This supports independent decision-making.

### Structured coaching frameworks

The coach communicates intent through objectives and thinking principles rather than direct messages.

This allows the AI to personalise its guidance.

### Framework versioning

Each session retains its original framework reference, preserving coaching context and supporting traceability.

### Privacy-conscious coaching

The coach dashboard retrieves progress metrics without exposing the learner's original problem, conversation history or final reflection.

### Lightweight architecture

Streamlit and SQLite were selected to prioritise a functional, testable prototype within a limited development timeframe.

## 8. Project Structure

```text
ThinkBetterAI/
├── .streamlit/
│   └── config.toml
├── app.py
├── database.py
├── ai_coach.py
├── evaluation.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

### Module Responsibilities

- `app.py`: User interface, authentication flow and dashboards.
- `database.py`: Database initialisation, persistence and ownership-filtered queries.
- `ai_coach.py`: AI-powered coaching conversations.
- `evaluation.py`: Structured reasoning evaluation.
- `config.toml`: Application theme and configuration.

## 9. Installation and Setup

### Prerequisites

- Python 3.12
- Git
- Google Gemini API key with access to the configured model
- Internet connection

### Step 1: Clone the repository

```bash
https://github.com/harsh-06-01/ThinkBetterAI
cd ThinkBetterAI
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Windows CMD:

```cmd
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure the Gemini API key

Obtain an API key from Google AI Studio:

https://aistudio.google.com/

Create a `.env` file in the project root using `.env.example` as a reference.

```env
GEMINI_API_KEY=your_api_key_here
```

API access, model availability and usage quotas depend on the Google account and project.

Never commit the actual API key to version control.

### Step 5: Run the application

```bash
python -m streamlit run app.py
```

Open:

http://localhost:8501

The application initialises its local database and demo accounts.

## 10. Demo Accounts

| Role | Username | Password |
|---|---|---|
| Coach | coach | coach123 |
| Learner | learner | learner123 |

These credentials are intended exclusively for local demonstration purposes.

## 11. Suggested Demo Workflow

1. Sign in as the coach.
2. Select the learner.
3. Define a coaching objective.
4. Select relevant thinking principles.
5. Save the coaching framework.
6. Sign out and sign in as the learner.
7. Start a coaching session using a fictional problem.
8. Respond to the AI's reflective questions.
9. Submit a final reflection and complete the evaluation.
10. Review the reasoning scores and feedback.
11. Sign in as the coach again.
12. Review learner progress without accessing private conversations.

A fresh installation starts without the previously recorded demonstration session.

## 12. Testing and Validation

The following functional tests were performed successfully:

- Valid coach and learner authentication.
- Invalid credential rejection.
- Empty coaching objective validation.
- Empty thinking principles validation.
- Empty learner problem validation.
- Completed session handling.
- Evaluation persistence.
- Role separation.

Additional database tests verified that unassociated user IDs could not retrieve protected sessions, conversations, evaluations or coach progress through the tested functions.

Dependency compatibility and Python syntax checks also passed.

These tests are not a comprehensive security audit.

## 13. Assumptions and Limitations

- The initial prototype focuses on a one-coach, one-learner demonstration.
- AI-generated scores are experimental and may vary across repeated evaluations.
- Differences in response length and detail may influence evaluation scores.
- The evaluation rubric has not been scientifically validated.
- SQLite and Streamlit are suitable for this prototype but require further assessment for production-scale deployment.
- Demo credentials are not suitable for production use.
- Learner inputs are processed by an external AI service.
- The application is not a therapy service or mental health assessment tool.

Only fictional, non-sensitive information should be used during demonstrations.

## 14. Future Improvements

- Collect comparable baseline and final reasoning responses.
- Validate the evaluation rubric against human reviewers.
- Measure reasoning improvement across unfamiliar problems.
- Evaluate long-term retention of thinking skills.
- Improve prompt-injection resistance and AI safety testing.
- Introduce secure account management and coach-learner assignments.
- Implement consent, data retention and deletion controls.
- Introduce production-grade database and deployment infrastructure.

## 15. AI Usage Disclosure

Google Gemini powers the application's coaching conversations and reasoning evaluations.

I implemented and tested the application locally, resolved model availability issues, verified database persistence, tested role separation and access restrictions, and validated the application workflows.

During testing, I identified variation in AI-generated evaluation scores. This limitation is explicitly acknowledged rather than presenting the scores as validated evidence of learning improvement.

## Author

Harshavardhan Pathakji

