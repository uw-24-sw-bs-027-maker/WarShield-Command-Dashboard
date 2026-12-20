# Crop Pest & Disease Detection AI
EfficientNetB0 image classification workflow for a labelled crop-leaf image dataset.

## Features
- Train script for folder-per-class Kaggle image datasets
- EfficientNetB0 transfer learning
- Streamlit GUI for leaf image upload
- Load trained `.keras` model and ordered class labels
- Predicted class and confidence display
- SQLite prediction history and dashboard

## Dataset structure
```text
dataset/
  Tomato___Early_blight/
    image1.jpg
  Tomato___healthy/
    image2.jpg
  Potato___Early_blight/
    image3.jpg
```

## Train
```bash
pip install -r requirements.txt
python train.py --data dataset --epochs 5
```
Training writes `crop_disease_efficientnet.keras` and `class_labels.txt`.

## Run dashboard
```bash
streamlit run app.py
```
Upload the model, paste the labels in the exact order shown in `class_labels.txt`, then upload a leaf image. The app does not generate predictions until a trained model is provided.
