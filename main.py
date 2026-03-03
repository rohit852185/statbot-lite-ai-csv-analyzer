from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import pandas as pd
import matplotlib.pyplot as plt
import os

app = FastAPI()

df = None  # Global dataframe


@app.post("/upload/")
async def upload_csv(file: UploadFile = File(...)):
    global df
    df = pd.read_csv(file.file)
    return {
        "message": "CSV uploaded successfully",
        "columns": list(df.columns),
        "numeric_columns": list(df.select_dtypes(include="number").columns)
    }


@app.post("/ask/")
async def ask_question(question: str = Form(...)):
    global df

    if df is None:
        return JSONResponse(content={"error": "Upload CSV first"}, status_code=400)

    question = question.lower()
    numeric_cols = df.select_dtypes(include="number").columns

    try:
        # TOTAL
        if "total" in question:
            for col in numeric_cols:
                if col.lower() in question:
                    result = df[col].sum()
                    return {"answer": f"Total {col} = {result}"}

        # AVERAGE
        if "average" in question or "mean" in question:
            for col in numeric_cols:
                if col.lower() in question:
                    result = df[col].mean()
                    return {"answer": f"Average {col} = {result}"}

        # TOP 5
        if "top" in question:
            for col in numeric_cols:
                if col.lower() in question:
                    result = df.sort_values(by=col, ascending=False).head(5)
                    return {"answer": result.to_dict()}

        # PLOT
        if "plot" in question or "trend" in question:
            for col in numeric_cols:
                if col.lower() in question:
                    plt.figure()
                    df[col].plot()
                    plt.title(f"{col} Trend")
                    plt.savefig("plot.png")
                    return {"message": "Graph generated", "plot": "plot.png"}

        return {"answer": "Sorry, I couldn't understand the question."}

    except Exception as e:
        return {"error": str(e)}