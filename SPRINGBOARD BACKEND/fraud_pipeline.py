# fraud_pipeline.py

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
import joblib

def preprocess_and_train(input_csv, output_csv="predicted_output.csv"):
    # Step 1: Load dataset
    df = pd.read_csv(input_csv)

    # ------------------- Preprocessing -------------------
    # Handle missing values
    df.fillna(0, inplace=True)

    # Encode categorical features (if any)
    label_encoders = {}
    for col in df.select_dtypes(include=["object"]).columns:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col])
        label_encoders[col] = le

    # Features & Target
    if "is_fraud" not in df.columns:
        raise ValueError("Dataset must contain 'is_fraud' column for training")

    X = df.drop("is_fraud", axis=1)
    y = df["is_fraud"]

    # Train-Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Scale numeric features
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    # ------------------- Model Training -------------------
    model = RandomForestClassifier(
        n_estimators=200, max_depth=10, random_state=42, class_weight="balanced"
    )
    model.fit(X_train, y_train)

    # Evaluation
    y_pred = model.predict(X_test)
    print("📊 Model Evaluation:")
    print(classification_report(y_test, y_pred))

    # ------------------- Predictions -------------------
    df["fraud_prediction"] = model.predict(scaler.transform(X))

    # Save results to CSV
    df.to_csv(output_csv, index=False)
    print(f"✅ Predictions saved to {output_csv}")

    # Save model & scaler
    joblib.dump(model, "fraud_model.pkl")
    joblib.dump(scaler, "scaler.pkl")

    return df

if __name__ == "__main__":
    # Example usage
    input_file = "fraud_detection.csv"  # replace with uploaded file path
    preprocess_and_train(input_file)
