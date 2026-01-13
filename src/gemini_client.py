import json
import pandas as pd
from google import genai

def generate_data(prompt, ddl_path, temperature, max_tokens):
    # Load config
    with open("gemini_config.json") as f:
        config = json.load(f)

    # Initialize Gemini client
    client = genai.Client(api_key=config["api_key"])

    # Read DDL schema
    with open(ddl_path) as ddl_file:
        ddl_schema = ddl_file.read()

    # Request Gemini with strict JSON instructions
    response = client.models.generate_content(
        model=config["model"],
        contents=f"""
Generate synthetic data for this schema:
{ddl_schema}

Instructions: {prompt}

Return ONLY valid JSON in this format:
{{
  "table_name": [
    {{"column1": "value", "column2": "value"}},
    ...
  ]
}}
Do not include any text outside JSON.
"""
    )

    # Extract text
    if response.candidates and response.candidates[0].content.parts:
        generated_text = response.candidates[0].content.parts[0].text.strip()
    else:
        raise ValueError("No text returned from Gemini")

    # Remove Markdown fences if present
    if generated_text.startswith("```"):
        generated_text = generated_text.split("```")[1].strip()
        # If language hint like 'json' exists, remove it
        if generated_text.startswith("json"):
            generated_text = generated_text[len("json"):].strip()

    # Validate JSON
    try:
        tables_json = json.loads(generated_text)
    except json.JSONDecodeError:
        raise ValueError(f"Gemini did not return valid JSON. Response was:\n{generated_text}")

    # Convert to DataFrames
    tables = {name: pd.DataFrame(data) for name, data in tables_json.items()}
    return tables