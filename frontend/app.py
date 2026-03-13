import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os
import sys

# Add parent dir to path to import visualization.chart_generator
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from visualization.chart_generator import generate_chart

st.set_page_config(page_title="AI BI Dashboard", layout="wide")

API_URL = "http://localhost:8000/api"

def main():
    st.sidebar.title("AI BI Dashboard")
    
    # API Key Input
    api_key = st.sidebar.text_input("OpenAI API Key", type="password")
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
        
    st.sidebar.markdown("---")
    
    # File Upload
    st.sidebar.subheader("Upload Dataset")
    uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])
    if uploaded_file is not None:
        if st.sidebar.button("Process Dataset"):
            with st.spinner("Uploading..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")}
                try:
                    res = requests.post(f"{API_URL}/upload", files=files)
                    if res.status_code == 200:
                        st.sidebar.success("Dataset uploaded and database updated!")
                    else:
                        st.sidebar.error(f"Error: {res.json().get('error', 'Unknown error')}")
                except Exception as e:
                    st.sidebar.error("Failed to connect to backend API. Is it running?")

    st.sidebar.markdown("---")
    st.sidebar.subheader("Example Queries")
    examples = [
        "Show monthly revenue trend",
        "Top 5 products by revenue",
        "Sales by region",
        "Revenue by category",
        "Quarterly revenue comparison"
    ]
    
    for ex in examples:
        if st.sidebar.button(ex):
            st.session_state.query = ex
            
    # Main Panel
    st.markdown("<h1 style='text-align: center; color: #00E5FF;'>✨ Conversational AI Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 1.1em;'>Ask questions about your data in natural language. The AI will generate SQL, execute it, and build charts instantly.</p>", unsafe_allow_html=True)
    
    st.divider()
    
    if "query" not in st.session_state:
        st.session_state.query = ""
        
    query_input = st.text_input("Enter your business question:", value=st.session_state.query)
    
    if not query_input and not st.session_state.query:
        # Show default dashboard
        st.markdown("### 📈 Overview Dashboard")
        try:
            res = requests.get(f"{API_URL}/default_dashboard")
            if res.status_code == 200:
                data = res.json()
                
                if "error" not in data:
                    col1, col2 = st.columns(2)
                    
                    # Revenue Trend
                    if "revenue_trend" in data and data["revenue_trend"]:
                        df_trend = pd.DataFrame(data["revenue_trend"])
                        fig1 = px.line(df_trend, x="date", y="revenue", title="Revenue Trend", markers=True)
                        fig1.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color="#E6EDF3"))
                        col1.plotly_chart(fig1, use_container_width=True)
                        
                    # Top Products
                    if "top_products" in data and data["top_products"]:
                        df_prod = pd.DataFrame(data["top_products"])
                        fig2 = px.bar(df_prod.sort_values("revenue", ascending=True), x="revenue", y="product", orientation='h', title="Top Products")
                        fig2.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color="#E6EDF3"))
                        col2.plotly_chart(fig2, use_container_width=True)
                    
                    # Category Distribution
                    if "sales_by_category" in data and data["sales_by_category"]:
                        df_cat = pd.DataFrame(data["sales_by_category"])
                        fig3 = px.pie(df_cat, names="category", values="revenue", title="Revenue by Category", hole=0.4)
                        fig3.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color="#E6EDF3"))
                        st.plotly_chart(fig3, use_container_width=True)
                else:
                    st.warning("Could not load default dashboard data.")
        except Exception as e:
            st.error("Backend server is not reachable.")
    
    if st.button("Generate Insights") or query_input:
        if not query_input:
            st.warning("Please enter a question.")
            return
            
        if not api_key:
            st.warning("Please enter your OpenAI API Key securely in the left sidebar.")
            return
            
        st.session_state.query = query_input
        
        with st.spinner("Analyzing data and generating insights..."):
            try:
                payload = {"query": query_input, "api_key": api_key if "api_key" in locals() else None}
                res = requests.post(f"{API_URL}/query", json=payload)
                res_data = res.json()
                
                if "error" in res_data:
                    st.error(res_data["error"])
                else:
                    sql = res_data["sql"]
                    data = res_data["data"]
                    insights = res_data["insights"]
                    
                    if not data:
                        st.info("Query returned no results.")
                        st.code(sql, language="sql")
                        return
                        
                    df = pd.DataFrame(data)
                    
                    # Display Insights
                    st.success("💡 **AI Insight**")
                    st.info(insights)
                    
                    # Generate Chart
                    fig = generate_chart(df, query_input)
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("Could not determine a suitable chart for this data. Displaying table only.")
                        
                    st.divider()
                    
                    # Display Data Table Section
                    st.markdown("### 📊 Data Table")
                    st.dataframe(df, use_container_width=True)
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    with st.expander("🛠️ View Generated SQL"):
                        st.code(sql, language="sql")
                        
                    st.markdown("<br>", unsafe_allow_html=True)
                    # Download CSV
                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="Download Full Data as CSV",
                        data=csv,
                        file_name='query_results.csv',
                        mime='text/csv',
                    )
            except requests.exceptions.ConnectionError:
                st.error("Could not connect to the backend server. Please make sure FastAPI is running (`uvicorn backend.api:app --reload` inside `ai-bi-dashboard`).")

if __name__ == "__main__":
    main()
