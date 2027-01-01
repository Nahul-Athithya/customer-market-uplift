
# Customer Intelligence & Marketing Uplift

This project segments customers into five behavioral groups using K-Means clustering. The primary workflow is implemented in `notebooks/experiment.ipynb`.

## Project Workflow

1. Load and explore the customer dataset.
2. Perform data cleaning and preprocessing.
3. Exclude `conversion` from clustering features to prevent target leakage.
4. Apply K-Means clustering to identify five customer segments.
5. Evaluate clustering performance using:
   - Silhouette Score
   - Davies–Bouldin Index

The resulting segment labels are added to an in-memory copy of the dataset. The original CSV remains unchanged.

## Installation & Execution

1. Create and activate a Python virtual environment.
2. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Open `notebooks/experiment.ipynb`.
4. Execute the notebook cells sequentially.

## Technologies

- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Seaborn
- Jupyter Notebook
