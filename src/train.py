from pathlib import Path
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from .config import MODEL_PATH, SENSOR_COLUMNS
from .data import create_training_data
from .features import BOUNDS

def train_and_save():
    frame = create_training_data()
    X, y = frame[SENSOR_COLUMNS], frame["failure_within_24h"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", RandomForestClassifier(
            n_estimators=250, max_depth=12, min_samples_leaf=3,
            class_weight="balanced_subsample", random_state=42, n_jobs=-1
        ))
    ])
    model.fit(X_train, y_train)
    probabilities = model.predict_proba(X_test)[:, 1]
    print("Validation report (synthetic demonstration data):")
    print(classification_report(y_test, (probabilities >= 0.5).astype(int), zero_division=0))
    print(f"ROC-AUC: {roc_auc_score(y_test, probabilities):.3f}")
    path = Path(MODEL_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "features": SENSOR_COLUMNS, "bounds": BOUNDS}, path)
    print(f"Saved model to {path}")
    return model

if __name__ == "__main__":
    train_and_save()
