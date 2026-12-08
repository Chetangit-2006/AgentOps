# AgentOps

### AI Agent Testing, Monitoring and Reliability Platform

AgentOps is a platform designed to evaluate AI agent responses, run reusable test cases, and monitor evaluation performance. It provides multiple evaluation methods to help developers understand whether an AI system is producing reliable and relevant outputs.


AgentOps helps developers evaluate AI-generated outputs by comparing expected and actual responses using exact matching, semantic similarity, and AI-based judging. It also provides reusable test cases, automated test execution, evaluation history, and performance metrics to help assess the reliability of AI-powered applications.


The project combines a **FastAPI backend**, a **React and TypeScript frontend**, and **SQLite** for storing evaluation data.


## Dashboard Preview

### Overview
![AgentOps Overview](docs/screenshots/overview.png)

### Evaluations
![Evaluation Dashboard](docs/screenshots/evaluations.png)

### Monitoring
![Monitoring Dashboard](docs/screenshots/monitoring.png)

### Test Case Management
![Test Cases](docs/screenshots/test-cases.png)

### Automated Test Runs
![Test Runs](docs/screenshots/test-runs.png)

## Key Features

- **Exact Evaluation:** Checks whether an actual response matches the expected response.
- **Semantic Evaluation:** Compares responses based on meaning rather than exact wording.
- **AI-Based Evaluation:** Uses a Gemini-powered judge to assess AI-generated responses.
- **Evaluation History:** Stores and displays previous evaluation results.
- **Test Case Management:** Create, view, and manage reusable test cases.
- **Automated Test Runs:** Execute saved test cases and record their results.
- **Performance Metrics:** Track pass rates, evaluation methods, and test-run statistics.
- **API Validation and Reliability:** Includes request validation, SQLite transaction handling, CORS configuration, and rate limiting.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | SQLite |
| AI Integration | Google Gemini |
| Testing | Pytest |
| Code Quality | ESLint |
| Version Control | Git, GitHub |

## Project Architecture

```text
AgentOps/
│
├── app/
│   ├── api/
│   ├── core/
│   ├── db/
│   │   ├── database.py
│   │   ├── evaluation_repository.py
│   │   ├── test_case_repository.py
│   │   └── test_run_repository.py
│   │
│   ├── services/
│   │   ├── ai_judge.py
│   │   ├── evaluator.py
│   │   ├── metrics.py
│   │   ├── semantic_evaluator.py
│   │   ├── test_run_metrics.py
│   │   └── test_runner.py
│   │
│   ├── config.py
│   └── main.py
│
├── frontend/
│   └── src/
│
├── tests/
│
├── .env.example
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Chetangit-2006/AgentOps.git
cd AgentOps
```

### 2. Set up the Python environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

Add your Gemini API key to `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Keep your `.env` file private. Never commit API keys or other secrets to GitHub.

### 4. Start the backend

From the project root:

```bash
uvicorn app.main:app --reload
```

The backend will be available at:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

### 5. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite in your terminal.

## Running Tests

From the project root, activate the virtual environment and run:

```bash
pip install -r requirements-dev.txt
python -m pytest -v
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check backend health |
| POST | `/evaluate` | Evaluate an AI response |
| GET | `/evaluations` | Retrieve evaluation history |
| GET | `/metrics` | Retrieve evaluation metrics |
| GET | `/analytics/methods` | View method-wise analytics |
| GET / POST | `/test-cases` | Retrieve or create test cases |
| GET / DELETE | `/test-cases/{id}` | Retrieve or delete a test case |
| POST | `/test-cases/{id}/run` | Run a saved test case |
| GET | `/test-runs` | Retrieve test-run history |
| GET | `/test-run-metrics` | Retrieve test-run metrics |

## Current Project Status

The initial version includes the backend evaluation services, database layer, test case management, monitoring metrics, and React frontend.

The backend test suite currently passes **40 tests**. The frontend ESLint check and production build also pass.

## Future Improvements

- Expand evaluation strategies and benchmarking capabilities.
- Improve monitoring and historical analytics.
- Add more comprehensive integration tests.
- Introduce support for additional AI model providers.
- Improve deployment and production configuration.

## Author

Developed as a software engineering project focused on AI agent evaluation, testing, and reliability.