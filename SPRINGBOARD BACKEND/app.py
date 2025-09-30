from flask import Flask, request, jsonify
import pandas as pd
import joblib
import os
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
PROCESSED_FOLDER = "processed"
MODEL_FILE = "model/fraud_model.pkl"
SCALER_FILE = "model/scaler.pkl"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)
os.makedirs("model", exist_ok=True)

# Load model & scaler if available
model = joblib.load(MODEL_FILE) if os.path.exists(MODEL_FILE) else None
scaler = joblib.load(SCALER_FILE) if os.path.exists(SCALER_FILE) else None


@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Fraud Detection API is running!"})


# 🔹 Upload dataset & train model
@app.route("/upload", methods=["POST"])
def upload_file():
    global model, scaler

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    # Load dataset
    df = pd.read_csv(filepath)

    # Assume fraud label exists (only for training phase)
    if "is_fraud" in df.columns:
        X = df.drop(columns=["is_fraud"])
        y = df["is_fraud"]

        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_scaled, y)

        joblib.dump(model, MODEL_FILE)
        joblib.dump(scaler, SCALER_FILE)

    # Predictions (even without is_fraud)
    if model and scaler:
        X_pred = df.drop(columns=["is_fraud"], errors="ignore")
        X_pred_scaled = scaler.transform(X_pred)
        df["prediction"] = model.predict(X_pred)

        output_path = os.path.join(PROCESSED_FOLDER, "predicted_output.csv")
        df.to_csv(output_path, index=False)

        return jsonify({
            "message": "File processed successfully",
            "saved_to": output_path
        })

    return jsonify({"error": "Model not trained yet"}), 500


# 🔹 Get only fraud transactions
@app.route("/frauds", methods=["GET"])
def get_frauds():
    output_path = os.path.join(PROCESSED_FOLDER, "predicted_output.csv")

    if not os.path.exists(output_path):
        return jsonify({"error": "No predictions found. Upload dataset first."}), 404

    df = pd.read_csv(output_path)
    frauds = df[df["prediction"] == 1]   # Filter frauds

    return frauds.to_json(orient="records")


if __name__ == "__main__":
    app.run(debug=True)
