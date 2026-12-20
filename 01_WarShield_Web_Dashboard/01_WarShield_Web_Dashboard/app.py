from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
from datetime import datetime
app = Flask(__name__)
app.secret_key = "change-this-development-key"
DB = Path(__file__).with_name("warshield.db")
def db():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    con.executescript("""
    CREATE TABLE IF NOT EXISTS personnel(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,role TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Active');
    CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,category TEXT NOT NULL,created TEXT NOT NULL,notes TEXT);
    CREATE TABLE IF NOT EXISTS assets(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,category TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Available');
    """)
    con.commit(); return con
@app.route("/")
def dashboard():
    con=db()
    counts={t:con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("personnel","reports","assets")}
    recent=con.execute("SELECT * FROM reports ORDER BY id DESC LIMIT 5").fetchall()
    con.close()
    return render_template("dashboard.html",counts=counts,recent=recent)
@app.route("/personnel",methods=["GET","POST"])
def personnel():
    con=db()
    if request.method=="POST":
        name=request.form.get("name","").strip(); role=request.form.get("role","").strip()
        if name and role:
            con.execute("INSERT INTO personnel(name,role,status) VALUES(?,?,?)",(name,role,request.form.get("status","Active"))); con.commit(); flash("Record added.")
        else: flash("Name and role are required.")
        con.close(); return redirect(url_for("personnel"))
    rows=con.execute("SELECT * FROM personnel ORDER BY id DESC").fetchall(); con.close()
    return render_template("table.html",title="Personnel",rows=rows,kind="personnel")
@app.route("/reports",methods=["GET","POST"])
def reports():
    con=db()
    if request.method=="POST":
        title=request.form.get("title","").strip(); category=request.form.get("category","General").strip(); notes=request.form.get("notes","").strip()
        if title:
            con.execute("INSERT INTO reports(title,category,created,notes) VALUES(?,?,?,?)",(title,category,datetime.now().strftime("%Y-%m-%d %H:%M"),notes)); con.commit(); flash("Report saved.")
        else: flash("Report title is required.")
        con.close(); return redirect(url_for("reports"))
    rows=con.execute("SELECT * FROM reports ORDER BY id DESC").fetchall(); con.close()
    return render_template("table.html",title="Reports",rows=rows,kind="reports")
@app.route("/assets",methods=["GET","POST"])
def assets():
    con=db()
    if request.method=="POST":
        name=request.form.get("name","").strip(); category=request.form.get("category","").strip()
        if name and category:
            con.execute("INSERT INTO assets(name,category,status) VALUES(?,?,?)",(name,category,request.form.get("status","Available"))); con.commit(); flash("Asset added.")
        else: flash("Name and category are required.")
        con.close(); return redirect(url_for("assets"))
    rows=con.execute("SELECT * FROM assets ORDER BY id DESC").fetchall(); con.close()
    return render_template("table.html",title="Assets",rows=rows,kind="assets")
@app.post("/delete/<kind>/<int:item_id>")
def delete(kind,item_id):
    if kind not in {"personnel","reports","assets"}: return "Not found",404
    con=db(); con.execute(f"DELETE FROM {kind} WHERE id=?",(item_id,)); con.commit(); con.close()
    flash("Record deleted."); return redirect(url_for(kind))
if __name__=="__main__": app.run(debug=True)
