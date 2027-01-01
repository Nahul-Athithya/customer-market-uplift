import mlflow
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI, HTTPException
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sqlalchemy import create_engine, text


DATABASE_URL = "mysql+pymysql://root:nahuladhi@localhost:3306/customer_segment"
MLFLOW_TRACKING_URI = "sqlite:///notebooks/mlflow.db"
MLFLOW_MODEL_URI = "models:/customer_conversion@challenger"

app = FastAPI(title="Customer Intelligence API")
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
model = None

MODEL_COLUMNS = [
    "recency",
    "history",
    "used_discount",
    "used_bogo",
    "zip_code",
    "is_referral",
    "channel",
    "offer",
    "customer_segment_name",
]
preprocessor = None


def build_notebook_preprocessor():
    """Recreate the preprocessing fitted in experiment.ipynb."""
    customer_table = pd.read_sql(
        text(
            "SELECT customerid, recency, history, used_discount, used_bogo, zip_code, "
            "is_referral, channel, offer, customer_segment FROM customer_db"
        ),
        engine,
    )
    customer_ids = pd.read_csv("Data/Raw/customer_id_name_64000.csv", usecols=["customerid"])
    labels = pd.read_csv("Data/Raw/data.csv", usecols=["conversion"])
    training = customer_ids.join(labels).merge(
        customer_table, on="customerid", how="inner", sort=False
    )
    training = training.rename(columns={"customer_segment": "customer_segment_name"})
    X = training[MODEL_COLUMNS]
    y = training["conversion"]
    X_train, _X_test, _y_train, _y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    numeric_columns = ["recency", "history", "used_discount", "used_bogo", "is_referral"]
    categorical_columns = ["zip_code", "channel", "offer", "customer_segment_name"]
    preprocessor = ColumnTransformer(
        [
            (
                "numeric",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                numeric_columns,
            ),
            (
                "categorical",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("onehot", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical_columns,
            ),
        ]
    )
    preprocessor.fit(X_train)
    return preprocessor


@app.on_event("startup")
def load_model() -> None:
    global model, preprocessor
    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    try:
        model = mlflow.sklearn.load_model(MLFLOW_MODEL_URI)
        preprocessor = build_notebook_preprocessor()
    except Exception as exc:
        # Keep the API available so configuration issues return a readable error.
        app.state.model_load_error = str(exc)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "model_loaded": model is not None,
        "preprocessor_loaded": preprocessor is not None,
    }


@app.get("/customers/{customer_id}")
def get_customer(customer_id: str) -> dict:
    query = text(
        "SELECT customerid, name, history, channel, offer, customer_segment, "
        "recency, used_discount, used_bogo, zip_code, is_referral "
        "FROM customer_db WHERE customerid = :customer_id LIMIT 1"
    )
    with engine.connect() as connection:
        row = connection.execute(query, {"customer_id": customer_id}).mappings().first()

    if row is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    if model is None or preprocessor is None:
        detail = getattr(app.state, "model_load_error", "Model is not available.")
        raise HTTPException(status_code=503, detail=f"MLflow model is unavailable: {detail}")

    customer = dict(row)
    model_input = pd.DataFrame(
        [{**customer, "customer_segment_name": customer["customer_segment"]}],
        columns=MODEL_COLUMNS,
    )
    try:
        transformed_input = preprocessor.transform(model_input)
        probabilities = model.predict_proba(transformed_input)
        probability = float(probabilities[0][1])
    except Exception as exc:
        message = str(exc)
        raise HTTPException(
            status_code=500,
            detail=f"Model prediction failed. {message}",
        ) from exc

    return {
        "customer_id": customer["customerid"],
        "name": customer["name"],
        "purchase_history": customer["history"],
        "last_purchase_channel": customer["channel"],
        "previously_used_offer": customer["offer"],
        "customer_segment": customer["customer_segment"],
        "conversion_probability": probability,
        "history_note": "Purchase history is an aggregate value; transaction details are not available.",
        "channel_note": "Channel is the channel recorded in the customer table; no purchase timestamp is available.",
    }
