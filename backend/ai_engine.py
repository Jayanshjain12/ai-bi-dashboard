import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# We will instantiate the client inside the functions
# so that it doesn't crash on server startup if the key is missing.


SCHEMA_CONTEXT = """
Table: sales
Columns:
- date (TEXT): format YYYY-MM-DD
- product (TEXT)
- category (TEXT)
- region (TEXT)
- revenue (REAL)
- quantity (INTEGER)
- customer_segment (TEXT)

This dataset contains sales records.
"""

def generate_sql(user_query: str, api_key: str = None) -> str:
    """Uses LLM to convert a natural language query into a SQL query."""
    prompt = f"""You are an expert SQL assistant. Convert the user's natural language question into a SQLite query based on the following schema:
{SCHEMA_CONTEXT}

Rules:
1. Return ONLY the raw SQL query, with no markdown formatting, no explanation, no backticks.
2. Ensure it handles SQLite specifics.
3. If asked about "last month", "this year", use SQLite date functions assuming current date context or just order by date descending and limit. 

User Question: {user_query}
"""
    api_key = api_key or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return "SELECT 'Missing OPENAI_API_KEY' as Error"
        
    client = OpenAI(api_key=api_key)
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that translates English to SQL."},
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )
        
        sql = response.choices[0].message.content.strip()
        # Clean up any potential markdown if the model still outputs it
        if sql.startswith("```sql"):
            sql = sql[6:]
        if sql.startswith("```"):
            sql = sql[3:]
        if sql.endswith("```"):
            sql = sql[:-3]
            
        return sql.strip()
    except Exception as e:
        print(f"Error generating SQL: {str(e)}")
        return f"ERROR_SQL: {str(e)}"

def generate_insights(df_json: str, user_query: str, api_key: str = None) -> str:
    """Generate business insights from the query result."""
    api_key = api_key or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return "Please provide an OpenAI API key to generate insights."
        
    client = OpenAI(api_key=api_key)
    
    prompt = f"""You are a business intelligence analyst. Based on the user's question and the resulting data (in JSON format), provide a concise, insightful business summary (1-2 sentences). Do not just repeat the data, but highlight the key takeaway.

User Question: {user_query}
Data:
{df_json}
"""
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an expert data analyst."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error generating insights: {str(e)}")
        return f"ERROR_INSIGHT: {str(e)}"
