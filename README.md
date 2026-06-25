# SemanticHire

An AI-powered candidate ranking system that goes beyond keyword matching by using semantic search and structured candidate analysis.

## Problem Statement

Traditional Applicant Tracking Systems (ATS) rely heavily on keyword matching, causing highly relevant candidates to be overlooked while surfacing less suitable profiles.

SemanticHire aims to rank candidates the way a recruiter would by understanding the semantic meaning of candidate profiles instead of simply counting keyword matches.

---

## Features

* Semantic candidate-job matching using Sentence Transformers
* A semantic retrieval and recruiter reasoning engine. based on semantic similarity, skills
experience, and recruiter signals
* Section-wise profile understanding (Summary, Career History, Skills)
* Candidate explanation module showing why a candidate was selected
* Fast retrieval pipeline for large candidate datasets
* Support for 100,000+ candidate profiles using JSONL processing

---

## Tech Stack

* Python
* Sentence Transformers
* Scikit-learn
* NumPy
* JSON
* Hugging Face Transformers

---

## Project Structure

```text
SemanticHire/
│
├── data/
├── src/
│   ├── candidate_parser.py
│   ├── ranker.py
│   ├── scorer.py
│   ├── retriever.py
│   ├── pipeline.py
│   └── explainer.py
│
├── main.py
├── test_pipeline.py
├── requirements.txt
└── README.md
```

---

## Pipeline

```
Job Description
        │
        ▼
Fast Candidate Retrieval
        │
        ▼
Semantic Section Matching
   ├── Summary
   ├── Career History
   └── Skills
        │
        ▼
Hybrid Scoring
        │
        ▼
Candidate Ranking
        │
        ▼
Top Candidate Explanation
```

---

## Current Progress

* Candidate profile parser
* Sentence Transformer embeddings
* Semantic similarity ranking
* Hybrid scoring pipeline
* Candidate explanation engine
* Fast filtering for large datasets
* Section-wise semantic matching
* JSONL support for 100k+ candidates

---

## Future Improvements

* Career trajectory analysis
* Recency-aware skill weighting
* Company and domain context matching
* Dynamic job description parsing
* Explainable AI recruiter dashboard
* Streamlit-based recruiter interface

---

## Installation

```bash
git clone <repository-url>

cd SemanticHire

python -m venv .venv

source .venv/bin/activate
# Windows:
# .venv\Scripts\activate

pip install -r requirements.txt
```

---

## Run

```bash
python test_pipeline.py
```

---

## Vision

SemanticHire is designed to help recruiters discover candidates based on true role fit rather than simple keyword overlap by combining semantic understanding with recruiter-inspired ranking signals.
