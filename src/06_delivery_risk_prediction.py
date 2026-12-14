
# ============================================================
# AI SUPPLY CHAIN CONTROL TOWER
# DELIVERY RISK PREDICTION USING RANDOM FOREST
# ============================================================

# 1. Import libraries

import os
import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    roc_auc_score
)

# 2. Load cleaned dataset

df = pd.read_csv("data/processed/cleaned_supply_chain.csv")

print("=" * 60)
print("AI SUPPLY CHAIN DELIVERY RISK PREDICTION")
print("=" * 60)

print("\nDataset loaded successfully!")
print("Dataset shape:", df.shape)

# 3. Check target variable

target = "Late_delivery_risk"

print("\nDelivery Risk Distribution:")
print(df[target].value_counts())

print("\nDelivery Risk Percentage:")
print(
    df[target]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

# 4. Select prediction features

# Use information available at order planning time.
# Exclude actual delivery outcomes and post-shipment information.

features = [
    "Customer Segment",
    "Market",
    "Order Region",
    "Shipping Mode",
    "Order Item Quantity",
    "Order Item Product Price",
    "Days for shipment (scheduled)"
]

X = df[features].copy()
y = df[target].copy()

print("\nSelected Features:")
print(features)

print("\nFeature dataset shape:", X.shape)
print("Target dataset shape:", y.shape)

# 5. Identify categorical and numerical features

categorical_features = [
    "Customer Segment",
    "Market",
    "Order Region",
    "Shipping Mode"
]

numerical_features = [
    "Order Item Quantity",
    "Order Item Product Price",
    "Days for shipment (scheduled)"
]

# 6. Prepare preprocessing pipelines

categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ]
)

numerical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median"))
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("categorical", categorical_transformer, categorical_features),
        ("numerical", numerical_transformer, numerical_features)
    ]
)

# 7. Split dataset into training and testing data

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining records:", X_train.shape[0])
print("Testing records:", X_test.shape[0])

# 8. Create Random Forest model

random_forest = RandomForestClassifier(
    n_estimators=150,
    max_depth=15,
    min_samples_split=5,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)

# 9. Create complete machine-learning pipeline

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("classifier", random_forest)
    ]
)

# 10. Train the model

print("\nTraining Random Forest model...")
model.fit(X_train, y_train)

print("Model training completed!")


# Feature Importance Analysis
print("\nTOP 10 IMPORTANT FEATURES:")

# Get feature names after preprocessing and encoding
feature_names = model.named_steps["preprocessor"].get_feature_names_out()

# Get importance scores from the trained Random Forest
importance_scores = model.named_steps["classifier"].feature_importances_

# Create the feature importance DataFrame
feature_importance = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance_scores
})

# Sort from highest to lowest importance
feature_importance = feature_importance.sort_values(
    by="Importance",
    ascending=False
)

# Display top 10 features
print(feature_importance.head(10))

# Save results
feature_importance.to_csv(
    "reports/feature_importance.csv",
    index=False
)

print("\nFeature importance saved successfully!")


# 11. Make predictions

y_pred = model.predict(X_test)
y_probability = model.predict_proba(X_test)[:, 1]

# 12. Evaluate model performance

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, zero_division=0)
recall = recall_score(y_test, y_pred, zero_division=0)
f1 = f1_score(y_test, y_pred, zero_division=0)
roc_auc = roc_auc_score(y_test, y_probability)

print("\n" + "=" * 60)
print("MODEL PERFORMANCE")
print("=" * 60)

print(f"Accuracy:  {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1 Score:  {f1:.4f}")
print(f"ROC AUC:   {roc_auc:.4f}")

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# 13. Feature importance

encoded_features = (
    model.named_steps["preprocessor"].get_feature_names_out()
)

importance_values = (
    model.named_steps["classifier"].feature_importances_
)

feature_importance = pd.DataFrame({
    "Feature": encoded_features,
    "Importance": importance_values
})

feature_importance = feature_importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nTop 15 Important Features:")
print(feature_importance.head(15).to_string(index=False))

# 14. Save trained model

os.makedirs("models", exist_ok=True)

joblib.dump(
    model,
    "models/delivery_risk_model.pkl"
)

print("\nTrained model saved successfully!")
print("Location: models/delivery_risk_model.pkl")

# 15. Save sample predictions

os.makedirs("reports", exist_ok=True)

prediction_results = X_test.head(20).copy()

prediction_results["Actual_Risk"] = y_test.loc[
    prediction_results.index
].values

prediction_results["Predicted_Risk"] = model.predict(
    prediction_results[features]
)

prediction_results["Risk_Probability"] = model.predict_proba(
    prediction_results[features]
)[:, 1]

prediction_results.to_csv(
    "reports/delivery_risk_predictions.csv",
    index=False
)

print("\nSample predictions saved!")
print("Location: reports/delivery_risk_predictions.csv")

print("\nSample Prediction Results:")
print(prediction_results.head(10).to_string(index=False))

print("\n" + "=" * 60)
print("DELIVERY RISK PREDICTION PROJECT COMPLETED")
print("=" * 60)
