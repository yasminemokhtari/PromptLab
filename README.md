# PromptLab

**An AI-powered adaptive learning platform for Prompt Engineering.**

PromptLab is an educational prototype designed to help learners understand and practice prompt engineering through a personalized learning experience.

## Features

- **Initial diagnostic:** An 8-question assessment to identify the learner's level, strengths, and areas for improvement.
- **Personalized learning path:** Learning recommendations based on diagnostic results.
- **AI-powered tutor:** A conversational assistant that answers questions using the course materials.
- **Grounded answers:** Responses supported by relevant passages retrieved from the course documents.
- **Bilingual resources:** French and English learning materials.

## Technology Stack

| Component | Technology |
|---|---|
| User interface | Streamlit |
| Language model | Google Gemini |
| Vector database | ChromaDB |
| Embedding model | multilingual-e5-base |
| Retrieval | Dense retrieval, BMS5, Reciprocal Rank Fusion |
| Programming language | Python |

## Architecture

PromptLab uses a hybrid retrieval pipeline:

1. Course passages are embedded using `intfloat/multilingual-e5-base`.
2. ChromaDB retrieves semantically relevant passages.
3. BMS5 performs complementary keyword-based retrieval.
4. Reciprocal Rank Fusion combines the retrieval rankings.
5. Retrieved passages provide context to Gemini for grounded answers.

The current knowledge base contains 72 bilingual chunks derived from two Prompt Engineering course PDFs.

## Project Structure


```text
PromptLab/
└...
  app.py
  scripts/
    diagnostic.py
    rag_service_pdf_only_v1.py
    build_pdf_only_corpus_v1.py
    build_pdf_only_chroma_v1.py
  data/prompt_engineering/processed/
  vector_db/pdf_only_prompt_engineering_e5_v1/
  requirements.txt
  .env.example
  README.md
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

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project root using `.env.example` as a template.

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your own Gemini API key.

**Never commit your `.env` file or expose your API key.**

### 5. Run the application

```bash
streamlit run app.py
```

## Rebuilding the Knowledge Base

A prebuilt ChromaDB index is included in the repository.

To rebuild the corpus and vector database, run:

```bash
python scripts/build_pdf_only_corpus_v1.py
python scripts/build_pdf_only_chroma_v1.py
```

The embedding model is downloaded automatically from Hugging Face if it is not already available locally. An internet connection is required for the initial download.

## Environment Variables

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | API key required to access Google Gemini |

## Project Status

PromptLab is an educational prototype focused on Prompt Engineering, personalized learning, and PDF-grounded question answering.

## Author

**Yasmine Mokhtari**

Engineering Student in Micro & Nano Sensors and Instrumentation

[GitHub](https://github.com/yasminemokhtarii)