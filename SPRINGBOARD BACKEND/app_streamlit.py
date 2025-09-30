import streamlit as st
import pandas as pd
import joblib
import os
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier

# Paths
MODEL_FILE = "model/fraud_model.pkl"
SCALER_FILE = "model/scaler.pkl"
FEATURES_FILE = "model/features.pkl"
PROCESSED_FILE = "processed/predicted_output.csv"

os.makedirs("model", exist_ok=True)
os.makedirs("processed", exist_ok=True)

# Encode categorical columns
def preprocess_features(df):
    df = df.copy()
    for col in df.columns:
        if df[col].dtype == "object":
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
    return df

# Load model, scaler & feature order if available
model = joblib.load(MODEL_FILE) if os.path.exists(MODEL_FILE) else None
scaler = joblib.load(SCALER_FILE) if os.path.exists(SCALER_FILE) else None
feature_order = joblib.load(FEATURES_FILE) if os.path.exists(FEATURES_FILE) else None

# Streamlit UI
st.title("🔎 Fraud Transaction Detection Dashboard")

uploaded_file = st.file_uploader("📂 Upload Transactions CSV", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    # Drop ID-like columns
    id_cols = [col for col in df.columns if "id" in col.lower() or "txn" in col.lower()]
    df = df.drop(columns=id_cols, errors="ignore")

    # ---- TRAINING ----
    if "is_fraud" in df.columns:
        X = df.drop(columns=["is_fraud"])
        y = df["is_fraud"]

        # Encode
        X_encoded = preprocess_features(X)

        # Save feature order
        feature_order = list(X_encoded.columns)

        # Scale
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X_encoded)

        # Train model
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X_scaled, y)

        # Save objects
        joblib.dump(model, MODEL_FILE)
        joblib.dump(scaler, SCALER_FILE)
        joblib.dump(feature_order, FEATURES_FILE)

        st.success("✅ Model trained successfully!")

    # ---- PREDICTION ----
    if model and scaler and feature_order:
        X_pred = df.drop(columns=["is_fraud"], errors="ignore")
        X_pred_encoded = preprocess_features(X_pred)

        # Align to training feature order
        X_pred_encoded = X_pred_encoded.reindex(columns=feature_order, fill_value=0)

        X_pred_scaled = scaler.transform(X_pred_encoded)
        df["prediction"] = model.predict(X_pred_scaled)

        df.to_csv(PROCESSED_FILE, index=False)

        st.subheader("📊 Predicted Transactions")
        st.dataframe(df.head(20))

        frauds = df[df["prediction"] == 1]

        st.subheader("⚠️ Fraud Transactions")
        if not frauds.empty:
            st.dataframe(frauds)
        else:
            st.info("✅ No fraud transactions detected.")

        # Metrics
        st.metric("Total Transactions", len(df))
        st.metric("Fraud Transactions", len(frauds))

        if "amount" in frauds.columns and not frauds.empty:
            st.subheader("Fraud Distribution by Amount")
            st.bar_chart(frauds["amount"])
    else:
        st.error("⚠️ Model not trained yet. Please upload data with `is_fraud` column.")
