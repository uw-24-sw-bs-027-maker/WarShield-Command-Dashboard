import streamlit as st, pandas as pd, numpy as np, sqlite3, pickle
from pathlib import Path
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
DB=Path(__file__).with_name("activity_history.db")
def connect():
    c=sqlite3.connect(DB); c.execute("CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY,created TEXT,dataset TEXT,rows INTEGER,accuracy REAL,target TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS predictions(id INTEGER PRIMARY KEY,created TEXT,activity TEXT,confidence REAL)"); c.commit(); return c
st.set_page_config(page_title="Human Activity Recognition",page_icon="🏃",layout="wide")
st.title("🏃 Human Activity Recognition")
st.caption("Kaggle labelled sensor dataset · Random Forest · Evaluation dashboard")
with st.sidebar:
    st.header("Dataset")
    file=st.file_uploader("Upload labelled CSV",type=["csv"])
    st.info("CSV needs numeric sensor features and one activity label column.")
if file:
    df=pd.read_csv(file); st.subheader("Dataset preview"); st.dataframe(df.head(10),use_container_width=True)
    target=st.selectbox("Activity label column",df.columns,index=len(df.columns)-1)
    features=[x for x in df.select_dtypes(include=np.number).columns if x!=target]
    features=st.multiselect("Sensor feature columns",features,default=features)
    if st.button("Train Random Forest",type="primary",disabled=not features):
        data=df[features+[target]].dropna()
        if data[target].nunique()<2: st.error("Target must contain at least two classes.")
        elif data[target].value_counts().min()<2: st.error("Each activity class needs at least two rows for a stratified train/test split.")
        else:
            Xtr,Xte,ytr,yte=train_test_split(data[features],data[target],test_size=.2,random_state=42,stratify=data[target])
            model=RandomForestClassifier(n_estimators=150,random_state=42,class_weight="balanced")
            model.fit(Xtr,ytr); pred=model.predict(Xte); acc=accuracy_score(yte,pred)
            st.session_state["har_model"]=model; st.session_state["har_features"]=features
            with open(Path(__file__).with_name("activity_model.pkl"),"wb") as f: pickle.dump({"model":model,"features":features},f)
            c=connect(); c.execute("INSERT INTO runs(created,dataset,rows,accuracy,target) VALUES(?,?,?,?,?)",(datetime.now().isoformat(timespec="seconds"),file.name,len(data),acc,target)); c.commit(); c.close()
            st.success("Model trained and saved."); st.metric("Test accuracy",f"{acc:.1%}")
            st.subheader("Classification report"); st.dataframe(pd.DataFrame(classification_report(yte,pred,output_dict=True,zero_division=0)).T,use_container_width=True)
            st.subheader("Confusion matrix"); st.dataframe(pd.DataFrame(confusion_matrix(yte,pred,labels=model.classes_),index=model.classes_,columns=model.classes_),use_container_width=True)
if "har_model" in st.session_state:
    st.divider(); st.subheader("Try a sensor record")
    features=st.session_state["har_features"]; values={}
    cols=st.columns(3)
    for i,name in enumerate(features): values[name]=cols[i%3].number_input(name,value=0.0,key="sensor_"+name)
    if st.button("Predict activity"):
        model=st.session_state["har_model"]; row=pd.DataFrame([[values[f] for f in features]],columns=features)
        probs=model.predict_proba(row)[0]; idx=int(np.argmax(probs)); label=str(model.classes_[idx]); conf=float(probs[idx])
        st.success(f"Predicted activity: {label} ({conf:.1%})")
        c=connect(); c.execute("INSERT INTO predictions(created,activity,confidence) VALUES(?,?,?)",(datetime.now().isoformat(timespec="seconds"),label,conf)); c.commit(); c.close()
st.divider(); st.subheader("Experiment history")
c=connect(); runs=pd.read_sql_query("SELECT * FROM runs ORDER BY id DESC",c); preds=pd.read_sql_query("SELECT * FROM predictions ORDER BY id DESC",c); c.close()
a,b,d=st.columns(3); a.metric("Training runs",len(runs)); b.metric("Predictions",len(preds)); d.metric("Latest accuracy",f"{runs.accuracy.iloc[0]:.1%}" if len(runs) else "—")
if len(runs): st.dataframe(runs,use_container_width=True)
if len(preds): st.bar_chart(preds.activity.value_counts()); st.dataframe(preds,use_container_width=True)
