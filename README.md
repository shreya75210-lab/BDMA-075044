# BDMA — Individual Assignments

**Student:** Shreya Khandelwal  
**Roll number:** 075044  
**Course:** Big Data Management & Analytics

This public repository contains the two individual submissions required for the BDMA course.

## Submissions

1. [Assignment 1 — MongoDB Basics & Data Preparation](assignment1/README.md)  
   Reproducible synthetic campus-bookstore dataset, document model, data dictionary, pre-import validation evidence, MongoDB validation checks, basic queries and relationship-aware aggregations.

2. [Assignment 2 — Two Business Problems, Analysed With Queries](assignment2/README.md)  
   UCI Online Retail source data preparation, data-quality checks, two business problem statements and MongoDB aggregation pipelines for customer purchasing behaviour and product/monthly sales.

## Reproducibility and integrity

- Assignment 1 uses a fixed-seed synthetic dataset and clearly labels it as synthetic.
- Assignment 2 does not redistribute the UCI workbook. Download it from the source and follow the preparation instructions in its README.
- Query outputs that depend on MongoDB or the UCI source are not fabricated. Run the scripts and retain the actual output evidence before submission.
- Never commit passwords, Atlas connection strings, API keys or `.env` files.
- AI assistance is disclosed in both assignment READMEs. The student is responsible for verifying, adapting and explaining every query, result and conclusion.

## Required environment

Python 3.10+, MongoDB Community Server or MongoDB Atlas, `mongoimport` and `mongosh`. Setup and execution instructions are provided in each assignment folder.
