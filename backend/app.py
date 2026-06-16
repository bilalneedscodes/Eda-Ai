from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from pymongo import MongoClient
from google import genai
from google.genai import types
import plotly.express as px
import plotly.io as pio
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

client = MongoClient(os.getenv("MONGO_URI"))
db = client['eda_ai_project']
analyses_collection = db['analyses']

# --- AI SETUP (Modern 2026 SDK) ---
# This initializes the client using the GEMINI_API_KEY from your .env file
ai_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# --- DATA CLEANING ENGINE ---
def auto_clean_data(raw_df):
    """Automatically cleans the dataset and logs the changes."""
    cleaning_report = []
    
    # 1. Drop duplicate rows (and use .copy() to prevent Pandas warnings)
    initial_shape = raw_df.shape[0]
    df = raw_df.drop_duplicates().copy()
    if initial_shape != df.shape[0]:
        cleaning_report.append(f"Dropped {initial_shape - df.shape[0]} duplicate rows.")

    # 2. Handle Missing Values
    for col in df.columns:
        missing_count = df[col].isnull().sum()
        if missing_count > 0:
            if pd.api.types.is_numeric_dtype(df[col]):
                median_val = df[col].median()
                df[col] = df[col].fillna(median_val)
                cleaning_report.append(f"Filled {missing_count} missing values in '{col}' with median ({median_val}).")
            else:
                mode_val = df[col].mode()[0]
                df[col] = df[col].fillna(mode_val)
                cleaning_report.append(f"Filled {missing_count} missing values in '{col}' with mode ('{mode_val}').")

    if not cleaning_report:
        cleaning_report.append("Dataset was already clean. No missing values or duplicates found.")

    return df, cleaning_report

# --- MAIN API ROUTE ---
@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    
    try:
        # Read and Clean Data
        raw_df = pd.read_csv(file)
        clean_df, cleaning_report = auto_clean_data(raw_df)
        
        # Extract metadata for the AI
        metadata = {col: str(dtype) for col, dtype in clean_df.dtypes.items()}
    except Exception as e:
        return jsonify({"error": f"Error processing file: {str(e)}"}), 400

    # Prompt the AI Orchestrator
    prompt = f"""
    You are an expert Data Scientist. I have a dataset with these columns and data types: {metadata}.
    Choose the 3 most insightful EDA graphs to generate. 
    You must only choose from these plot types: "scatter", "histogram", or "box".
    
    Return a JSON array of objects. Format:
    [
      {{"plot_type": "histogram", "x": "column_name", "explanation": "Why this is useful..."}},
      {{"plot_type": "scatter", "x": "col1", "y": "col2", "explanation": "..."}}
    ]
    """
    
    # Call the new API
    try:
        response = ai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            )
        )
        ai_plan = json.loads(response.text)
    except Exception as e:
        print(f"AI Generation Error: {e}")
        return jsonify({"error": "Failed to communicate with AI API. Check your API Key."}), 500

    # Execute AI Plan (Generate Graphs from Cleaned Data)
    graphs = []
    for chart in ai_plan:
        fig = None
        plot_type = chart.get("plot_type")
        x_col = chart.get("x")
        y_col = chart.get("y")
        
        try:
            if plot_type == "scatter" and x_col in clean_df.columns and y_col in clean_df.columns:
                fig = px.scatter(clean_df, x=x_col, y=y_col, title=f"Scatter: {x_col} vs {y_col}")
            elif plot_type == "histogram" and x_col in clean_df.columns:
                fig = px.histogram(clean_df, x=x_col, title=f"Distribution of {x_col}")
            elif plot_type == "box" and x_col in clean_df.columns and y_col in clean_df.columns:
                fig = px.box(clean_df, x=x_col, y=y_col, title=f"Boxplot: {x_col} by {y_col}")
            
            if fig:
                graphs.append({
                    "explanation": chart.get("explanation"),
                    "plotly_data": json.loads(pio.to_json(fig)) 
                })
        except Exception as e:
            print(f"Skipping graph due to error: {e}")

    # Package the Response
    report_data = {
        "filename": file.filename,
        "metadata": metadata,
        "cleaning_summary": cleaning_report,
        "graphs": graphs
    }
    
    # Try to save to MongoDB
    try:
        analyses_collection.insert_one(report_data)
    except Exception as e:
        print(f"MongoDB Error: {e}")
        # Even if MongoDB fails, we continue so the user still sees their graphs!

    # ALWAYS check and convert the MongoDB ID to a string so Flask doesn't crash
    if '_id' in report_data:
        report_data['_id'] = str(report_data['_id']) 
        
    return jsonify(report_data), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)