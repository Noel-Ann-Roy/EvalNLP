# EvalNLP

**EvalNLP** is a full-stack AI-powered technical interview preparation and automated short-answer grading (ASAG) platform built with **FastAPI**, **React / TypeScript**, and local, CPU-runnable machine learning models. It evaluates **Definition**, **Compare/Contrast**, **Coding**, and **Prompt Generation** questions with deterministic, explainable feedback—no paid external LLM APIs required.

---

## Features

* **Definition Grading:** Splits answers into sentences with spaCy, aligns them to rubric concepts using `all-MiniLM-L6-v2`, and verifies each concept against a fine-tuned DeBERTa-v3 Natural Language Inference (NLI) model (`entailment` / `contradiction` / `neutral`).
* **Compare/Contrast Grading:** Segments compound sentences on contrast conjunctions (`whereas`, `while`, `unlike`, etc.), anchors clauses to side A or B, detects explicit contrast language, and bounds the final score by the weaker side so a strong half cannot mask a weak half.
* **Sandboxed Code Execution:** Runs submitted Python code against test cases in an isolated subprocess with timeouts and OS-enforced memory limits (Windows Job Objects via `ctypes`).
* **Prompt Generation Challenges:** Users attempt to recreate a reference image via text prompts (up to 3 counted tries) processed asynchronously in a single-worker background queue with image similarity scoring.
* **Adaptive Mastery & Analytics:**
  * **Skill Graph:** Tracks per-domain mastery and recalculates effective scores when missed concepts are later resolved.
  * **Knowledge Gap Detection:** Ranks recurring contradictions and omissions by severity.
  * **Adaptive Follow-Ups:** Lets users answer targeted follow-up prompts to flip missed concepts to confirmed.
  * **Personalized Roadmap:** Generates a week-by-week study plan paired with curated CS learning resources.
  * **Activity Tracking:** Includes a 365-day submission heatmap, current/max streaks, and 13 achievement badges.
* **Proctored Mock Interviews:** Timed, fullscreen interview sessions with browser event tracking (tab switches, window blur, paste attempts) and TensorFlow.js webcam monitoring (MediaPipe Face Mesh head-pose/face count and COCO-SSD phone detection).

---

## Screenshots

| Dashboard & Skill Graph | Concept-Level Grading |
| :---: | :---: |
| ![Dashboard](images/p1.png) | ![Evaluation Result](images/p2.png) |

| Sandboxed Coding Editor | Prompt Generation Challenge |
| :---: | :---: |
| ![Coding Question](images/p3.png) | ![Prompt Challenge](images/p4.png) |

| Mock Interview Report | Stats, Heatmap & Badges |
| :---: | :---: |
| ![Interview Report](images/p5.png) | ![Stats](images/p6.png) |

| User Profile & Avatar |
| :---: |
| ![Profile](images/p7.png) |

---

## System Architecture

```mermaid
flowchart TB
    subgraph Frontend ["Frontend (React + TypeScript + Vite)"]
        UI[Pages & Components<br/>Dashboard, Questions, Coding, Prompt, Stats, Profile]
        Proctor[Proctoring Hooks<br/>Fullscreen/Tab + TF.js Face & Phone Detection]
        API_Client[api.ts Client<br/>JWT Bearer Auth]
    end

    subgraph Backend ["Backend (FastAPI)"]
        Routers[REST API Routers<br/>/auth, /questions, /evaluate, /submit-code,<br/>/prompt-questions, /interview, /activity,<br/>/skill-graph, /knowledge-gaps, /roadmap, /follow-up]
        Services[Domain Services<br/>Skill Graph, Mastery, Gaps, Roadmap,<br/>Interview, Activity, Recommendations]
    end

    subgraph Engines ["Evaluation Engines (Local / CPU)"]
        NLP[NLP Pipeline<br/>spaCy Segmentation -> MiniLM Alignment<br/>-> Fine-tuned DeBERTa-v3 NLI Verification]
        Sandbox[Coding Sandbox<br/>Subprocess + Timeout +<br/>Windows Job Object Memory Cap]
        PromptGen[Prompt Image Worker<br/>ThreadPoolExecutor + Generation & Similarity]
    end

    subgraph Storage ["Persistence & Assets"]
        DB[(SQLite via SQLAlchemy<br/>evalnlp.db)]
        Models[Local Model Weights<br/>models/evalnlp_nli_finetuned]
        Static[Static Media<br/>static/prompt_images/]
    end

    UI --> API_Client
    Proctor --> API_Client
    API_Client -->|HTTP / JSON| Routers
    Routers --> Services
    Routers --> NLP
    Routers --> Sandbox
    Routers --> PromptGen
    Services --> DB
    Routers --> DB
    NLP --> Models
    PromptGen --> Static
```

### Evaluation Pipeline (Definition & Compare)

```text
Candidate Answer
   │
   ├─► spaCy Sentence / Clause Segmentation
   ├─► MiniLM Semantic Alignment (rubric claim matching, threshold ≥ 0.35)
   ├─► DeBERTa-v3 NLI Verification (entailment | contradiction | neutral)
   │      • Entailment: +1.0 × weight
   │      • Neutral / Omitted: 0.0 × weight
   │      • Contradiction (prob ≥ 0.5): -0.5 × weight
   └─► Final Score (clamped [0, 1]; compare questions bounded by weaker side) + Template Feedback
```

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python, FastAPI, Uvicorn, SQLAlchemy, SQLite, Pydantic v2, JWT (`python-jose`), `passlib`/`bcrypt` |
| **NLP & ML** | spaCy (`en_core_web_sm`), `sentence-transformers` (`all-MiniLM-L6-v2`), Hugging Face `transformers`, PyTorch, fine-tuned DeBERTa-v3 NLI |
| **Image / Prompt** | Pillow, Diffusers, background `ThreadPoolExecutor` |
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS v4, React Router v7, Monaco Editor, TensorFlow.js (`face-landmarks-detection`, `coco-ssd`) |
| **Testing** | `pytest`, `httpx`, `pytest-asyncio` |

---

## Project Structure

```text
evalnlp/
├── app/
│   ├── core/          # Config, SQLAlchemy DB session, JWT security, auth dependencies
│   ├── models/        # User, Question, Evaluation, FollowUpAttempt, InterviewSession, PromptAttempt
│   ├── nlp/           # Segmentation, MiniLM alignment, DeBERTa-v3 verification, scoring
│   ├── routers/       # FastAPI route handlers
│   ├── sandbox/       # Subprocess Python executor with Windows Job Object limits
│   ├── schemas/       # Pydantic request/response schemas
│   └── services/      # Mastery, skill graph, knowledge gaps, roadmap, activity, interview, prompt worker
├── frontend/
│   └── src/
│       ├── components/ # AppShell, Heatmap, ProgressRing, Modal, ProtectedRoute
│       ├── context/    # AuthContext, ThemeContext
│       ├── hooks/      # useProctoring, useCameraProctoring
│       ├── lib/        # API client, avatar generator, badge image maps
│       └── pages/      # Dashboard, Questions, CodingQuestion, PromptChallenge, Interview, Roadmap, Stats, Profile
├── images/            # README screenshots (p1.png - p7.png)
├── research/          # Synthetic CS NLI dataset generator, splits, and evaluation script
├── scripts/           # Database seeding, migration, and rubric audit scripts
├── tests/             # API, NLP pipeline, and sandbox pytest suites
└── requirements.txt
```

---

## Getting Started (Local Setup)

### Prerequisites
* **Python 3.10+**
* **Node.js 18+**
* **Windows** (required for the current `kernel32` Job Object memory limiter in `app/sandbox/executor.py`)

### 1. Backend Setup

```powershell
# Clone the repository
git clone [https://github.com/Noel-Ann-Roy/EvalNLP.git](https://github.com/Noel-Ann-Roy/EvalNLP.git)
cd EvalNLP

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install Python dependencies and spaCy model
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Create a `.env` file in the project root:

```env
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=sqlite:///./evalnlp.db
DEBUG=true
```

*(Place your fine-tuned DeBERTa-v3 model directory at `models/evalnlp_nli_finetuned` before running NLP evaluations.)*

Seed the database and start the backend server:

```powershell
python -m scripts.seed_data
uvicorn app.main:app --reload
```

The API will run at `http://127.0.0.1:8000` (interactive docs at `http://127.0.0.1:8000/docs`).

### 2. Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

The frontend will run at `http://localhost:5173`.

---

## Running Tests

From the project root with the virtual environment activated:

```powershell
pytest
```

---

## Research & Fine-Tuning

The `research/` directory contains the synthetic computer science NLI dataset generator (`research/generate_dataset.py`) and generated splits (`research/data/train.json`, `research/data/test.json`, `research/data/dataset_stats.json`). The dataset targets implicit-knowledge contradictions, quantifier flips, and topically similar hard negatives across CS domains (DSA, Networking, DBMS, Operating Systems, OOP, Security, Software Engineering).

### NLI Model Evaluation

Evaluated `models/evalnlp_nli_finetuned` on the held-out, balanced 495-example test set (`research/data/test.json`, 165 examples per class):

| Class | Precision | Recall | F1-Score | Support |
| :--- | :---: | :---: | :---: | :---: |
| **Contradiction** | 0.7933 | 0.8606 | 0.8256 | 165 |
| **Entailment** | 0.9118 | 0.7515 | 0.8239 | 165 |
| **Neutral** | 0.8500 | 0.9273 | 0.8870 | 165 |
| **Overall / Macro Avg** | **0.8517** | **0.8465** | **0.8455** | **495** |

* **Overall Accuracy:** **84.65%**

---

## Security & Notes

* Never commit `.env`, `evalnlp.db`, `venv/`, `node_modules/`, or `models/` to version control.
* `app/sandbox/executor.py` uses Windows Job Objects for hard memory caps; running on Linux/Docker requires swapping that limiter to `resource.setrlimit` or container cgroups.