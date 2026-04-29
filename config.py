# ============================================================
#  config.py — Your profile + settings
#  Secrets are loaded from .env — never hardcode keys here
# ============================================================

import os
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env file

# ------ Groq API (FREE — no credit card, works in India) ------
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL        = "llama-3.3-70b-versatile"   # free tier: 14,400 requests/day

# ------ Gmail Settings ------
GMAIL_ADDRESS      = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

# ------ Send Settings ------
EMAILS_PER_DAY      = 20   # keep this <= 20 to avoid Gmail spam flags
DELAY_BETWEEN_SENDS = 45   # seconds between each email send

# ------ Your Profile ------
PROFILE = """
Name: Tejasveer Singh
Email: tejasveersingh3010@gmail.com
Phone: +91 9324169543
LinkedIn: linkedin.com/in/tejasveer-singh-898213276
GitHub: github.com/TejasveerSingh3010

Education:
  - B.Tech Computer Science (Minor: AI & ML) — Manipal Institute of Technology
    CGPA: 6.97/10 | Graduating: May 2027

Internship Experience:
  - IT Intern @ Nirmal Bang Group (Dec 2025 - Jan 2026, Mumbai)
    Built a responsive internal dashboard and personal portfolio website.
    Translated functional requirements into production-ready UI components.
  - Data Analytics Intern @ ScatterPie Analytics (Jun 2024 - Jul 2024, Mumbai)
    Built Tableau dashboards, cleaned real-time datasets, generated realistic dummy data.

Technical Projects:
  - IoT Big Data Analytics: Built a Kafka-Spark-HDFS pipeline for streaming IMU sensor data.
    Achieved sub-second latency and ~5x higher throughput than a conventional Python pipeline.
  - Multi-Camera Vehicle Tracking: OpenCV system for vehicle and license-plate detection across
    non-overlapping cameras using Tesseract OCR and temporal logic for cross-camera tracking.
  - SER-Net (Speech Emotion Recognition): Feature-fusion model (MFCC, Chroma, Mel spectrogram)
    using a dense neural network. Achieved 85-88% accuracy on TESS dataset, real-time capable.
  - Parallel Computing (CUDA): High-performance GPU computing project using CUDA.
  - Deep Learning Project: End-to-end deep learning model implementation.
  - Food Ordering Web App: Full-stack web development project (React, Node.js).
  - Brand Recognition Research: Ongoing research project in computer vision / brand detection.
  - Smart Agent for Turn-Based Games: Minimax + Alpha-Beta pruning for Tic Tac Toe & Connect 4.
    Documented in IEEE format.
  - Pharmacy Inventory Management: SQL-based system with web frontend for stock and billing.

Skills:
  Languages:   Python, C/C++, Java, JavaScript
  Web:         React, HTML, CSS, Node.js
  ML/Data:     NumPy, Pandas, PySpark, OpenCV, CUDA, MATLAB
  Big Data:    Kafka, Spark, HDFS
  Tools:       Tableau, Git/GitHub, Linux, LaTeX
  Coursework:  AI, Machine Learning, OS, DBMS, DAA, Linear Algebra, Probability, Optimization
  Certs:       Google Data Analytics, Meta App Development, Stanford ML (Coursera)
"""

# ------ Project Relevance Map ------
ROLE_PROJECTS = {
    "ml_ai": [
        "SER-Net (Speech Emotion Recognition) — 85-88% accuracy on TESS dataset",
        "Multi-Camera Vehicle Tracking using OpenCV and Tesseract OCR",
        "Deep Learning project (end-to-end model implementation)",
        "Parallel Computing with CUDA — GPU-accelerated workloads",
        "Brand Recognition research (ongoing)",
    ],
    "swe": [
        "IoT Big Data Analytics — Kafka-Spark-HDFS pipeline with sub-second latency",
        "Food Ordering Web App — full-stack (React, Node.js)",
        "Pharmacy Inventory Management — SQL + web frontend",
        "Multi-Camera Vehicle Tracking — cross-camera system design",
    ],
    "data": [
        "IoT Big Data Analytics — Kafka-Spark-HDFS pipeline, ~5x throughput improvement",
        "ScatterPie Analytics internship — Tableau dashboards and real-time data cleaning",
        "SER-Net — feature engineering (MFCC, Chroma, Mel spectrogram)",
        "Smart Agent — algorithmic thinking and optimization",
    ],
}