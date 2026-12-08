# Project Report: AI-Based Resume Screening and Job Recommendation System

## Abstract
This project provides a web application that extracts text from candidate resumes, detects technical skills, compares candidate profiles with job descriptions, and recommends relevant job openings. It uses Python, Streamlit, SQLite, TF-IDF and cosine similarity.

## Objectives
1. Provide candidate, recruiter and administrator workflows.
2. Extract readable text from PDF, DOCX and TXT resumes.
3. Identify skills from a curated keyword list.
4. Rank jobs using required-skill overlap and text similarity.
5. Store users, resumes, jobs and applications in SQLite.

## Architecture
Streamlit UI -> application modules -> SQLite database.
Resume parser extracts text; skill matcher identifies skills and computes matching scores.

## Matching method
Required-skill score = (number of matched required skills / number of required skills) x 100.
Text similarity = cosine similarity between TF-IDF vectors of resume text and job description.
Final score = 0.70 x required-skill score + 0.30 x text similarity.

## Database
Tables: users, jobs, resumes, applications. Foreign keys maintain relationships; a unique constraint prevents duplicate applications by the same candidate for the same job.

## Testing
Run `python -m compileall .` to check Python syntax. Run the setup commands in README and verify registration, login, resume upload, recommendations and application submission manually.

## Limitations
Scanned PDF OCR, advanced entity extraction, external job-board integration and production deployment security are outside this baseline implementation.
