import streamlit as st, sqlite3, numpy as np, pandas as pd
from pathlib import Path
from datetime import datetime
from PIL import Image
DB=Path(__file__).with_name("crop_predictions.db")
def connect():
    c=sqlite3.connect(DB); c.execute("CREATE TABLE IF NOT EXISTS predictions(id INTEGER PRIMARY KEY,created TEXT,image_name TEXT,label TEXT,confidence REAL)"); c.commit(); return c
st.set_page_config(page_title="Crop Health AI",page_icon="🌱",layout="wide")
st.title("🌱 Crop Pest & Disease Detection")
st.caption("Kaggle crop-leaf image dataset · EfficientNetB0 · Prediction dashboard")
with st.sidebar:
    st.header("Trained model")
    model_upload=st.file_uploader("Upload Keras model",type=["keras"])
    labels=st.text_area("Class labels, one per line",help="Use exactly the same class order used during training.")
image_file=st.file_uploader("Upload leaf image",type=["jpg","jpeg","png"])
if image_file:
    image=Image.open(image_file).convert("RGB"); st.image(image,caption="Uploaded leaf",width=420)
    if model_upload and labels.strip():
        model_path=Path(__file__).with_name("user_model.keras"); model_path.write_bytes(model_upload.getvalue())
        try:
            import tensorflow as tf
            model=tf.keras.models.load_model(model_path)
            shape=model.input_shape
            h,w=shape[1],shape[2]
            arr=np.asarray(image.resize((w,h)),dtype="float32")
            scores=np.asarray(model.predict(arr[None,...],verbose=0))[0]
            class_names=[x.strip() for x in labels.splitlines() if x.strip()]
            if len(class_names)!=len(scores): st.error(f"Expected {len(scores)} class labels, got {len(class_names)}.")
            else:
                idx=int(np.argmax(scores)); label=class_names[idx]; confidence=float(scores[idx])
                a,b=st.columns(2); a.metric("Predicted class",label); b.metric("Confidence",f"{confidence:.1%}")
                c=connect(); c.execute("INSERT INTO predictions(created,image_name,label,confidence) VALUES(?,?,?,?)",(datetime.now().isoformat(timespec="seconds"),image_file.name,label,confidence)); c.commit(); c.close()
        except Exception as e: st.error(f"Model could not be loaded or run: {e}")
    else: st.info("Upload a trained .keras model and its ordered class labels to run an actual prediction.")
st.divider(); st.subheader("Prediction history")
c=connect(); history=pd.read_sql_query("SELECT * FROM predictions ORDER BY id DESC",c); c.close()
a,b,d=st.columns(3); a.metric("Saved predictions",len(history)); b.metric("Classes detected",history.label.nunique() if len(history) else 0); d.metric("Mean confidence",f"{history.confidence.mean():.1%}" if len(history) else "—")
if len(history): st.bar_chart(history.label.value_counts()); st.dataframe(history,use_container_width=True)
