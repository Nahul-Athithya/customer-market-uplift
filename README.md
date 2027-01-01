# Customer Intelligence & Marketing Uplift

This project segments customers and predicts conversion. Its lookup app uses Streamlit, FastAPI, MySQL, and the existing model registered by `notebooks/experiment.ipynb`.

## Install

```powershell
pip install -r requirements.txt
```

## Run the app

Make sure MySQL is running and the notebook-created `customer_segment.customer_db` table exists. The backend uses the notebook's MLflow tracking database at `notebooks/mlflow.db` and loads `models:/customer_conversion@challenger`.

Start FastAPI from the project root in one terminal:

```powershell
uvicorn backend.main:app --reload
```

Start Streamlit from the project root in another terminal:

```powershell
streamlit run frontend/app.py
```

Open [http://localhost:8501](http://localhost:8501) and search for a customer such as `CUST000001`. The backend recreates the notebook's `preprocessor_sup` using the same data split before calling the registered model. The API also provides `GET /health` and `GET /docs` at port 8000.

The page displays the aggregate `history` value because the current customer table has no transaction-by-transaction history or purchase timestamps.
