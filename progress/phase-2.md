# Phase 2: Intelligent Search & Similarity

## Overview
In this phase, we implemented knowledge retrieval capabilities using vector embeddings. This empowers the Personal Diary application with core features to intelligently search past entries and discover implicitly related thoughts, alongside a robust evaluation system to ensure search quality.

## Core Features Implemented

### 1. Search Your Thoughts
We implemented an intelligent, semantic search endpoint that allows users to find journal entries using conceptual meaning rather than just exact keyword matches. The core retrieval strategy involves:
- **Initial Candidate Pool**: Queries the database to retrieve up to 50 highly-relevant candidates utilizing `pgvector`.
- **Semantic & Lexical Fusion**: Candidates are ranked by a composite `final_score` that aggregates semantic relevance (`1 - cosine_distance`) with a lexical modifier (a `+0.1` boost for exact occurrences of non-stopwords in the journal content).
- **Min-Max Normalization & Dynamic Thresholding**: Scales candidate similarity scores dynamically using min-max normalization. It then applies a relative threshold (e.g., `> 0.65` for Gemini constraints) to rigorously filter out noise before ultimately returning the top 10 results.
- **Location**: `src/services/journal_entries.py` (`search_entries`)

### 2. Find Similar Thoughts
We introduced a feature that surfaces related or similar journal entries for a specific thought, allowing users to effortlessly reflect on recurring themes over time. The strategy involves:
- **Cosine Distance Candidates**: First, retrieves up to 50 neighbor candidates by directly querying the database for entries with the smallest cosine distances relative to the active entry's embedding.
- **Decay-Based Recency Bonus**: Post-processes and re-ranks candidates in-memory. A fractional recency factor is applied (a `+0.01` baseline bonus that logarithmically decays over a `30-day` window). This gently elevates newer relevance without drowning out potent historical connections, before selecting the top 10 thoughts.
- **Location**: `src/services/journal_entries.py` (`get_similar_entries`)

### 3. Similarity Search Evaluations (Evals)
To guarantee the quality of these AI features, we introduced a structured evaluation reporting suite measuring key information retrieval metrics.
- **Metrics Tracked**: Computes `precision@k`, `recall@k`, and `mean reciprocal rank (MRR)` across a seeded diary evaluation dataset.
- **Automated Seeding & Reporting**: A CLI script to run evaluations natively, match entries based on `created_date`, `category`, and `content`, and generate JSON performance reports.
- **Locations**: 
  - `src/services/search_evaluation.py`
  - `src/seeds/evaluate_similarity_search.py`
