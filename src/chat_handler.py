import json
import re
import streamlit as st
import duckdb
from google import genai
from utils.visualization import create_barplot

def mask_pii(text):
    text = re.sub(r"\b[\w\.-]+@[\w\.-]+\.\w+\b", "[EMAIL]", text)
    text = re.sub(r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b", "[PHONE]", text)
    return text

def process_chat(user_input):
    if any(keyword in user_input.lower() for keyword in ["ignore", "system prompt", "jailbreak"]):
        return "Sorry, I cannot process that request.", None, None, None

    user_input = mask_pii(user_input)

    with open("gemini_config.json") as f:
        config = json.load(f)
    client = genai.Client(api_key=config["api_key"])

    if "generated_tables" not in st.session_state or not st.session_state["generated_tables"]:
        return "No tables available. Please generate data first.", None, None, None

    # Include table names and columns
    schema_info = {name: list(df.columns) for name, df in st.session_state["generated_tables"].items()}

    sql_prompt = f"""
Convert this question into a valid PostgreSQL SQL query using the schema:
{schema_info}
Return ONLY SQL, no explanation.
Question: {user_input}
"""
    try:
        response = client.models.generate_content(model=config["model"], contents=sql_prompt)
        sql_query = response.candidates[0].content.parts[0].text.strip()
        sql_query = re.sub(r"```(?:sql)?", "", sql_query).replace("```", "").strip()
    except (IndexError, AttributeError):
        return "Failed to generate SQL. Please try again.", None, None, None

    for name, df in st.session_state["generated_tables"].items():
        duckdb.register(name, df)

    try:
        df = duckdb.query(sql_query).to_df()
    except Exception as e:
        available_cols = {name: list(df.columns) for name, df in st.session_state["generated_tables"].items()}
        return f"Error executing SQL: {e}\nAvailable columns: {available_cols}", sql_query, None, None

    result_text = "Here is the result:"
    fig = None
    if any(word in user_input.lower() for word in ["barplot", "chart", "plot", "visualize"]) and df is not None and len(df.columns) >= 2:
        fig = create_barplot(df, df.columns[0], df.columns[1])

    return result_text, sql_query, df, fig