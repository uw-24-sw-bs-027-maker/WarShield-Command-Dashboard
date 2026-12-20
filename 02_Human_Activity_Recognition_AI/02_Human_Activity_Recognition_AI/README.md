# Human Activity Recognition AI
Train a Random Forest classifier on a labelled Kaggle/UCI sensor dataset.

## Features
- Upload CSV and select target label and numeric sensor columns
- Preview uploaded dataset
- Train/test split with stratification
- Random Forest training and saved model (`activity_model.pkl`)
- Accuracy, classification report and confusion matrix
- Manual sensor-row prediction with class confidence
- SQLite experiment and prediction history dashboard

## Dataset format
Rows are samples; numeric columns are sensor features; one column contains activity labels (e.g. WALKING, SITTING). Use a labelled HAR feature CSV from Kaggle/UCI.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```
Upload your CSV in the sidebar. Model metrics are computed from your dataset; no accuracy is pre-filled or guaranteed.
