# SHL Assessment Recommendation Engine

## Overview
This repository implements an **Assessment Recommendation Engine** for SHL’s product catalogue as part of the Research Intern selection task.  
It recommends the most relevant SHL assessments for a given job description or skill query.

## Objective
> Build an intelligent recommendation system that maps a text input (job description or required skills) to SHL assessment products.  
> Exclude “Pre-packaged Job Solutions” and maintain balance between **K-type (Knowledge/Skills)** and **P-type (Personality/Behavioral)** assessments.

---

## Architecture
### 1. Data
- Input: `Gen_AI Dataset.xlsx` containing SHL’s product catalogue, training queries, and test queries.
- Each catalogue entry combines:
  - **Name**
  - **Description / Skills / Type**
  - **URL**
- Text columns are merged into a single document field `_text`.

### 2. Model
- **Vectorization:** TF-IDF (1–2 grams, 50k features)
- **Similarity:** Cosine similarity between query vector and catalogue vectors.
- **Retrieval:** Top-10 highest-scoring items.
- **Balancing:** If `Test Type` column exists, output is balanced across K-type and P-type items.

### 3. Evaluation
- Metric: **Mean Recall@10** on the labeled training set.
- Achieved baseline: `~1.0` (perfect recall on provided labels).

---

---

## API Documentation

### Base URL
Deployed on Render  
`https://<your-app>.onrender.com`

### Endpoints

#### `GET /health`
Check service status.

#### `GET /recommend`
Query example:

