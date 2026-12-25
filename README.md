# PromptLab

**An AI-powered adaptive learning platform for Prompt Engineering.**

PromptLab is an educational platform designed to help learners understand, practice, and master Prompt Engineering through structured lessons, personalized exercises, and an AI-powered learning assistant.

The project combines AI, Retrieval-Augmented Generation (RAG), and adaptive learning techniques to provide a more personalized learning experience.

## Features

- **Structured learning paths:** Organized lessons to guide learners through Prompt Engineering concepts.
- **Interactive lessons:** Educational content supported by visual animations.
- **Nova — AI learning assistant:** A conversational assistant powered by Google Gemini.
- **Document-grounded answers:** Nova uses course materials through a hybrid RAG pipeline.
- **Adaptive learning:** Tracks individual skill mastery using Bayesian Knowledge Tracing (BKT).
- **Personalized recommendations:** Suggests learning activities based on learner progress.
- **Adaptive practice:** Selects exercises according to the learner's estimated mastery.
- **AI-generated exercises:** Generates additional exercises using Gemini.
- **Progress tracking:** Maintains individual learning progress in a local database.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| AI assistant | Google Gemini |
| Vector database | ChromaDB |
| Embeddings | multilingual-e5-base |
| Keyword retrieval | BM25 |
| Hybrid ranking | Reciprocal Rank Fusion (RRF) |
| Adaptive learning | Bayesian Knowledge Tracing (BKT) |
| Local learner storage | SQLite |

## Architecture

PromptLab follows a frontend/backend architecture.

### Frontend
The web interface provides:
- Learning paths and lessons
- Interactive educational animations
- Practice activities
- Adaptive practice
- Nova AI assistant
- Learner progress dashboard

### Backend
The FastAPI backend provides endpoints for:
- Learning content
- AI-powered question answering
- RAG initialization and status
- Adaptive learner profiles
- Skill mastery and recommendations
- Exercise selection and answer evaluation

### Retrieval-Augmented Generation

Nova uses a hybrid retrieval pipeline:

1. Course documents are represented using `intfloat/multilingual-e5-base`.
2. ChromaDB performs semantic retrieval.
3. BM25 performs keyword-based retrieval.
4. Reciprocal Rank Fusion combines the retrieval results.
5. Relevant passages are provided to Gemini to generate grounded answers.

The current knowledge base contains 72 bilingual chunks derived from two Prompt Engineering course PDFs.

### Adaptive Learning

The adaptive engine uses Bayesian Knowledge Tracing to estimate learner mastery.

It records learning events and updates skill mastery based on learner answers. Recommendations and exercise difficulty are selected using the learner's observed performance.

## Project Structure

```text
PromptLab/
├── backend/
│   ├── main.py
│   └── services/
│       ├── adaptive/
│       │   ├── engine.py
│       │   ├── exercise_bank.py
│       │   ├── exercise_generator.py
│       │   └── practice.py
│       ├── lessons_data.py
│       └── rag_service.py
├── frontend/
│   ├── index.html
│   ├── css/
│   ├── js/
│   ├── pages/
│   └── animations/
├── data/
│   └── prompt_engineering/
│       ├── pdfs/
│       ├── extracted/
│       └── processed/
├── vector_db/
│   └── pdf_only_prompt_engineering_e5_v1/
├── assets/
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yasminemokhtari/PromptLab.git
cd PromptLab
```

### 2. Create a Python environment

Python 3.11 is recommended.

```bash
conda create -n promptlab python=3.11 -y
conda activate promptlab
```

Alternatively, use a Python virtual environment.

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Open `.env` and add your Google Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Never commit your `.env` file or expose your API key.

## Running PromptLab Locally

PromptLab requires two local servers: one for the backend and one for the frontend.

### 1. Start the backend

From the project root:

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 2. Start the frontend

Open a second terminal, navigate to the project root, and run:

```bash
python -m http.server 5500 --directory frontend
```

Open the application in your browser:

`http://127.0.0.1:5500`

## Main API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/health` | GET | Backend health check |
| `/api/learning-paths` | GET | Retrieve learning paths |
| `/api/lessons` | GET | Retrieve lessons by level |
| `/api/lessons/{lesson_id}` | GET | Retrieve a specific lesson |
| `/api/rag/status` | GET | Check RAG configuration |
| `/api/ask` | POST | Ask Nova a question |
| `/api/adaptive/event` | POST | Record a learning event |
| `/api/adaptive/profile` | GET | Retrieve learner profile |
| `/api/adaptive/recommendations` | GET | Retrieve personalized recommendations |
| `/api/adaptive/practice` | GET | Retrieve adaptive exercises |
| `/api/adaptive/practice/answer` | POST | Submit an exercise answer |

## Data and Storage

- The ChromaDB index is included in the repository.
- The multilingual embedding model is downloaded from Hugging Face when required.
- The adaptive learning database is created locally at `data/adaptive_learning/learning.db`.
- Learner progress databases and API secrets should not be committed to the repository.

An internet connection is required for external AI services and for downloading models when they are not already available locally.

## Current Project Status

PromptLab is an evolving educational prototype.

Its current development focuses on:
- Improving personalized learning recommendations.
- Enhancing Nova's responses using learner context.
- Evaluating adaptive exercise generation.
- Improving the learning interface and educational animations.
- Testing the platform with individual learners.

## Author

**Yasmine Mokhtari**

Engineering Student in Micro & Nano Sensors and Instrumentation

- GitHub: [yasminemokhtari](https://github.com/yasminemokhtari)
