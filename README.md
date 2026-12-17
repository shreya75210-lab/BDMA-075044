# BDMA — Individual Assignments

**Student:** Shreya Khandelwal  
**Roll number:** 075044  
**Course:** Big Data Analytics

**FORE SCHOOL OF MANAGEMENT**

This public repository contains the two individual BDMA submissions.

- [Assignment 1 — MongoDB Basics & Data Preparation](assignment1/README.md): campus-bookstore document model, reproducible synthetic dataset, documented cleaning cases and MongoDB queries.
- [Assignment 2 — Formula 1 Constructor Performance Analysis](assignment2/README.md): F1DB 2015–2026 dataset with constructor reliability and leading-driver points-concentration analyses, implemented through original MongoDB aggregation pipelines.

## Reproducibility

Assignment 1 uses a fixed-seed synthetic dataset. Assignment 2 uses the attributed F1DB release v2026.23.0 processed subset under CC BY 4.0. The GitHub Actions workflow validates source data, imports the collections into MongoDB 7.0, executes the submitted aggregation scripts and commits actual query output transcripts.

## AI disclosure

An AI assistant helped draft the initial structure, data checks, query pipelines and documentation. The student remains responsible for reviewing the source data, reproducing the queries, checking outputs and explaining the analysis.

## Security

Never commit passwords, Atlas connection strings, API keys or .env files.
