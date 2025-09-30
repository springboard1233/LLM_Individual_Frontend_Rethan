# fraud_unsupervised.py

import pandas as pd
from sklearn.ensemble import IsolationForest

def detect_fraud(input_csv, output_csv="fraud_predictions.csv"):
    """
    Detect fraud transactions WITHOUT using 'is_fraud' column.
    Uses Isolation Forest anomaly detection.
    """

    # Load dataset
    df = pd.read_csv(input_csv)

    # Drop label column if exists
    if "is_fraud" in df.columns:
        df = df.drop("is_fraud", axis=1)

    # Convert categorical columns → one-hot encoding
    df_encoded = pd.get_dummies(df, drop_first=True)

    # Train Isolation Forest
    iso_forest = IsolationForest(
        n_estimators=200, contamination=0.02, random_state=42
    )
    df_encoded["anomaly_score"] = iso_forest.fit_predict(df_encoded)

    # Map predictions: -1 = anomaly (fraud), 1 = normal
    df["fraud_prediction"] = df_encoded["anomaly_score"].apply(
        lambda x: 1 if x == -1 else 0
    )

    # Save predictions
    df.to_csv(output_csv, index=False)

    print(f"✅ Fraud detection complete! Results saved to {output_csv}")
    print(df["fraud_prediction"].value_counts())

    return df

if __name__ == "__main__":
    # Example usage
    input_file = "bank_transactions_data_2.csv"  # replace with uploaded file path
    detect_fraud(input_file)
