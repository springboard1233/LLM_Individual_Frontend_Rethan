# api_unsupervised.py

from fastapi import FastAPI, UploadFile, File
import pandas as pd
import shutil
from fraud_unsupervised import detect_fraud

app = FastAPI()

@app.post("/upload-dataset/")
async def upload_dataset(file: UploadFile = File(...)):
    # Save uploaded file locally
    file_location = f"uploaded_{file.filename}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Run fraud detection
    output_csv = "fraud_predictions.csv"
    result_df = detect_fraud(file_location, output_csv=output_csv)

    # Return summary instead of full CSV
    fraud_count = int(result_df["fraud_prediction"].sum())
    normal_count = len(result_df) - fraud_count

    return {
        "status": "✅ Success",
        "total_transactions": len(result_df),
        "fraudulent_transactions": fraud_count,
        "normal_transactions": normal_count,
        "output_file": output_csv
    }
