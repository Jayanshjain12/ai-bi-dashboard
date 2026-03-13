from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil

from backend.ai_engine import generate_sql, generate_insights
from backend.query_executor import execute_sql
from backend.database import init_db

app = FastAPI(title="AI BI Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    api_key: str = None

@app.post("/api/query")
async def process_query(req: QueryRequest):
    try:
        # Ensure the database is initialized before processing queries
        try:
            init_db()
        except FileNotFoundError as e:
            # CSV dataset is missing – instruct client to upload or generate data
            return {
                "error": (
                    "Dataset not found. Please upload a CSV file from the sidebar "
                    "or run the sample data generator (`python generate_data.py`)."
                )
            }

        # 1. Generate SQL from natural language
        sql = generate_sql(req.query, req.api_key)
        
        if "Missing OPENAI_API_KEY" in sql:
            return {"error": "OpenAI API Key is missing. Please set it in the backend environment."}
        if sql.startswith("ERROR_SQL:"):
            return {"error": f"OpenAI Error: {sql[10:].strip()}"}
            
        # 2. Execute SQL
        df = execute_sql(sql)
        
        # 3. Generate Insights
        # Convert df to JSON string (limit rows to 10 to save token context size)
        df_context = df.head(10).to_json(orient='records')
        insights = generate_insights(df_context, req.query, req.api_key)
        
        if insights.startswith("ERROR_INSIGHT:"):
            insights = f"Insight generation failed: {insights[14:].strip()}"
        
        return {
            "sql": sql,
            "data": df.to_dict(orient='records'),
            "insights": insights
        }
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/default_dashboard")
async def get_default_dashboard():
    try:
        # Predefined queries for the default dashboard
        queries = {
            "revenue_trend": "SELECT date, SUM(revenue) as revenue FROM sales GROUP BY date ORDER BY date",
            "top_products": "SELECT product, SUM(revenue) as revenue FROM sales GROUP BY product ORDER BY revenue DESC LIMIT 5",
            "sales_by_category": "SELECT category, SUM(revenue) as revenue FROM sales GROUP BY category"
        }
        
        results = {}
        for key, sql in queries.items():
            try:
                df = execute_sql(sql)
                results[key] = df.to_dict(orient='records')
            except Exception as e:
                results[key] = []
                print(f"Failed to execute default query {key}: {e}")
                
        return results
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/upload")
async def upload_dataset(file: UploadFile = File(...)):
    try:
        os.makedirs("dataset", exist_ok=True)
        file_path = f"dataset/{file.filename}"
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Re-initialize database with new string file
        init_db(csv_path=file_path)
        
        return {"message": "Dataset uploaded and database updated successfully."}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
