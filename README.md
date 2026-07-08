# SemanticHire – AI-Powered Semantic Candidate Ranking Engine

SemanticHire is an AI-powered candidate ranking system that matches resumes with job descriptions using semantic search, transformer-based reranking, and recruiter-inspired evaluation instead of traditional keyword matching.

## Features

- Semantic resume retrieval using Sentence Transformers
- Dense vector search with FAISS
- CrossEncoder-based semantic reranking
- Recruiter intelligence scoring engine
- Human-readable candidate reasoning
- End-to-end candidate ranking pipeline

---

## Architecture

```
                 Job Description
                        │
                        ▼
          Sentence Transformer Embedding
                        │
                        ▼
              FAISS Vector Retrieval
                        │
                        ▼
           CrossEncoder Semantic Reranking
                        │
                        ▼
            Recruiter Intelligence Engine
        ┌─────────────────────────────────┐
        │ • Role Alignment                │
        │ • Relevant Experience           │
        │ • Skill Evidence                │
        │ • Career Trajectory             │
        │ • Job Stability                 │
        │ • Quantified Impact             │
        │ • Resume Consistency            │
        │ • Employment Gaps               │
        └─────────────────────────────────┘
                        │
                        ▼
              Final Candidate Ranking
```

---

## Tech Stack

- Python
- Sentence Transformers
- FAISS
- CrossEncoder
- NumPy
- Scikit-learn
- Natural Language Processing
- Semantic Search
- Information Retrieval

---

## Project Workflow

1. Convert candidate profiles into dense vector embeddings.
2. Build a FAISS vector index for efficient retrieval.
3. Retrieve semantically similar candidates for a given job description.
4. Rerank retrieved candidates using a CrossEncoder.
5. Evaluate candidates using recruiter-inspired scoring.
6. Generate recruiter reasoning and final ranking.

---

## Repository Structure

```
SemanticHire
│
├── src
│   ├── recruiter_engine.py
│   ├── reranker.py
│   ├── retriever.py
│   ├── pipeline.py
│   ├── ranker.py
│   ├── candidate_parser.py
│   ├── reasoning.py
│   └── data_loader.py
│
├── build_embeddings.py
├── build_faiss_index.py
├── generate_submission.py
├── app.py
├── requirements.txt
└── README.md
```

---

## Key Highlights

- Indexed and searched over **100,000 candidate profiles**.
- Combined semantic retrieval with transformer-based reranking.
- Designed a recruiter intelligence engine that evaluates candidates on multiple hiring dimensions.
- Generated explainable recruiter-style reasoning for every recommendation.

---

---

## Sample Output

The project generates a ranked list of candidates for a given Job Description.

- The **Top 100 ranked candidates** along with their recruiter scores and reasoning can be viewed by running `output.py`.
- Each candidate includes:
  - Candidate ID
  - Rank
  - Overall Score
  - Recruiter Reasoning
  - Detailed evaluation breakdown

Example:

```text
Rank 1
Candidate : CAND_0006567
Role : Senior AI Engineer
Company : Meta

Overall Score : 0.81

Reasoning:
Strong role alignment, significant AI experience, and proven search/ranking expertise.
Interview should validate unsupported listed skills.
```

## Future Improvements

- Hybrid BM25 + Dense Retrieval
- LLM-based recruiter reasoning
- Learning-to-Rank models
- Interactive recruiter dashboard
- Real-time candidate search API

---

## Author

**Gunja**

B.Tech Computer Engineering  
Thapar Institute of Engineering & Technology