# 📊 AI-Powered EDA Platform

An intelligent web application that automates Exploratory Data Analysis. By combining a React frontend with a Flask backend, this tool allows users to upload raw CSV datasets, automatically cleans the data, and uses Google's Gemini AI to determine and generate the most insightful statistical visualizations.

## 🚀 Features

* **Automated Data Sanitization:** A custom Pandas cleaning engine automatically handles missing values (using median/mode imputation) and drops duplicate records on upload.
* **AI-Driven Orchestration:** Integrates the **Gemini 2.5 Flash API** to analyze the dataset's extracted schema and recommend the 3 most valuable statistical plots based on the data types.
* **Dynamic Visualizations:** Renders interactive Scatter, Histogram, and Box plots on the fly using **Plotly**.
* **Persistent Storage:** Logs all metadata, cleaning reports, and generated JSON graph structures to a **MongoDB** cluster.

## 🛠️ Tech Stack

* **Frontend:** React.js (Vite)
* **Backend:** Python, Flask, Flask-CORS
* **Data Processing:** Pandas
* **AI Integration:** Google GenAI SDK (Gemini 2.5 Flash)
* **Visualizations:** Plotly
* **Database:** MongoDB

## 🧠 How the Architecture Works

1. **Ingestion:** The user uploads a `.csv` file via the React interface.
2. **Processing:** The Flask backend routes the file to the Pandas engine for deduplication and imputation. 
3. **Prompt Engineering:** The system extracts the data schema (columns and types) and feeds it to Gemini, prompting it to act as a Data Scientist and select the best features to compare.
4. **Graph Generation:** The backend dynamically maps the AI's JSON response to Plotly functions.
5. **Delivery:** The final payload (interactive graphs, cleaning report, metadata) is saved to MongoDB and served back to the client UI.

## 💻 Local Setup

### Prerequisites
* Node.js
* Python 3.x
* MongoDB Cluster URI
* Google Gemini API Key

### Installation

1. **Clone the repository**
   ```bash
   git clone [https://github.com/yourusername/eda-ai-project.git](https://github.com/yourusername/eda-ai-project.git)
