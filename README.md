# Customer Intelligence & Marketing Uplift

This starter project segments customers into five behavioral groups with K-Means. The main workflow is `notebooks/experiment.ipynb`, written in the step-by-step style of the provided fraud prediction notebook.

## Run

1. Create and activate a Python virtual environment.
2. Install dependencies: `pip install -r requirements.txt`.
3. Open `notebooks/experiment.ipynb` and run the cells from top to bottom.

The notebook reads `data/raw/data.csv` and handles missing values in memory. It does not modify the CSV. It excludes `conversion` from clustering inputs, adds the resulting segment labels only to an in-memory copy, then reports the Silhouette Score and Davies–Bouldin Index.
