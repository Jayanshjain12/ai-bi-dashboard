import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

def generate_chart(df: pd.DataFrame, query: str) -> go.Figure:
    """
    Automatically selects and generates a Plotly chart based on the query and dataframe structure.
    """
    query_lower = query.lower()
    
    if df.empty or len(df.columns) < 2:
        return None
        
    categorical_cols = df.select_dtypes(exclude=['number']).columns.tolist()
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    
    if not numeric_cols:
        return None
        
    y_col = numeric_cols[0]
    
    # Prioritize 'date' or time columns for x_col if available and it's a trend query
    date_cols = [c for c in categorical_cols if 'date' in c.lower() or 'time' in c.lower()]
    
    is_trend = any(w in query_lower for w in ['trend', 'month', 'year', 'date', 'day', 'time'])
    is_ranking = any(w in query_lower for w in ['top', 'best', 'ranking', 'highest'])
    is_dist = any(w in query_lower for w in ['share', 'distribution', 'percentage', 'breakdown', 'proportion'])
    
    if is_trend and date_cols:
        x_col = date_cols[0]
    else:
        x_col = categorical_cols[0] if categorical_cols else df.index
        
    try:    
        if is_trend:
            # Sort by date for proper trending
            df_sorted = df.sort_values(by=x_col)
            fig = px.line(df_sorted, x=x_col, y=y_col, title=f"Trend of {y_col}", markers=True)
        elif is_ranking:
            # Sort values
            df_sorted = df.sort_values(by=y_col, ascending=True).tail(15) # Limit to top N for better visualization
            fig = px.bar(df_sorted, x=y_col, y=x_col, orientation='h', title=f"Top {x_col} by {y_col}")
        elif is_dist:
            fig = px.pie(df, names=x_col, values=y_col, title=f"Distribution of {y_col} by {x_col}")
        else:
            fig = px.bar(df, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
            
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=40, r=40, t=60, b=40),
            hovermode="x unified",
            font=dict(color="#E6EDF3")
        )
        return fig
    except Exception as e:
        print(f"Error generating chart: {e}")
        return None
