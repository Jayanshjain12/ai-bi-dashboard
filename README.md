# Conversational AI Business Intelligence Dashboard

An AI-powered web application that allows users to ask business analytics questions in natural language and automatically generates interactive dashboards, charts, and insights from a database.

The system behaves like a simplified version of tools such as Tableau, Power BI, or ThoughtSpot but powered by conversational AI.

## Core Features
1. **Natural Language Query**: Users can type questions in plain English.
2. **AI SQL Generator**: Converts the text into SQLite queries automatically.
3. **Smart Chart Recommendation**: Automatically selects the best visualization based on query structure (Line chart for trends, Bar chart for comparisons, Pie chart for distributions).
4. **Interactive Dashboard**: View charts, data tables, filter options, and download functionality all in one place.
5. **AI Insight Generator**: Automatically generates concise business takeaways based on the queried data.
6. **Dataset Upload**: Upload your own CSV file to instantly generate dashboards.

## System Architecture

`User Question` -> `Streamlit Frontend` -> `FastAPI Backend` -> `AI Model (Natural Language to SQL)` -> `Database Query Execution` -> `Results Returned` -> `Chart Generator (Plotly)` -> `Dashboard + AI Insights`

## Tech Stack
- **Frontend**: Streamlit, Plotly
- **Backend**: FastAPI, Pandas, SQLAlchemy
- **AI/NLP**: OpenAI GPT-3.5-turbo models

## Installation Steps

1. **Navigate** to the project directory:
   ```bash
   cd ai-bi-dashboard
   ```
2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Initialize Database** (or just run the server, it will prompt to upload data if missing):
   ```bash
   python generate_data.py
   python -m backend.database
   ```
   *Note: `generate_data.py` creates a sample dataset `dataset/sales.csv`.*

## How to Run

1. **Start the FastAPI Backend**:
   Open a terminal in the `ai-bi-dashboard` directory and run:
   ```bash
   uvicorn backend.api:app --reload
   ```
   The API will be available at `http://localhost:8000`.

2. **Start the Streamlit Frontend**:
   Open another terminal in the same directory and run:
   ```bash
   streamlit run frontend/app.py
   ```
   The dashboard will automatically open in your default browser.

3. **Provide OpenAI API Key**:
   You must either set the `OPENAI_API_KEY` environment variable on the terminal where the FastAPI backend runs, or input it directly in the Streamlit Sidebar under "AI BI Dashboard Settings".

## Example Queries
Try the following queries on the sample dataset:
- *Show monthly revenue trend*
- *Top 5 products by revenue*
- *Sales by region*
- *Revenue by category*
- *Quarterly revenue comparison*


