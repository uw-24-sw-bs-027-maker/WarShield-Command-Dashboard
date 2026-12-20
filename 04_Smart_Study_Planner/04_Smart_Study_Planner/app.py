import streamlit as st, sqlite3, pandas as pd
from pathlib import Path
from datetime import date
DB=Path(__file__).with_name("study_planner.db")
def connect():
    c=sqlite3.connect(DB); c.execute("""CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY,title TEXT NOT NULL,subject TEXT,due_date TEXT,priority TEXT,status TEXT DEFAULT 'Pending',notes TEXT)"""); c.commit(); return c
st.set_page_config(page_title="Smart Study Planner",page_icon="📚",layout="wide")
st.title("📚 Smart Study Planner")
st.caption("Task management · Deadline tracking · SQLite dashboard")
c=connect()
with st.sidebar:
    st.header("Add task")
    with st.form("add_task",clear_on_submit=True):
        title=st.text_input("Task title"); subject=st.text_input("Subject")
        due=st.date_input("Due date",value=date.today()); priority=st.selectbox("Priority",["High","Medium","Low"])
        notes=st.text_area("Notes")
        if st.form_submit_button("Add task",type="primary"):
            if title.strip():
                c.execute("INSERT INTO tasks(title,subject,due_date,priority,notes) VALUES(?,?,?,?,?)",(title.strip(),subject,due.isoformat(),priority,notes)); c.commit(); st.success("Task added.")
            else: st.error("Task title is required.")
df=pd.read_sql_query("SELECT * FROM tasks ORDER BY due_date",c)
total=len(df); completed=int((df.status=="Completed").sum()) if total else 0; pending=total-completed
overdue=int(((df.status=="Pending")&(pd.to_datetime(df.due_date).dt.date<date.today())).sum()) if total else 0
a,b,d,e=st.columns(4); a.metric("Total tasks",total); b.metric("Completed",completed); d.metric("Pending",pending); e.metric("Overdue",overdue)
st.subheader("Overall progress"); st.progress(completed/total if total else 0); st.caption(f"{completed} of {total} completed")
filter_status=st.selectbox("Show tasks",["All","Pending","Completed"])
view=df if filter_status=="All" else df[df.status==filter_status]
for _,r in view.iterrows():
    with st.container(border=True):
        x,y,z=st.columns([4,1,1])
        x.markdown(f"**{r.title}** · {r.subject or 'No subject'}  \nDue: {r.due_date} · {r.priority} priority · {r.status}")
        if r.status=="Pending":
            if y.button("Complete",key=f"complete_{r.id}"):
                c.execute("UPDATE tasks SET status='Completed' WHERE id=?",(int(r.id),)); c.commit(); st.rerun()
        else: y.success("Done")
        if z.button("Delete",key=f"delete_{r.id}"):
            c.execute("DELETE FROM tasks WHERE id=?",(int(r.id),)); c.commit(); st.rerun()
        if r.notes: st.caption(r.notes)
left,right=st.columns(2)
with left:
    st.subheader("Tasks by priority")
    if total: st.bar_chart(df.priority.value_counts())
with right:
    st.subheader("Upcoming deadlines")
    upcoming=df[df.status=="Pending"].sort_values("due_date").head(5)
    st.dataframe(upcoming[["title","due_date","priority"]],use_container_width=True,hide_index=True)
st.download_button("Export task data (CSV)",df.to_csv(index=False).encode("utf-8"),"study_tasks.csv","text/csv")
c.close()
