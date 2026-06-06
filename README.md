===================📘 School Performance AI Agent==================
An AI-powered multi-agent system built using LangGraph, LangChain, Ollama (Llama3.1), and PostgreSQL to analyze school performance data and generate intelligent academic insights.

🚀 Overview

This project is a graph-based AI workflow system that:

Fetches academic data from PostgreSQL
Maps teachers to subjects and classes
Extracts student marks from structured JSON data
Analyzes performance using AI-driven logic
Provides fallback mechanisms for missing dat
Generates final academic performance reports

============= Core Features===============
🏫 School directory selection system
📚 Subject-based filtering
👨‍🏫 Teacher-class mapping
📊 Student performance analytics
🔄 Automatic fallback to latest available term
🤖 LLM-powered interaction using Ollama
🧩 Graph-based workflow using LangGraph

====================🏗️ System Architecture=================

The system is built using a multi-agent graph pipeline:

START
  ↓
Directory Agent (School + Subject selection)
  ↓
Performance Analyst (Class + Term selection)
  ↓
Fallback Agent (if no data found)
  ↓
Analytics Agent (final report generation)
  ↓
END

Take reference from the ai agent(1)  to understand the flow of the system and how agents interact with each other to achieve the desired outcome.

=========================📁 Project Structure=================
school-agent/
│
├── app/
│   ├── main.py              # Entry point
│   ├── agents/             # LLM configuration
│   ├── graph/              # LangGraph workflow & nodes
│   ├── tools/              # Database tools (@tool functions)
│   ├── state/              # Agent state definition
│   ├── config/             # Database configuration
│
├── graph.png               # Generated workflow visualization
├── requirements.txt
└── README.md

===================Create Virtual Environment (Optional)====================
Create a virtual environment for your project:
python3 -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows



===================Install Dependencies================

pip install -r requirements.txt


===================Setup PostgreSQL Database==============
Update your DB credentials in:
app/config/settings.py
DB_PARAMS = {
    "dbname": "school_management",
    "user": "postgres",
    "password": "postgres",
    "host": "localhost",
    "port": 5434
}


===================== Setup Ollama ====================
Make sure Ollama is installed and running:
ollama run llama3.1

==================== RUN THE APPLICATION ====================
python -m app.main

Output Example
==================== ANALYTICS ====================

Mathematics REPORT:

Student 1: 78 / 100
Student 2: 85 / 100
Student 3: 66 / 100

Average Percentage: 76.33%
Status: Satisfactory

