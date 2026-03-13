"""
╔══════════════════════════════════════════════════════════════════════╗
║   STUDENT INFORMATION SYSTEM                                         ║
║   PyQt6 · SQLite3 · Matplotlib · bcrypt · Academic Calendar          ║
╠══════════════════════════════════════════════════════════════════════╣
║   pip install PyQt6 matplotlib bcrypt                                ║
║   Login:  admin / admin123   |   registrar / reg2024                 ║
╚══════════════════════════════════════════════════════════════════════╝

UI IMPROVEMENTS:
  • Login panel: inputs now have clearly visible, distinct background fill
    so borders don't appear to float on same-color background.
  • Login button: gradient matches the main accent system (blue/violet).
  • Removed all double/ghost borders from cards, sidebar logo, user box.
  • StudentDetailPanel: removed conflicting outer border — left accent stripe only.
  • Calendar event cards: cleaned up redundant border declarations.
  • Sidebar nav logo/user box: removed inner border clutter.
  • Stat cards: unified shadow-style border, no double-border artifacts.
  • Table corner button: consistent with header styling.
  • QTextEdit and QScrollArea: removed stray outlines.
  • Scrollbar styling tightened — no background bleed.
  • Toggle password button: fixed border bleed with input field.
  • Overall: every "border on same color as background" case eliminated.
"""

import sys, re, sqlite3, warnings, csv, os
from datetime import datetime, date
import bcrypt

warnings.filterwarnings("ignore", category=DeprecationWarning,
                        message=r".*sipPyTypeDict.*")

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QComboBox, QFrame, QStackedWidget, QHeaderView, QDialog,
    QGridLayout, QScrollArea, QGraphicsOpacityEffect, QTextEdit,
    QSizePolicy, QCalendarWidget, QFileDialog, QAbstractItemView
)
from PyQt6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, QRect, QTimer, QDate,
    QAbstractAnimation, QPoint
)
from PyQt6.QtGui import (
    QFont, QColor, QPalette, QCursor, QBrush, QTextCharFormat,
    QPixmap, QIcon, QImage
)

import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# ══════════════════════════════════════════════
#  LOGO HELPER
# ══════════════════════════════════════════════
def _logo_pixmap(w: int, h: int = -1) -> "QPixmap":
    """Load Logo.png from the same folder as this script, scaled to fit."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Logo.png")
    px = QPixmap(path)
    if px.isNull():
        return QPixmap()
    if h < 0:
        return px.scaledToWidth(w, Qt.TransformationMode.SmoothTransformation)
    return px.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio,
                     Qt.TransformationMode.SmoothTransformation)



# ══════════════════════════════════════════════
#  PALETTE
# ══════════════════════════════════════════════
C = {
    "bg_deep":    "#101823",
    "bg_base":    "#101823",
    "bg_panel":   "#0F1623",
    "bg_card":    "#141C2E",
    "bg_input":   "#1A2236",   # used for inputs — visibly distinct from bg_panel/bg_card
    "bg_input2":  "#202B42",   # slightly lighter input fill for login (more contrast on bg_deep)
    "bg_hover":   "#1C2640",
    "border":     "#1E2D44",
    "border_soft":"#162030",   # subtler internal borders
    "accent":     "#4F6EF7",
    "accent2":    "#7B5CF5",
    "success":    "#22C55E",
    "warning":    "#F59E0B",
    "danger":     "#EF4444",
    "info":       "#38BDF8",
    "text_head":  "#EFF3FF",
    "text_body":  "#C8D3E8",
    "text_muted": "#5A6E8A",
    "text_dim":   "#2A3A52",
}
CC = [C["accent"], C["accent2"], "#EC4899", C["success"],
      C["warning"], C["info"],   C["danger"]]

# ══════════════════════════════════════════════
#  STYLESHEETS
# ══════════════════════════════════════════════
GLOBAL_QSS = f"""
* {{
    font-family: 'Segoe UI', 'SF Pro Text', Arial, sans-serif;
    outline: none;
}}

QMainWindow, QWidget#centralWidget, QWidget#contentPanel {{
    background: {C['bg_base']};
    border: none;
}}

/* ─── Sidebar ─────────────────────────────── */
QWidget#sidebar {{
    background: {C['bg_deep']};
    border-right: 1px solid {C['border']};
}}

QPushButton#navBtn {{
    background: transparent;
    color: {C['text_muted']};
    border: none;
    border-radius: 8px;
    padding: 10px 12px;
    text-align: left;
    font-size: 13px;
}}
QPushButton#navBtn:hover {{
    background: {C['bg_hover']};
    color: {C['text_body']};
}}
QPushButton#navBtn[active="true"] {{
    background: rgba(79,110,247,0.15);
    color: {C['accent']};
    border-left: 3px solid {C['accent']};
    padding-left: 9px;
    font-weight: 700;
}}

/* ─── Cards ────────────────────────────────── */
QWidget#card {{
    background: {C['bg_panel']};
    border-radius: 10px;
    border: 1px solid {C['border']};
}}
QWidget#statCard {{
    background: {C['bg_card']};
    border-radius: 10px;
    border: 1px solid {C['border']};
}}

/* ─── Table ────────────────────────────────── */
QTableWidget {{
    background: {C['bg_panel']};
    alternate-background-color: {C['bg_card']};
    color: {C['text_body']};
    border: 1px solid {C['border']};
    border-radius: 8px;
    gridline-color: {C['border']};
    font-size: 13px;
    selection-background-color: rgba(79,110,247,0.22);
    selection-color: {C['text_head']};
}}
QTableWidget::item {{
    padding: 6px 10px;
    border-right: 1px solid {C['border']};
    border: none;
}}
QTableWidget::item:selected {{
    background: rgba(79,110,247,0.22);
    color: {C['text_head']};
}}
QHeaderView::section {{
    background: {C['bg_deep']};
    color: {C['text_muted']};
    border: none;
    border-right: 1px solid {C['border']};
    border-bottom: 1px solid {C['border']};
    padding: 8px 10px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.6px;
}}
QTableWidget QTableCornerButton::section {{
    background: {C['bg_deep']};
    border: none;
    border-bottom: 1px solid {C['border']};
}}

/* ─── Inputs ───────────────────────────────── */
QLineEdit, QComboBox, QTextEdit {{
    background: {C['bg_input']};
    color: {C['text_head']};
    border: 1px solid {C['border']};
    border-radius: 7px;
    padding: 7px 11px;
    font-size: 13px;
    selection-background-color: {C['accent']};
}}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{
    border: 1px solid {C['accent']};
    background: #1E2840;
}}
QLineEdit[error="true"] {{
    border: 1px solid {C['danger']};
    background: rgba(239,68,68,0.08);
}}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox::down-arrow {{
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {C['text_muted']};
    margin-right: 5px;
}}
QComboBox QAbstractItemView {{
    background: {C['bg_card']};
    color: {C['text_body']};
    border: 1px solid {C['border']};
    selection-background-color: {C['accent']};
    selection-color: white;
    outline: none;
}}

/* ─── Buttons ──────────────────────────────── */
QPushButton#primaryBtn {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {C['accent']}, stop:1 {C['accent2']});
    color: white; border: none; border-radius: 8px;
    padding: 8px 18px; font-size: 13px; font-weight: 600;
}}
QPushButton#primaryBtn:hover {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #3B54D8, stop:1 #6248D0);
}}

QPushButton#successBtn {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {C['accent']}, stop:1 {C['accent2']});
    color: white; border: none; border-radius: 8px;
    padding: 8px 18px; font-size: 13px; font-weight: 600;
}}
QPushButton#successBtn:hover {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #3B54D8, stop:1 #6248D0);
}}

QPushButton#dangerBtn {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #DC2626, stop:1 {C['danger']});
    color: white; border: none; border-radius: 8px;
    padding: 8px 18px; font-size: 13px; font-weight: 600;
}}
QPushButton#dangerBtn:hover {{ background: #B91C1C; }}

QPushButton#neutralBtn {{
    background: {C['bg_card']};
    color: {C['text_body']};
    border: 1px solid {C['border']};
    border-radius: 8px;
    padding: 8px 18px; font-size: 13px;
}}
QPushButton#neutralBtn:hover {{
    background: {C['bg_hover']};
    color: {C['text_head']};
    border-color: {C['accent']};
}}

/* ─── Labels ───────────────────────────────── */
QLabel#sectionTitle {{
    color: {C['text_head']};
    font-size: 18px;
    font-weight: 700;
    background: transparent;
    border: none;
}}
QLabel#sectionSub {{
    color: {C['text_muted']};
    font-size: 12px;
    background: transparent;
    border: none;
}}
QLabel#fieldLabel {{
    color: {C['text_muted']};
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.7px;
    background: transparent;
    border: none;
}}
QLabel {{
    background: transparent;
    border: none;
}}

/* ─── Search bar ───────────────────────────── */
QLineEdit#searchBar {{
    background: {C['bg_card']};
    color: {C['text_head']};
    border: 1px solid {C['border']};
    border-radius: 18px;
    padding: 7px 16px;
    font-size: 13px;
}}
QLineEdit#searchBar:focus {{
    border: 1px solid {C['accent']};
    background: {C['bg_input']};
}}

/* ─── Scrollbars ───────────────────────────── */
QScrollBar:vertical {{
    background: transparent;
    width: 5px;
    margin: 0;
    border: none;
}}
QScrollBar::handle:vertical {{
    background: {C['border']};
    border-radius: 2px;
    min-height: 20px;
    border: none;
}}
QScrollBar::handle:vertical:hover {{ background: {C['text_muted']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; border: none; }}
QScrollBar:horizontal {{
    height: 5px; background: transparent; border: none;
}}
QScrollBar::handle:horizontal {{
    background: {C['border']}; border-radius: 2px; border: none;
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; border: none; }}

QScrollArea {{
    border: none;
    background: transparent;
}}

/* ─── Calendar ─────────────────────────────── */
QCalendarWidget QAbstractItemView:enabled {{
    background: {C['bg_panel']};
    color: {C['text_body']};
    selection-background-color: {C['accent']};
    selection-color: white;
    font-size: 13px;
    gridline-color: {C['border_soft']};
}}
QCalendarWidget QWidget#qt_calendar_navigationbar {{
    background: {C['bg_deep']};
    border-bottom: 1px solid {C['border']};
    padding: 4px;
}}
QCalendarWidget QToolButton {{
    background: transparent;
    color: {C['text_body']};
    border: none;
    font-size: 13px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 5px;
}}
QCalendarWidget QToolButton:hover {{
    background: {C['bg_hover']};
    color: {C['accent']};
}}
QCalendarWidget QAbstractItemView:disabled {{ color: {C['text_dim']}; }}
QCalendarWidget QSpinBox {{
    background: {C['bg_input']};
    color: {C['text_head']};
    border: 1px solid {C['border']};
    border-radius: 4px;
    padding: 2px 5px;
}}
"""

LOGIN_QSS = f"""
* {{ font-family: 'Segoe UI', Arial, sans-serif; outline: none; }}

/* ── Whole-window base ── */
QMainWindow {{ background: {C['bg_deep']}; }}
QWidget     {{ background: transparent; color: {C['text_body']}; border: none; }}

/* The two top-level panels need their own solid background */
QWidget#loginLeft  {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
    stop:0 #080D1C, stop:0.6 #0B1226, stop:1 #060A12); }}
QWidget#loginRight {{ background: {C['bg_deep']}; }}

/* ── Login card ── */
QWidget#loginCard {{
    background: {C['bg_panel']};
    border-radius: 14px;
    border: 1px solid {C['border']};
}}

/* ── Labels inside the card ── */
QLabel {{
    background: transparent;
    border: none;
}}
QLabel#loginTitle {{
    color: {C['text_head']};
    font-size: 23px;
    font-weight: 700;
}}
QLabel#loginHint  {{ color: {C['text_muted']}; font-size: 12px; }}
QLabel#fieldLabel {{
    color: {C['text_muted']};
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.7px;
}}
QLabel#errorLbl   {{ color: {C['danger']}; font-size: 12px; }}

/* ── Input fields: white-ish fill, clearly visible ── */
QLineEdit {{
    background: #E8EDF8;
    color: #1A2236;
    border: 1.5px solid #B8C4D8;
    border-radius: 10px;
    padding: 11px 14px;
    font-size: 14px;
    selection-background-color: {C['accent']};
    selection-color: white;
}}
QLineEdit:focus {{
    border: 1.5px solid {C['accent']};
    background: #F0F4FF;
}}
QLineEdit[error="true"] {{
    border: 1.5px solid {C['danger']};
    background: #FEE8E8;
}}

/* ── Sign-in button ── */
QPushButton#loginBtn {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 {C['accent']}, stop:1 {C['accent2']});
    color: white;
    border: none;
    border-radius: 10px;
    padding: 13px;
    font-size: 15px;
    font-weight: 700;
}}
QPushButton#loginBtn:hover {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #3B54D8, stop:1 #6248D0);
}}
QPushButton#loginBtn:disabled {{
    background: {C['bg_card']};
    color: {C['text_muted']};
}}

QScrollBar:vertical {{ width: 0px; }}
"""

# ══════════════════════════════════════════════
#  DATABASE
# ══════════════════════════════════════════════
DB_FILE = "sis.db"

def _conn():
    return sqlite3.connect(DB_FILE)

def init_db():
    conn = _conn()
    cur  = conn.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            username  TEXT UNIQUE NOT NULL,
            password  TEXT NOT NULL,
            role      TEXT DEFAULT 'staff',
            full_name TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name  TEXT NOT NULL,
            age        INTEGER NOT NULL,
            gender     TEXT NOT NULL,
            course     TEXT NOT NULL,
            year_level INTEGER NOT NULL,
            status     TEXT NOT NULL,
            email      TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            event_date  TEXT NOT NULL,
            event_time  TEXT DEFAULT '',
            category    TEXT DEFAULT 'General',
            description TEXT DEFAULT '',
            created_at  TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS archived_students (
            student_id TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name  TEXT NOT NULL,
            age        INTEGER NOT NULL,
            gender     TEXT NOT NULL,
            course     TEXT NOT NULL,
            year_level INTEGER NOT NULL,
            status     TEXT NOT NULL,
            email      TEXT NOT NULL,
            archived_at TEXT DEFAULT (datetime('now')),
            reason      TEXT DEFAULT ''
        );
    """)

    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        for uname, pwd, role, full in [
            ("admin",     "admin123", "admin", "System Administrator"),
            ("registrar", "reg2024",  "staff", "Registrar Staff"),
        ]:
            h = bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()
            cur.execute("INSERT INTO users VALUES(NULL,?,?,?,?)", (uname,h,role,full))

    cur.execute("SELECT COUNT(*) FROM students")
    if cur.fetchone()[0] == 0:
        cur.executemany("INSERT INTO students VALUES(?,?,?,?,?,?,?,?,?)", [
            ("20240001","Maria","Santos",20,"Female","BSCS",2,"Active","maria@unibat.edu"),
            ("20240002","Juan","Dela Cruz",21,"Male","BSIT",3,"Active","juan@unibat.edu"),
            ("20240003","Ana","Reyes",19,"Female","BSBA",1,"Active","ana@unibat.edu"),
            ("20240004","Carlos","Gomez",22,"Male","BSCE",4,"Irregular","carlos@unibat.edu"),
            ("20240005","Liza","Flores",20,"Female","BSCS",2,"Active","liza@unibat.edu"),
            ("20240006","Marco","Cruz",23,"Male","BSEE",4,"Dropped","marco@unibat.edu"),
            ("20240007","Sofia","Garcia",19,"Female","BSBA",1,"Active","sofia@unibat.edu"),
            ("20240008","Paolo","Tan",21,"Male","BSIT",3,"Irregular","paolo@unibat.edu"),
            ("20240009","Rina","Lopez",20,"Female","BSCE",2,"Active","rina@unibat.edu"),
            ("20240010","Anton","Navarro",22,"Male","BSCS",4,"Active","anton@unibat.edu"),
            ("20240011","Chloe","Mendoza",19,"Female","BSEE",1,"Active","chloe@unibat.edu"),
            ("20240012","Ryan","Villanueva",21,"Male","BSBA",3,"Active","ryan@unibat.edu"),
            ("20240013","Diana","Castro",20,"Female","BSIT",2,"Irregular","diana@unibat.edu"),
            ("20240014","Luis","Torres",23,"Male","BSCS",4,"Dropped","luis@unibat.edu"),
            ("20240015","Maya","Ramos",19,"Female","BSCE",1,"Active","maya@unibat.edu"),
        ])

    cur.execute("SELECT COUNT(*) FROM events")
    if cur.fetchone()[0] == 0:
        y = date.today().year; m = date.today().month
        nm = m+1 if m < 12 else 1; ny = y if m < 12 else y+1
        cur.executemany("INSERT INTO events(title,event_date,event_time,category,description) VALUES(?,?,?,?,?)", [
            ("Enrollment Period Ends",   f"{y}-{m:02d}-20","08:00","Academic","Last day of enrollment."),
            ("Midterm Examinations",     f"{y}-{m:02d}-22","07:00","Exam",    "All sections."),
            ("SIS Maintenance Window",   f"{y}-{m:02d}-25","22:00","Admin",   "Scheduled downtime."),
            ("Foundation Day",           f"{y}-{m:02d}-28","08:00","Event",   "University Foundation Day."),
            ("Final Examinations Start", f"{ny}-{nm:02d}-05","07:00","Exam",  "Finals week begins."),
            ("Graduation Ceremony",      f"{ny}-{nm:02d}-15","09:00","Event", "Commencement exercises."),
        ])

    conn.commit()
    conn.close()

# ── Query helpers ──────────────────────────────
def db_verify(u, p):
    c = _conn()
    row = c.execute("SELECT password FROM users WHERE username=?", (u,)).fetchone()
    c.close()
    return bool(row and bcrypt.checkpw(p.encode(), row[0].encode()))

def db_change_password(u, new_p):
    h = bcrypt.hashpw(new_p.encode(), bcrypt.gensalt()).decode()
    c = _conn(); c.execute("UPDATE users SET password=? WHERE username=?", (h, u)); c.commit(); c.close()

def db_user_info(u):
    c = _conn()
    r = c.execute("SELECT full_name,role FROM users WHERE username=?", (u,)).fetchone()
    c.close(); return r

def db_students(search=""):
    c = _conn()
    if search:
        q = f"%{search}%"
        r = c.execute(
            "SELECT * FROM students WHERE student_id LIKE ? OR "
            "first_name LIKE ? OR last_name LIKE ? OR course LIKE ? ORDER BY student_id",
            (q,q,q,q)).fetchall()
    else:
        r = c.execute("SELECT * FROM students ORDER BY student_id").fetchall()
    c.close(); return r

def db_insert_student(d):
    c = _conn(); c.execute("INSERT INTO students VALUES(?,?,?,?,?,?,?,?,?)",d); c.commit(); c.close()

def db_update_student(d):
    c = _conn()
    c.execute("UPDATE students SET first_name=?,last_name=?,age=?,gender=?,"
              "course=?,year_level=?,status=?,email=? WHERE student_id=?",
              (d[1],d[2],d[3],d[4],d[5],d[6],d[7],d[8],d[0]))
    c.commit(); c.close()

def db_delete_student(sid):
    c = _conn(); c.execute("DELETE FROM students WHERE student_id=?",(sid,)); c.commit(); c.close()

def db_sid_exists(sid):
    c = _conn()
    r = c.execute("SELECT 1 FROM students WHERE student_id=?",(sid,)).fetchone()
    c.close(); return r is not None

def db_stats():
    c = _conn()
    total = c.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    by_yr = c.execute("SELECT year_level,COUNT(*) FROM students GROUP BY year_level ORDER BY 1").fetchall()
    by_cr = c.execute("SELECT course,COUNT(*) FROM students GROUP BY course ORDER BY 1").fetchall()
    by_st = c.execute("SELECT status,COUNT(*) FROM students GROUP BY status").fetchall()
    c.close(); return total, by_yr, by_cr, by_st

def db_events(date_str=None):
    c = _conn()
    if date_str:
        r = c.execute("SELECT * FROM events WHERE event_date=? ORDER BY event_time",(date_str,)).fetchall()
    else:
        r = c.execute("SELECT * FROM events ORDER BY event_date,event_time").fetchall()
    c.close(); return r

def db_event_dates(year, month):
    s = f"{year}-{month:02d}-01"; e = f"{year}-{month:02d}-31"
    c = _conn()
    r = c.execute("SELECT event_date,COUNT(*) FROM events WHERE event_date BETWEEN ? AND ? GROUP BY event_date",(s,e)).fetchall()
    c.close(); return {row[0]: row[1] for row in r}

def db_insert_event(title, ds, ts, cat, desc):
    c = _conn()
    c.execute("INSERT INTO events(title,event_date,event_time,category,description) VALUES(?,?,?,?,?)",
              (title,ds,ts,cat,desc)); c.commit(); c.close()

def db_delete_event(eid):
    c = _conn(); c.execute("DELETE FROM events WHERE id=?",(eid,)); c.commit(); c.close()

def db_archive_student(sid, reason=""):
    c = _conn()
    row = c.execute("SELECT * FROM students WHERE student_id=?", (sid,)).fetchone()
    if row:
        c.execute("INSERT OR REPLACE INTO archived_students VALUES(?,?,?,?,?,?,?,?,?,datetime('now'),?)",
                  (*row, reason))
        c.execute("DELETE FROM students WHERE student_id=?", (sid,))
        c.commit()
    c.close()

def db_restore_student(sid):
    c = _conn()
    row = c.execute("SELECT student_id,first_name,last_name,age,gender,course,year_level,status,email "
                    "FROM archived_students WHERE student_id=?", (sid,)).fetchone()
    if row:
        c.execute("INSERT OR REPLACE INTO students VALUES(?,?,?,?,?,?,?,?,?)", row)
        c.execute("DELETE FROM archived_students WHERE student_id=?", (sid,))
        c.commit()
    c.close()

def db_delete_archived(sid):
    c = _conn(); c.execute("DELETE FROM archived_students WHERE student_id=?", (sid,)); c.commit(); c.close()

def db_archived_students(search=""):
    c = _conn()
    if search:
        q = f"%{search}%"
        r = c.execute(
            "SELECT student_id,first_name,last_name,age,gender,course,year_level,status,email,"
            "archived_at,reason FROM archived_students WHERE student_id LIKE ? OR "
            "first_name LIKE ? OR last_name LIKE ? OR course LIKE ? ORDER BY archived_at DESC",
            (q,q,q,q)).fetchall()
    else:
        r = c.execute(
            "SELECT student_id,first_name,last_name,age,gender,course,year_level,status,email,"
            "archived_at,reason FROM archived_students ORDER BY archived_at DESC").fetchall()
    c.close(); return r

def db_archive_count():
    c = _conn()
    n = c.execute("SELECT COUNT(*) FROM archived_students").fetchone()[0]
    c.close(); return n


# ══════════════════════════════════════════════
#  ANIMATION HELPERS
# ══════════════════════════════════════════════
def press_anim(btn: QPushButton):
    if btn.width() < 4 or btn.height() < 4:
        return
    a = QPropertyAnimation(btn, b"geometry")
    a.setDuration(100)
    r = btn.geometry()
    s = QRect(r.x()+2, r.y()+2, r.width()-4, r.height()-4)
    a.setKeyValueAt(0, r); a.setKeyValueAt(0.5, s); a.setKeyValueAt(1, r)
    a.setEasingCurve(QEasingCurve.Type.OutBack)
    a.start(QAbstractAnimation.DeletionPolicy.DeleteWhenStopped)

def fade_in(widget: QWidget, duration=280):
    if widget is None: return
    prev = getattr(widget, "_fade_anim", None)
    if prev:
        try: prev.stop()
        except: pass
    eff = QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(eff)
    eff.setOpacity(0.0)
    a = QPropertyAnimation(eff, b"opacity")
    a.setDuration(duration); a.setStartValue(0.0); a.setEndValue(1.0)
    a.setEasingCurve(QEasingCurve.Type.OutCubic)
    widget._fade_anim = a
    def _done():
        eff.setOpacity(1.0)
        try:
            if widget.graphicsEffect() is eff:
                widget.setGraphicsEffect(None)
        except: pass
        widget._fade_anim = None
    a.finished.connect(_done)
    a.start(QAbstractAnimation.DeletionPolicy.DeleteWhenStopped)

def flash_err(w: QLineEdit):
    w.setProperty("error", True); w.style().unpolish(w); w.style().polish(w)
    QTimer.singleShot(1500, lambda: (
        w.setProperty("error", False), w.style().unpolish(w), w.style().polish(w)))

# ══════════════════════════════════════════════
#  MODAL DIALOGS
# ══════════════════════════════════════════════
_CARD_CSS = (f"QWidget{{background:{C['bg_panel']};border-radius:12px;"
             f"border:1px solid {C['border']};}}"
             f"QLabel{{color:{C['text_body']};background:transparent;border:none;}}")

class _BaseDlg(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setModal(True)

    def showEvent(self, e):
        super().showEvent(e)
        eff = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(eff)
        a = QPropertyAnimation(eff, b"opacity")
        a.setDuration(160); a.setStartValue(0.0); a.setEndValue(1.0)
        def _cleanup():
            try:
                eff.setOpacity(1.0)
                if self.graphicsEffect() is eff:
                    self.setGraphicsEffect(None)
            except Exception:
                pass
            if getattr(self, "_show_anim", None) is a:
                self._show_anim = None
        a.finished.connect(_cleanup)
        self._show_anim = a
        a.start(QAbstractAnimation.DeletionPolicy.DeleteWhenStopped)

class ConfirmDlg(_BaseDlg):
    def __init__(self, title, msg, parent=None):
        super().__init__(parent); self.ok = False
        card = QWidget(); card.setStyleSheet(_CARD_CSS); card.setFixedSize(400, 175)
        lay = QVBoxLayout(card); lay.setContentsMargins(24,20,24,20); lay.setSpacing(8)
        tl = QLabel(title); tl.setStyleSheet(f"font-size:15px;font-weight:700;color:{C['text_head']};background:transparent;border:none;")
        ml = QLabel(msg);   ml.setWordWrap(True); ml.setStyleSheet(f"font-size:13px;color:{C['text_muted']};background:transparent;border:none;")
        lay.addWidget(tl); lay.addWidget(ml); lay.addStretch()
        br = QHBoxLayout()
        cn = QPushButton("Cancel"); cn.setObjectName("neutralBtn")
        cf = QPushButton("Confirm"); cf.setObjectName("primaryBtn")
        cn.clicked.connect(self.reject); cf.clicked.connect(self._ok)
        br.addWidget(cn); br.addStretch(); br.addWidget(cf)
        lay.addLayout(br)
        out = QVBoxLayout(self); out.setContentsMargins(0,0,0,0); out.addWidget(card)

    def _ok(self): self.ok = True; self.accept()

class NotifyDlg(_BaseDlg):
    _KINDS = {"success":(C["success"],"✓"), "error":(C["danger"],"✕"),
              "info":   (C["accent"], "ℹ"), "warning":(C["warning"],"⚠")}

    def __init__(self, title, msg, kind="info", parent=None):
        super().__init__(parent)
        col, ico = self._KINDS.get(kind, (C["accent"],"ℹ"))
        card = QWidget()
        card.setStyleSheet(f"QWidget{{background:{C['bg_panel']};border-radius:12px;"
                           f"border:1px solid {col}40;}}"
                           f"QLabel{{color:{C['text_body']};background:transparent;border:none;}}")
        card.setFixedSize(390, 160)
        lay = QVBoxLayout(card); lay.setContentsMargins(22,18,22,18); lay.setSpacing(6)
        hr = QHBoxLayout()
        hr.addWidget(_lbl(f"{ico}  {title}", style=f"color:{col};font-size:14px;font-weight:700;"))
        hr.addStretch()
        lay.addLayout(hr)
        ml = QLabel(msg); ml.setWordWrap(True)
        ml.setStyleSheet(f"font-size:12px;color:{C['text_muted']};background:transparent;border:none;")
        lay.addWidget(ml); lay.addStretch()
        ok = QPushButton("OK")
        # Use accent gradient for success/info, keep semantic color for error/warning
        if kind in ("success", "info"):
            ok_bg = f"qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {C['accent']},stop:1 {C['accent2']})"
            ok_hv = f"qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #3B54D8,stop:1 #6248D0)"
        else:
            ok_bg = col
            ok_hv = col
        ok.setStyleSheet(
            f"QPushButton{{background:{ok_bg};color:white;border:none;"
            f"border-radius:6px;padding:6px 20px;font-size:13px;font-weight:600;}}"
            f"QPushButton:hover{{background:{ok_hv};}}"
        )
        ok.clicked.connect(self.accept)
        lay.addWidget(ok, alignment=Qt.AlignmentFlag.AlignRight)
        out = QVBoxLayout(self); out.setContentsMargins(0,0,0,0); out.addWidget(card)

class ChangePasswordDlg(_BaseDlg):
    def __init__(self, username, parent=None):
        super().__init__(parent); self.username = username

        # Isolated stylesheet — white inputs, no bleeding from GLOBAL_QSS
        _dlg_qss = (
            f"QWidget#cpwCard{{background:{C['bg_panel']};border-radius:12px;"
            f"border:1px solid {C['border']};}}"
            f"QLabel{{color:{C['text_muted']};background:transparent;border:none;"
            f"font-size:11px;font-weight:700;letter-spacing:0.7px;}}"
            f"QLabel#cpwTitle{{color:{C['text_head']};font-size:15px;font-weight:700;"
            f"letter-spacing:0px;}}"
            f"QLineEdit{{background:#E8EDF8;color:#1A2236;"
            f"border:1.5px solid #B8C4D8;border-radius:8px;"
            f"padding:9px 12px;font-size:13px;min-height:36px;}}"
            f"QLineEdit:focus{{border:1.5px solid {C['accent']};background:#F0F4FF;}}"
            f"QLineEdit[error='true']{{border:1.5px solid {C['danger']};background:#FEE8E8;}}"
            f"QPushButton#neutralBtn{{background:{C['bg_card']};color:{C['text_body']};"
            f"border:1px solid {C['border']};border-radius:8px;"
            f"padding:8px 18px;font-size:13px;}}"
            f"QPushButton#neutralBtn:hover{{background:{C['bg_hover']};"
            f"color:{C['text_head']};border-color:{C['accent']};}}"
            f"QPushButton#primaryBtn{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {C['accent']},stop:1 {C['accent2']});color:white;border:none;"
            f"border-radius:8px;padding:8px 18px;font-size:13px;font-weight:600;}}"
            f"QPushButton#primaryBtn:hover{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #3B54D8,stop:1 #6248D0);}}"
        )

        card = QWidget(); card.setObjectName("cpwCard")
        card.setFixedSize(390, 360)
        card.setStyleSheet(_dlg_qss)

        lay = QVBoxLayout(card); lay.setContentsMargins(26,24,26,22); lay.setSpacing(0)

        title = QLabel("Change Password"); title.setObjectName("cpwTitle")
        lay.addWidget(title); lay.addSpacing(20)

        for lbl_txt, attr, ph in [
            ("CURRENT PASSWORD", "cur",  "Current password"),
            ("NEW PASSWORD",     "new1", "New password"),
            ("CONFIRM PASSWORD", "new2", "Confirm new password"),
        ]:
            lbl = QLabel(lbl_txt); lay.addWidget(lbl); lay.addSpacing(4)
            fld = QLineEdit(); fld.setEchoMode(QLineEdit.EchoMode.Password)
            fld.setPlaceholderText(ph); fld.setFixedHeight(40)
            lay.addWidget(fld); lay.addSpacing(14)
            setattr(self, attr, fld)

        lay.addSpacing(2)
        br = QHBoxLayout(); br.setSpacing(8)
        cn = QPushButton("Cancel"); cn.setObjectName("neutralBtn"); cn.clicked.connect(self.reject)
        sv = QPushButton("Save");   sv.setObjectName("primaryBtn"); sv.clicked.connect(self._save)
        br.addWidget(cn); br.addStretch(); br.addWidget(sv)
        lay.addLayout(br)

        out = QVBoxLayout(self); out.setContentsMargins(0,0,0,0); out.addWidget(card)

    def _save(self):
        cur = self.cur.text(); n1 = self.new1.text(); n2 = self.new2.text()
        if not db_verify(self.username, cur):
            flash_err(self.cur)
            NotifyDlg("Error","Current password is incorrect.","error",self).exec(); return
        if len(n1) < 6:
            flash_err(self.new1)
            NotifyDlg("Error","New password must be at least 6 characters.","error",self).exec(); return
        if n1 != n2:
            flash_err(self.new2)
            NotifyDlg("Error","Passwords do not match.","error",self).exec(); return
        db_change_password(self.username, n1)
        NotifyDlg("Success","Password changed successfully.","success",self).exec()
        self.accept()

# ══════════════════════════════════════════════
#  SMALL HELPERS
# ══════════════════════════════════════════════
def _lbl(text="", obj="", style="") -> QLabel:
    l = QLabel(text)
    if obj:   l.setObjectName(obj)
    if style: l.setStyleSheet(style)
    return l

def _btn(text, obj, cursor=True) -> QPushButton:
    b = QPushButton(text); b.setObjectName(obj)
    if cursor: b.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
    return b

STATUS_COL = {"Active": C["success"], "Irregular": C["warning"], "Dropped": C["danger"]}
CAT_COL    = {"Academic": C["accent"], "Exam": C["danger"], "Event": C["success"],
              "Admin": C["warning"],   "General": C["text_muted"]}

# ══════════════════════════════════════════════
#  MATPLOTLIB CANVAS
# ══════════════════════════════════════════════
class MplCanvas(FigureCanvas):
    def __init__(self, w=5, h=3.4, dpi=90):
        self.fig = Figure(figsize=(w,h), dpi=dpi, facecolor=C["bg_panel"], tight_layout=True)
        super().__init__(self.fig)
        self.setStyleSheet("background:transparent;border:none;")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

# ══════════════════════════════════════════════
#  DASHBOARD
# ══════════════════════════════════════════════
class DashboardPanel(QWidget):
    def __init__(self):
        super().__init__(); self.setObjectName("contentPanel"); self._build(); self.refresh()

    def _build(self):
        sc = QScrollArea(self); sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        sc.setStyleSheet("background:transparent; border:none;")
        ctn = QWidget(); ctn.setObjectName("contentPanel")
        ml = QVBoxLayout(ctn); ml.setContentsMargins(24,20,24,20); ml.setSpacing(16)
        self._ml = ml

        # Header
        hr = QHBoxLayout()
        cv = QVBoxLayout(); cv.setSpacing(2)
        cv.addWidget(_lbl("Dashboard", obj="sectionTitle"))
        self._sub = _lbl("", obj="sectionSub"); cv.addWidget(self._sub)
        hr.addLayout(cv); hr.addStretch()
        # Live clock widget
        clock_w = QWidget()
        clock_w.setStyleSheet(f"background:{C['bg_card']};border-radius:8px;border:1px solid {C['border']};")
        clock_lay = QVBoxLayout(clock_w); clock_lay.setContentsMargins(14,8,14,8); clock_lay.setSpacing(1)
        self._clock_time = _lbl("", style=f"color:{C['accent']};font-size:22px;font-weight:800;font-family:Consolas,monospace;background:transparent;border:none;")
        self._clock_date = _lbl("", style=f"color:{C['text_muted']};font-size:10px;font-weight:600;letter-spacing:0.5px;background:transparent;border:none;")
        self._clock_time.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._clock_date.setAlignment(Qt.AlignmentFlag.AlignCenter)
        clock_lay.addWidget(self._clock_time); clock_lay.addWidget(self._clock_date)
        hr.addWidget(clock_w)
        ml.addLayout(hr)
        # Clock timer — ticks every second
        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._tick_clock)
        self._clock_timer.start(1000)
        self._tick_clock()

        # Stat row
        self._stat_row = QHBoxLayout(); self._stat_row.setSpacing(10)
        ml.addLayout(self._stat_row)

        # Charts
        cr = QHBoxLayout(); cr.setSpacing(12)
        self._bar = MplCanvas(5, 3.2); self._pie = MplCanvas(4, 3.2); self._dnt = MplCanvas(4, 3.2)
        for cv_ in (self._bar, self._pie, self._dnt):
            w = QWidget(); w.setObjectName("card")
            l = QVBoxLayout(w); l.setContentsMargins(8,8,8,8); l.addWidget(cv_)
            cr.addWidget(w)
        ml.addLayout(cr)

        # Upcoming events
        ew = QWidget(); ew.setObjectName("card")
        el = QVBoxLayout(ew); el.setContentsMargins(16,12,16,12); el.setSpacing(6)
        el.addWidget(_lbl("Upcoming Events", style=f"color:{C['text_head']};font-size:13px;font-weight:700;"))
        self._ev_lay = QVBoxLayout(); self._ev_lay.setSpacing(4)
        el.addLayout(self._ev_lay)
        ml.addWidget(ew)

        sc.setWidget(ctn)
        out = QVBoxLayout(self); out.setContentsMargins(0,0,0,0); out.addWidget(sc)

    def _tick_clock(self):
        now = datetime.now()
        self._clock_time.setText(now.strftime("%I:%M:%S %p"))
        self._clock_date.setText(now.strftime("%a, %b %d %Y").upper())

    def refresh(self):
        self._sub.setText(f"Overview  ·  {datetime.now().strftime('%A, %B %d %Y')}")
        total, by_yr, by_cr, by_st = db_stats()

        # Clear stat cards
        while self._stat_row.count():
            it = self._stat_row.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        active   = sum(v for s,v in by_st if s=="Active")
        irreg    = sum(v for s,v in by_st if s=="Irregular")
        dropped  = sum(v for s,v in by_st if s=="Dropped")
        archived = db_archive_count()
        for val, lbl, col in [
            (total,    "Total",     C["accent"]),
            (active,   "Active",    C["success"]),
            (irreg,    "Irregular", C["warning"]),
            (dropped,  "Dropped",   C["danger"]),
            (archived, "Archived",  C["text_muted"]),
        ]:
            self._stat_row.addWidget(self._stat_card(val, lbl, col))

        self._draw_bar(by_yr); self._draw_pie(by_cr); self._draw_donut(by_st)
        self._load_upcoming()

    def _stat_card(self, val, label, color):
        w = QWidget(); w.setObjectName("statCard"); w.setFixedHeight(96)
        # Add a colored top accent bar via border-top
        w.setStyleSheet(f"QWidget#statCard{{background:{C['bg_card']};border-radius:10px;"
                        f"border:1px solid {C['border']};border-top:3px solid {color};}}")
        l = QVBoxLayout(w); l.setContentsMargins(16,12,16,12); l.setSpacing(2)
        vl = _lbl(str(val), style=f"color:{color};font-size:28px;font-weight:800;background:transparent;border:none;")
        ll = _lbl(label.upper(), style=f"color:{C['text_muted']};font-size:11px;font-weight:600;"
                  f"letter-spacing:0.5px;background:transparent;border:none;")
        l.addWidget(vl); l.addWidget(ll)
        return w

    def _ax(self, canvas):
        canvas.fig.clear()
        ax = canvas.fig.add_subplot(111, facecolor=C["bg_panel"])
        for sp in ax.spines.values(): sp.set_color(C["border"])
        ax.tick_params(colors=C["text_muted"], labelsize=9)
        return ax

    def _draw_bar(self, by_yr):
        ax = self._ax(self._bar)
        if by_yr:
            labels = [f"Y{r[0]}" for r in by_yr]; vals = [r[1] for r in by_yr]
            bars = ax.bar(labels, vals, color=CC[:len(labels)], width=0.5, zorder=3)
            ax.bar_label(bars, fmt='%d', color=C["text_muted"], fontsize=9, padding=2)
        ax.set_title("By Year Level", color=C["text_muted"], fontsize=10, pad=6)
        ax.set_facecolor(C["bg_panel"])
        ax.grid(axis='y', color=C["border"], linewidth=0.5, zorder=0)
        self._bar.draw()

    def _draw_pie(self, by_cr):
        ax = self._ax(self._pie)
        if by_cr:
            lbls = [r[0] for r in by_cr]; szs = [r[1] for r in by_cr]
            wedges, texts, autos = ax.pie(szs, labels=lbls, colors=CC[:len(lbls)],
                autopct="%1.0f%%", startangle=90, pctdistance=0.78,
                wedgeprops=dict(edgecolor=C["bg_panel"], linewidth=2))
            for t in texts: t.set_color(C["text_muted"]); t.set_fontsize(8)
            for t in autos: t.set_color("white"); t.set_fontsize(8)
        ax.set_title("By Course", color=C["text_muted"], fontsize=10, pad=6)
        self._pie.draw()

    def _draw_donut(self, by_st):
        ax = self._ax(self._dnt)
        if by_st:
            lbls = [r[0] for r in by_st]; szs = [r[1] for r in by_st]
            cols = [STATUS_COL.get(l, C["accent"]) for l in lbls]
            wedges, texts, autos = ax.pie(szs, labels=lbls, colors=cols,
                autopct="%1.0f%%", startangle=90, pctdistance=0.78,
                wedgeprops=dict(width=0.52, edgecolor=C["bg_panel"], linewidth=2))
            for t in texts: t.set_color(C["text_muted"]); t.set_fontsize(9)
            for t in autos: t.set_color("white"); t.set_fontsize(9)
        ax.set_title("Enrollment Status", color=C["text_muted"], fontsize=10, pad=6)
        self._dnt.draw()

    def _load_upcoming(self):
        while self._ev_lay.count():
            it = self._ev_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        today = date.today().isoformat()
        evts  = [e for e in db_events() if e[2] >= today][:6]
        if not evts:
            self._ev_lay.addWidget(_lbl("No upcoming events.", style=f"color:{C['text_muted']};font-size:12px;"))
            return
        for ev in evts:
            col = CAT_COL.get(ev[4], C["text_muted"])
            row = QWidget()
            row.setStyleSheet(f"background:{C['bg_card']};border-radius:6px;border:1px solid {C['border_soft']};")
            rl = QHBoxLayout(row); rl.setContentsMargins(10,6,10,6); rl.setSpacing(8)
            rl.addWidget(_lbl("●", style=f"color:{col};font-size:9px;background:transparent;border:none;"))
            rl.addWidget(_lbl(ev[2], style=f"color:{C['text_muted']};font-size:11px;font-family:Consolas,monospace;background:transparent;border:none;"))
            rl.addWidget(_lbl(ev[1], style=f"color:{C['text_head']};font-size:13px;font-weight:600;background:transparent;border:none;"))
            rl.addStretch()
            rl.addWidget(_lbl(ev[4], style=f"color:{col};font-size:10px;font-weight:700;"
                              f"background:{col}1A;border-radius:4px;padding:1px 7px;"))
            self._ev_lay.addWidget(row)

# ══════════════════════════════════════════════
#  STUDENTS PANEL
# ══════════════════════════════════════════════
COURSES   = ["BSCS","BSIT","BSBA","BSCE","BSEE","BSME","BSPH","BSED"]
GENDERS   = ["Male","Female","Other"]
STATUSES  = ["Active","Irregular","Dropped"]
YR_LEVS   = ["1","2","3","4"]
TBL_HDR   = ["Student ID","First Name","Last Name","Age","Gender","Course","Year","Status","Email"]

class StudentsPanel(QWidget):
    def __init__(self):
        super().__init__(); self.setObjectName("contentPanel")
        self._sel_id = None; self._build(); self.load_table()

    def _build(self):
        root = QHBoxLayout(self); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # ── Left: form + table ──────────────────
        left_w = QWidget(); left_w.setObjectName("contentPanel")
        left = QVBoxLayout(left_w); left.setContentsMargins(24,20,12,20); left.setSpacing(12)

        # Header
        hv = QVBoxLayout(); hv.setSpacing(2)
        hv.addWidget(_lbl("Manage Students", obj="sectionTitle"))
        hv.addWidget(_lbl("Create, read, update and delete student records", obj="sectionSub"))
        left.addLayout(hv)

        # Form card
        fc = QWidget(); fc.setObjectName("card")
        fl = QVBoxLayout(fc); fl.setContentsMargins(18,14,18,14); fl.setSpacing(8)
        fl.addWidget(_lbl("Student Record", style=f"color:{C['accent']};font-size:13px;font-weight:700;background:transparent;border:none;"))

        grid = QGridLayout(); grid.setSpacing(8)
        grid.setColumnStretch(0,1); grid.setColumnStretch(1,1); grid.setColumnStretch(2,1)
        self._flds = {}
        specs = [
            ("student_id","Student ID *", None,    0,0),
            ("first_name","First Name *",  None,   0,1),
            ("last_name", "Last Name *",   None,   0,2),
            ("age",       "Age *",         None,   1,0),
            ("gender",    "Gender *",      GENDERS,1,1),
            ("course",    "Course *",      COURSES,1,2),
            ("year_level","Year Level *",  YR_LEVS,2,0),
            ("status",    "Status *",      STATUSES,2,1),
            ("email",     "Email *",       None,   2,2),
        ]
        for key, lbl_t, ch, r, c_ in specs:
            grid.addWidget(_lbl(lbl_t, obj="fieldLabel"), r*2, c_)
            w = QComboBox() if ch else QLineEdit()
            if ch: w.addItems(ch)
            else:  w.setPlaceholderText(lbl_t.replace(" *",""))
            grid.addWidget(w, r*2+1, c_)
            self._flds[key] = w
        fl.addLayout(grid)

        # Action buttons
        br = QHBoxLayout(); br.setSpacing(6)
        self._add_btn = _btn("➕  Add",      "successBtn")
        self._upd_btn = _btn("✏️  Update",   "primaryBtn")
        self._arc_btn = _btn("📦  Delete",  "dangerBtn")
        self._clr_btn = _btn("✖  Clear",    "neutralBtn")
        for b in (self._add_btn, self._upd_btn, self._arc_btn, self._clr_btn):
            br.addWidget(b)
        br.addStretch()
        self._add_btn.clicked.connect(self._add)
        self._upd_btn.clicked.connect(self._update)
        self._arc_btn.clicked.connect(self._archive)
        self._clr_btn.clicked.connect(self._clear)
        fl.addLayout(br)
        left.addWidget(fc)

        # Search + export row
        sr = QHBoxLayout(); sr.setSpacing(8)
        self._search = QLineEdit(); self._search.setObjectName("searchBar")
        self._search.setPlaceholderText("🔍  Search ID, name, course…"); self._search.setFixedHeight(34)
        self._search.textChanged.connect(self.load_table)
        exp_btn = _btn("⬇ Export CSV", "neutralBtn"); exp_btn.setFixedHeight(34)
        exp_btn.clicked.connect(self._export_csv)
        self._row_count_lbl = _lbl("", style=f"color:{C['text_muted']};font-size:12px;background:transparent;border:none;")
        sr.addWidget(self._search); sr.addWidget(exp_btn); sr.addWidget(self._row_count_lbl)
        left.addLayout(sr)

        # Table
        self._tbl = QTableWidget()
        self._tbl.setColumnCount(len(TBL_HDR))
        self._tbl.setHorizontalHeaderLabels(TBL_HDR)
        self._tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._tbl.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._tbl.setAlternatingRowColors(True)
        self._tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self._tbl.horizontalHeader().setStretchLastSection(True)
        self._tbl.verticalHeader().setVisible(False)
        self._tbl.setShowGrid(True)
        self._tbl.setGridStyle(Qt.PenStyle.SolidLine)
        self._tbl.clicked.connect(self._row_sel)
        self._tbl.setColumnWidth(0,100); self._tbl.setColumnWidth(1,110)
        self._tbl.setColumnWidth(2,110); self._tbl.setColumnWidth(3,50)
        self._tbl.setColumnWidth(4,70);  self._tbl.setColumnWidth(5,70)
        self._tbl.setColumnWidth(6,50);  self._tbl.setColumnWidth(7,80)
        left.addWidget(self._tbl)

        # ── Right: detail panel ─────────────────
        self._detail = StudentDetailPanel()
        root.addWidget(left_w, 3)
        root.addWidget(self._detail, 1)

    # ── Data ──────────────────────────────────
    def load_table(self):
        s = self._search.text().strip() if hasattr(self,"_search") else ""
        rows = db_students(s)
        self._tbl.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                it = QTableWidgetItem(str(val))
                it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if j == 7:
                    it.setForeground(QColor(STATUS_COL.get(str(val), C["text_muted"])))
                self._tbl.setItem(i, j, it)
        self._row_count_lbl.setText(f"Showing {len(rows)} student{'s' if len(rows)!=1 else ''}")

    def _row_sel(self, idx):
        r = idx.row()
        keys = list(self._flds.keys())
        for ci, key in enumerate(keys):
            cell = self._tbl.item(r, ci)
            if not cell: continue
            w = self._flds[key]
            if isinstance(w, QComboBox):
                i = w.findText(cell.text()); w.setCurrentIndex(i if i>=0 else 0)
            else: w.setText(cell.text())
        self._sel_id = self._tbl.item(r,0).text()
        self._detail.show_student(self._sel_id)

    def _form(self):
        return {k: (w.currentText() if isinstance(w,QComboBox) else w.text().strip())
                for k,w in self._flds.items()}

    def _validate(self, d, upd=False):
        errs = []
        for k, v in d.items():
            if not v:
                if isinstance(self._flds[k], QLineEdit): flash_err(self._flds[k])
                errs.append(f"'{k}' is required.")
        sid = d.get("student_id","")
        if sid and not re.fullmatch(r"\d+", sid):
            flash_err(self._flds["student_id"]); errs.append("Student ID must be digits only.")
        age = d.get("age","")
        if age and not re.fullmatch(r"\d+", age):
            flash_err(self._flds["age"]); errs.append("Age must be a valid integer.")
        elif age and not (15 <= int(age) <= 60):
            flash_err(self._flds["age"]); errs.append("Age must be between 15 and 60.")
        email = d.get("email","")
        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash_err(self._flds["email"]); errs.append("Invalid email address.")
        if not upd and sid and db_sid_exists(sid):
            flash_err(self._flds["student_id"]); errs.append("Student ID already exists.")
        return errs

    def _add(self):
        press_anim(self._add_btn); d = self._form(); errs = self._validate(d)
        if errs: NotifyDlg("Validation Error","\n".join(errs),"error",self).exec(); return
        db_insert_student(tuple(d.values())); self._clear(); self.load_table()
        NotifyDlg("Success","Student record added.","success",self).exec()

    def _update(self):
        press_anim(self._upd_btn)
        if not self._sel_id:
            NotifyDlg("No Selection","Select a student from the table first.","info",self).exec(); return
        d = self._form(); errs = self._validate(d, upd=True)
        if errs: NotifyDlg("Validation Error","\n".join(errs),"error",self).exec(); return
        db_update_student(tuple(d.values())); self._clear(); self.load_table()
        NotifyDlg("Success","Student record updated.","success",self).exec()

    def _archive(self):
        press_anim(self._arc_btn)
        if not self._sel_id:
            NotifyDlg("No Selection","Select a student to archive.","info",self).exec(); return
        dlg = ArchiveReasonDlg(self._sel_id, self)
        dlg.exec()
        if dlg.confirmed:
            db_archive_student(self._sel_id, dlg.reason)
            self._clear(); self.load_table(); self._detail.clear()
            NotifyDlg("Archived", f"Student {dlg.sid} has been archived.", "info", self).exec()

    def _clear(self):
        self._sel_id = None
        for w in self._flds.values():
            w.clear() if isinstance(w, QLineEdit) else w.setCurrentIndex(0)

    def _export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export Students CSV", "students.csv",
                                              "CSV Files (*.csv)")
        if not path: return
        rows = db_students(self._search.text().strip())
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(TBL_HDR)
                w.writerows(rows)
            NotifyDlg("Exported", f"Saved {len(rows)} records to\n{os.path.basename(path)}",
                      "success", self).exec()
        except Exception as ex:
            NotifyDlg("Export Failed", str(ex), "error", self).exec()

class StudentDetailPanel(QWidget):
    """Side panel showing selected student's full profile."""
    def __init__(self):
        super().__init__()
        self.setObjectName("detailPanel")
        self.setFixedWidth(230)
        # Clean left-border only — no redundant outer rectangle
        self.setStyleSheet(
            f"QWidget#detailPanel{{"
            f"  background:{C['bg_panel']};"
            f"  border-left:1px solid {C['border']};"
            f"}}"
            f"QLabel{{background:transparent;border:none;}}"
        )
        lay = QVBoxLayout(self); lay.setContentsMargins(16,20,16,16); lay.setSpacing(0)
        hdr = _lbl("Student Profile", style=f"color:{C['text_head']};font-size:13px;font-weight:700;background:transparent;border:none;")
        lay.addWidget(hdr); lay.addSpacing(12)
        self._rows_lay = QVBoxLayout(); self._rows_lay.setSpacing(8)
        lay.addLayout(self._rows_lay); lay.addStretch()
        self.clear()

    def clear(self):
        while self._rows_lay.count():
            it = self._rows_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        ph = _lbl("Select a student\nfrom the table",
                  style=f"color:{C['text_muted']};font-size:12px;background:transparent;border:none;")
        ph.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._rows_lay.addWidget(ph)

    def show_student(self, sid):
        while self._rows_lay.count():
            it = self._rows_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()
        rows = db_students()
        student = next((r for r in rows if r[0]==sid), None)
        if not student: self.clear(); return
        fields = ["ID","First","Last","Age","Gender","Course","Year","Status","Email"]
        for i, (k, v) in enumerate(zip(fields, student)):
            row_w = QWidget()
            row_w.setStyleSheet(
                f"QWidget{{background:{C['bg_card']};border-radius:6px;border:1px solid {C['border_soft']};}}"
                f"QLabel{{background:transparent;border:none;}}"
            )
            rl = QVBoxLayout(row_w); rl.setContentsMargins(10,7,10,7); rl.setSpacing(1)
            rl.addWidget(_lbl(k.upper(), style=f"color:{C['text_muted']};font-size:10px;font-weight:700;letter-spacing:0.5px;"))
            st = ""
            if k == "Status": st = f"color:{STATUS_COL.get(str(v), C['text_body'])};"
            rl.addWidget(_lbl(str(v), style=f"color:{C['text_head']};font-size:13px;font-weight:600;{st}"))
            self._rows_lay.addWidget(row_w)
        fade_in(self, 200)

# ══════════════════════════════════════════════
#  CALENDAR PANEL
# ══════════════════════════════════════════════
EVT_CATS = ["Academic","Exam","Event","Admin","General"]

class CalendarPanel(QWidget):
    def __init__(self):
        super().__init__(); self.setObjectName("contentPanel")
        self._sel = date.today().isoformat()
        self._build(); self._load_events()

    def _build(self):
        root = QHBoxLayout(self); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # ── Left: calendar + form ───────────────
        lw = QWidget(); lw.setObjectName("contentPanel")
        ll = QVBoxLayout(lw); ll.setContentsMargins(24,20,12,20); ll.setSpacing(12)

        hv = QVBoxLayout(); hv.setSpacing(2)
        hv.addWidget(_lbl("Academic Calendar", obj="sectionTitle"))
        hv.addWidget(_lbl("Schedule and manage academic events", obj="sectionSub"))
        ll.addLayout(hv)

        self._cal = QCalendarWidget()
        self._cal.setGridVisible(True)
        self._cal.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self._cal.setFirstDayOfWeek(Qt.DayOfWeek.Sunday)
        self._cal.setMinimumHeight(270)
        self._cal.clicked.connect(self._on_date)
        self._cal.currentPageChanged.connect(self._on_page)
        ll.addWidget(self._cal)

        # Add event form
        fc = QWidget(); fc.setObjectName("card")
        fl = QVBoxLayout(fc); fl.setContentsMargins(16,12,16,12); fl.setSpacing(7)
        fl.addWidget(_lbl("New Event", style=f"color:{C['accent']};font-size:13px;font-weight:700;"))

        gr = QGridLayout(); gr.setSpacing(7)
        fl.addLayout(gr)
        gr.addWidget(_lbl("TITLE", obj="fieldLabel"),    0,0,1,2)
        self._ev_title = QLineEdit(); self._ev_title.setPlaceholderText("Event title *")
        gr.addWidget(self._ev_title, 1,0,1,2)
        gr.addWidget(_lbl("DATE", obj="fieldLabel"),     2,0)
        gr.addWidget(_lbl("TIME", obj="fieldLabel"),     2,1)
        self._ev_date = QLineEdit(self._sel)
        self._ev_time = QLineEdit(); self._ev_time.setPlaceholderText("HH:MM")
        gr.addWidget(self._ev_date,  3,0)
        gr.addWidget(self._ev_time,  3,1)
        gr.addWidget(_lbl("CATEGORY", obj="fieldLabel"), 4,0,1,2)
        self._ev_cat = QComboBox(); self._ev_cat.addItems(EVT_CATS)
        gr.addWidget(self._ev_cat,   5,0,1,2)
        gr.addWidget(_lbl("DESCRIPTION", obj="fieldLabel"), 6,0,1,2)
        self._ev_desc = QTextEdit(); self._ev_desc.setFixedHeight(54)
        self._ev_desc.setPlaceholderText("Optional…")
        gr.addWidget(self._ev_desc, 7,0,1,2)

        ab = _btn("➕  Add Event", "primaryBtn"); ab.clicked.connect(self._add_event)
        fl.addWidget(ab)
        ll.addWidget(fc); ll.addStretch()

        # ── Right: events list ──────────────────
        rw = QWidget(); rw.setObjectName("contentPanel")
        rl = QVBoxLayout(rw); rl.setContentsMargins(12,20,24,20); rl.setSpacing(10)

        self._day_lbl = _lbl("", style=f"color:{C['text_head']};font-size:15px;font-weight:700;background:transparent;border:none;")
        rl.addWidget(self._day_lbl)

        sc = QScrollArea(); sc.setWidgetResizable(True)
        sc.setFrameShape(QFrame.Shape.NoFrame)
        sc.setStyleSheet("background:transparent;border:none;")
        self._ev_ctn = QWidget(); self._ev_ctn.setObjectName("contentPanel")
        self._ev_lay = QVBoxLayout(self._ev_ctn)
        self._ev_lay.setContentsMargins(0,0,0,0); self._ev_lay.setSpacing(8)
        self._ev_lay.addStretch()
        sc.setWidget(self._ev_ctn)
        rl.addWidget(sc, 1)

        root.addWidget(lw, 0)
        root.addWidget(rw, 1)

    def _on_date(self, qd: QDate):
        self._sel = qd.toString("yyyy-MM-dd")
        self._ev_date.setText(self._sel)
        self._load_events()

    def _on_page(self, yr, mo):
        self._highlight(yr, mo)

    def _highlight(self, yr, mo):
        counts = db_event_dates(yr, mo)
        first = QDate(yr, mo, 1)
        last  = QDate(yr, mo, first.daysInMonth())
        fmt_n = QTextCharFormat()
        fmt_e = QTextCharFormat()
        fmt_e.setBackground(QBrush(QColor(C["accent"] + "3A")))
        fmt_e.setForeground(QBrush(QColor(C["text_head"])))
        d = first
        while d <= last:
            ds = d.toString("yyyy-MM-dd")
            self._cal.setDateTextFormat(d, fmt_e if ds in counts else fmt_n)
            d = d.addDays(1)

    def _load_events(self):
        try:
            dt = datetime.strptime(self._sel, "%Y-%m-%d")
            self._day_lbl.setText(dt.strftime("%A, %B %d, %Y"))
        except: pass

        while self._ev_lay.count() > 1:
            it = self._ev_lay.takeAt(0)
            if it.widget(): it.widget().deleteLater()

        evts = db_events(self._sel)
        if not evts:
            w = _lbl("No events for this day.",
                     style=f"color:{C['text_muted']};font-size:13px;padding:8px 0;background:transparent;border:none;")
            self._ev_lay.insertWidget(0, w)
        else:
            for ev in reversed(evts):
                self._ev_lay.insertWidget(0, self._ev_card(ev))

        sd = self._cal.selectedDate()
        self._highlight(sd.year(), sd.month())

    def _ev_card(self, ev):
        col = CAT_COL.get(ev[4], C["text_muted"])
        card = QWidget(); card.setObjectName("evCard")
        # Clean card: single left-accent border, rest uniform
        card.setStyleSheet(
            f"QWidget#evCard{{"
            f"  background:{C['bg_card']};"
            f"  border-radius:8px;"
            f"  border:1px solid {C['border']};"
            f"  border-left:3px solid {col};"
            f"}}"
            f"QLabel{{background:transparent;border:none;}}"
        )
        lay = QVBoxLayout(card); lay.setContentsMargins(12,9,12,9); lay.setSpacing(3)
        top = QHBoxLayout()
        top.addWidget(_lbl(ev[1], style=f"color:{C['text_head']};font-size:13px;font-weight:700;"))
        top.addStretch()
        top.addWidget(_lbl(ev[4], style=f"color:{col};font-size:10px;font-weight:700;"
                           f"background:{col}1A;border-radius:4px;padding:1px 7px;"))
        xb = QPushButton("✕"); xb.setFixedSize(22,22)
        xb.setStyleSheet(
            f"QPushButton{{background:transparent;color:{C['text_muted']};border:none;font-size:11px;}}"
            f"QPushButton:hover{{color:{C['danger']};}}"
        )
        xb.clicked.connect(lambda _, eid=ev[0]: self._del_event(eid))
        top.addWidget(xb)
        lay.addLayout(top)
        if ev[3]:
            lay.addWidget(_lbl(f"🕐  {ev[3]}", style=f"color:{C['text_muted']};font-size:11px;"))
        if ev[5]:
            lay.addWidget(_lbl(ev[5], style=f"color:{C['text_muted']};font-size:12px;"))
        return card

    def _add_event(self):
        title = self._ev_title.text().strip()
        ds    = self._ev_date.text().strip()
        ts    = self._ev_time.text().strip()
        cat   = self._ev_cat.currentText()
        desc  = self._ev_desc.toPlainText().strip()
        if not title: flash_err(self._ev_title); NotifyDlg("Error","Title is required.","error",self).exec(); return
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ds):
            flash_err(self._ev_date); NotifyDlg("Error","Date must be YYYY-MM-DD.","error",self).exec(); return
        if ts and not re.fullmatch(r"\d{2}:\d{2}", ts):
            flash_err(self._ev_time); NotifyDlg("Error","Time must be HH:MM.","error",self).exec(); return
        db_insert_event(title, ds, ts, cat, desc)
        self._ev_title.clear(); self._ev_desc.clear(); self._ev_time.clear()
        self._sel = ds; self._load_events()
        NotifyDlg("Event Added", f'"{title}" added for {ds}.', "success", self).exec()

    def _del_event(self, eid):
        dlg = ConfirmDlg("Delete Event","Remove this event permanently?", self)
        dlg.exec()
        if dlg.ok: db_delete_event(eid); self._load_events()

# ══════════════════════════════════════════════
#  SETTINGS PANEL
# ══════════════════════════════════════════════
class SettingsPanel(QWidget):
    def __init__(self, username=""):
        super().__init__(); self.setObjectName("contentPanel")
        self._username = username
        lay = QVBoxLayout(self); lay.setContentsMargins(24,20,24,20); lay.setSpacing(14)
        lay.addWidget(_lbl("Settings", obj="sectionTitle"))
        lay.addWidget(_lbl("System preferences and account management", obj="sectionSub"))

        # Account card
        ac = QWidget(); ac.setObjectName("card")
        al = QVBoxLayout(ac); al.setContentsMargins(18,14,18,14); al.setSpacing(8)
        al.addWidget(_lbl("ACCOUNT", style=f"color:{C['accent']};font-size:11px;font-weight:700;letter-spacing:1px;background:transparent;border:none;"))
        info = db_user_info(username)
        for k, v in [("Username", username), ("Full Name", info[0] if info else "—"),
                     ("Role",     (info[1].title() if info else "—"))]:
            rw = QHBoxLayout()
            rw.addWidget(_lbl(k, style=f"color:{C['text_muted']};font-size:13px;background:transparent;border:none;"))
            rw.addStretch()
            rw.addWidget(_lbl(v, style=f"color:{C['text_head']};font-size:13px;font-weight:600;background:transparent;border:none;"))
            al.addLayout(rw)
        # Divider
        div = QFrame(); div.setFrameShape(QFrame.Shape.HLine)
        div.setStyleSheet(f"background:{C['border']};max-height:1px;border:none;")
        al.addWidget(div)
        cpb = _btn("🔑  Change Password", "neutralBtn")
        cpb.clicked.connect(lambda: ChangePasswordDlg(self._username, self).exec())
        al.addWidget(cpb)
        lay.addWidget(ac)

        # System card
        sc = QWidget(); sc.setObjectName("card")
        sl = QVBoxLayout(sc); sl.setContentsMargins(18,14,18,14); sl.setSpacing(8)
        sl.addWidget(_lbl("SYSTEM", style=f"color:{C['accent']};font-size:11px;font-weight:700;letter-spacing:1px;background:transparent;border:none;"))
        for k, v in [
            ("Application", "Student Information System"),
            ("Database",    f"sis.db  ({os.path.abspath('sis.db')})"),
            ("Framework",   "PyQt6 + SQLite3 + Matplotlib + bcrypt"),
        ]:
            rw = QHBoxLayout()
            rw.addWidget(_lbl(k, style=f"color:{C['text_muted']};font-size:13px;background:transparent;border:none;"))
            rw.addSpacing(12)
            rw.addWidget(_lbl(v, style=f"color:{C['text_body']};font-size:13px;background:transparent;border:none;"))
            rw.addStretch()
            sl.addLayout(rw)
        lay.addWidget(sc)
        lay.addStretch()


# ══════════════════════════════════════════════
#  ARCHIVE REASON DIALOG
# ══════════════════════════════════════════════
class ArchiveReasonDlg(_BaseDlg):
    def __init__(self, sid, parent=None):
        super().__init__(parent)
        self.sid = sid; self.confirmed = False; self.reason = ""
        _qss = (
            f"QWidget#arcCard{{background:{C['bg_panel']};border-radius:12px;"
            f"border:1px solid {C['border']};}}"
            f"QLabel{{color:{C['text_muted']};background:transparent;border:none;"
            f"font-size:12px;}}"
            f"QLabel#arcTitle{{color:{C['text_head']};font-size:15px;font-weight:700;}}"
            f"QLineEdit{{background:{C['bg_input']};color:{C['text_head']};"
            f"border:1px solid {C['border']};border-radius:7px;padding:8px 11px;font-size:13px;}}"
            f"QLineEdit:focus{{border:1px solid {C['accent']};}}"
            f"QPushButton#neutralBtn{{background:{C['bg_card']};color:{C['text_body']};"
            f"border:1px solid {C['border']};border-radius:8px;padding:8px 18px;font-size:13px;}}"
            f"QPushButton#neutralBtn:hover{{background:{C['bg_hover']};color:{C['text_head']};"
            f"border-color:{C['accent']};}}"
            f"QPushButton#primaryBtn{{background:qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {C['accent']},stop:1 {C['accent2']});color:white;border:none;"
            f"border-radius:8px;padding:8px 18px;font-size:13px;font-weight:600;}}"
        )
        card = QWidget(); card.setObjectName("arcCard")
        card.setFixedSize(400, 220); card.setStyleSheet(_qss)
        lay = QVBoxLayout(card); lay.setContentsMargins(26,22,26,22); lay.setSpacing(0)
        t = QLabel(f"Archive Student {sid}"); t.setObjectName("arcTitle")
        lay.addWidget(t); lay.addSpacing(6)
        lay.addWidget(QLabel("Moving this student to the archive. You can restore them later."))
        lay.addSpacing(16)
        lay.addWidget(QLabel("REASON (optional)"))
        lay.addSpacing(4)
        self._reason = QLineEdit(); self._reason.setPlaceholderText("e.g. Transferred, LOA, Graduated…")
        lay.addWidget(self._reason); lay.addSpacing(18)
        br = QHBoxLayout(); br.setSpacing(8)
        cn = QPushButton("Cancel"); cn.setObjectName("neutralBtn"); cn.clicked.connect(self.reject)
        ok = QPushButton("📦  Archive"); ok.setObjectName("primaryBtn"); ok.clicked.connect(self._ok)
        br.addWidget(cn); br.addStretch(); br.addWidget(ok)
        lay.addLayout(br)
        out = QVBoxLayout(self); out.setContentsMargins(0,0,0,0); out.addWidget(card)

    def _ok(self):
        self.confirmed = True; self.reason = self._reason.text().strip(); self.accept()


# ══════════════════════════════════════════════
#  ARCHIVE PANEL
# ══════════════════════════════════════════════
ARC_HDR = ["Student ID","First Name","Last Name","Age","Gender","Course","Year","Status","Email","Archived On","Reason"]

class ArchivePanel(QWidget):
    def __init__(self):
        super().__init__(); self.setObjectName("contentPanel")
        self._sel_id = None; self._build(); self.load_table()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(24,20,24,20); lay.setSpacing(12)

        hv = QVBoxLayout(); hv.setSpacing(2)
        hv.addWidget(_lbl("Student Archive", obj="sectionTitle"))
        hv.addWidget(_lbl("Archived students — restore or permanently remove", obj="sectionSub"))
        lay.addLayout(hv)

        # Action bar
        ab = QHBoxLayout(); ab.setSpacing(8)
        self._search = QLineEdit(); self._search.setObjectName("searchBar")
        self._search.setPlaceholderText("🔍  Search archived records…"); self._search.setFixedHeight(34)
        self._search.textChanged.connect(self.load_table)
        self._rst_btn = _btn("♻️  Restore",          "successBtn"); self._rst_btn.setFixedHeight(34)
        self._prm_btn = _btn("🗑️  Delete Permanently","dangerBtn");  self._prm_btn.setFixedHeight(34)
        self._rst_btn.clicked.connect(self._restore)
        self._prm_btn.clicked.connect(self._perm_delete)
        self._count_lbl = _lbl("", style=f"color:{C['text_muted']};font-size:12px;background:transparent;border:none;")
        ab.addWidget(self._search); ab.addWidget(self._rst_btn); ab.addWidget(self._prm_btn)
        ab.addWidget(self._count_lbl)
        lay.addLayout(ab)

        # Table
        self._tbl = QTableWidget()
        self._tbl.setColumnCount(len(ARC_HDR))
        self._tbl.setHorizontalHeaderLabels(ARC_HDR)
        self._tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._tbl.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._tbl.setAlternatingRowColors(True)
        self._tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self._tbl.horizontalHeader().setStretchLastSection(True)
        self._tbl.verticalHeader().setVisible(False)
        self._tbl.setShowGrid(True)
        self._tbl.clicked.connect(self._row_sel)
        self._tbl.setColumnWidth(0,100); self._tbl.setColumnWidth(1,100)
        self._tbl.setColumnWidth(2,100); self._tbl.setColumnWidth(3,45)
        self._tbl.setColumnWidth(4,65);  self._tbl.setColumnWidth(5,65)
        self._tbl.setColumnWidth(6,45);  self._tbl.setColumnWidth(7,75)
        self._tbl.setColumnWidth(9,140); self._tbl.setColumnWidth(10,160)
        lay.addWidget(self._tbl)

        # Info card at bottom
        ic = QWidget(); ic.setObjectName("card")
        il = QHBoxLayout(ic); il.setContentsMargins(16,10,16,10); il.setSpacing(8)
        il.addWidget(_lbl("ℹ️", style="font-size:14px;background:transparent;border:none;"))
        il.addWidget(_lbl(
            "Archived students are hidden from all active records and reports. "
            "Restore to make them active again, or permanently delete to remove forever.",
            style=f"color:{C['text_muted']};font-size:12px;background:transparent;border:none;"
        ))
        lay.addWidget(ic)

    def load_table(self):
        s = self._search.text().strip() if hasattr(self, "_search") else ""
        rows = db_archived_students(s)
        self._tbl.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                it = QTableWidgetItem(str(val))
                it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if j == 7:
                    it.setForeground(QColor(STATUS_COL.get(str(val), C["text_muted"])))
                if j == 9:  # archived_at — dim color
                    it.setForeground(QColor(C["text_muted"]))
                if j == 10: # reason — italic-ish
                    it.setForeground(QColor(C["text_muted"]))
                self._tbl.setItem(i, j, it)
        self._count_lbl.setText(f"{len(rows)} archived record{'s' if len(rows)!=1 else ''}")
        self._sel_id = None

    def _row_sel(self, idx):
        self._sel_id = self._tbl.item(idx.row(), 0).text()

    def _restore(self):
        press_anim(self._rst_btn)
        if not self._sel_id:
            NotifyDlg("No Selection","Select a record to restore.","info",self).exec(); return
        dlg = ConfirmDlg("Restore Student",
            f"Restore student {self._sel_id} back to active records?", self)
        dlg.exec()
        if dlg.ok:
            db_restore_student(self._sel_id); self.load_table()
            NotifyDlg("Restored", f"Student {self._sel_id} is now active again.", "success", self).exec()

    def _perm_delete(self):
        press_anim(self._prm_btn)
        if not self._sel_id:
            NotifyDlg("No Selection","Select a record to permanently delete.","info",self).exec(); return
        dlg = ConfirmDlg("Permanent Delete",
            f"Permanently delete {self._sel_id}? This CANNOT be undone.", self)
        dlg.exec()
        if dlg.ok:
            db_delete_archived(self._sel_id); self.load_table()
            NotifyDlg("Deleted","Record permanently removed.","info",self).exec()

# ══════════════════════════════════════════════
#  MAIN WINDOW
# ══════════════════════════════════════════════
NAV_ITEMS = [
    ("🏠", "Dashboard", "dashboard"),
    ("👨‍🎓", "Students",  "students"),
    ("📦", "Archive",   "archive"),
    ("📅", "Calendar",  "calendar"),
    ("⚙️", "Settings",  "settings"),
]

class MainWindow(QMainWindow):
    def __init__(self, username=""):
        super().__init__()
        self._username = username
        self.setWindowTitle("Student Information System")
        self.setWindowIcon(QIcon(_logo_pixmap(64)))
        self.setMinimumSize(1100, 680)
        self.setStyleSheet(GLOBAL_QSS)

        cw = QWidget(); cw.setObjectName("centralWidget"); self.setCentralWidget(cw)
        root = QHBoxLayout(cw); root.setContentsMargins(0,0,0,0); root.setSpacing(0)
        root.addWidget(self._build_sidebar())
        root.addWidget(self._build_stack(), 1)
        self._switch("dashboard")

    # ── Sidebar ──────────────────────────────
    def _build_sidebar(self):
        sb = QWidget(); sb.setObjectName("sidebar"); sb.setFixedWidth(200)
        lay = QVBoxLayout(sb); lay.setContentsMargins(8,16,8,16); lay.setSpacing(2)

        # Logo image
        logo_lbl = QLabel()
        logo_lbl.setPixmap(_logo_pixmap(160))
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_lbl.setStyleSheet("background:transparent;border:none;")
        lay.addWidget(logo_lbl)
        lay.addSpacing(6)

        div = _lbl("MENU", style=f"color:{C['text_dim']};font-size:10px;font-weight:700;letter-spacing:1.5px;padding:0 4px;background:transparent;border:none;")
        lay.addWidget(div); lay.addSpacing(3)

        self._nav_btns = {}
        for ico, label, key in NAV_ITEMS:
            btn = QPushButton(f"   {ico}   {label}")
            btn.setObjectName("navBtn"); btn.setFixedHeight(38)
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.clicked.connect(lambda _, k=key: self._switch(k))
            self._nav_btns[key] = btn; lay.addWidget(btn)

        lay.addStretch()

        # User info box — simple fill, no border
        info = db_user_info(self._username)
        ub = QWidget()
        ub.setStyleSheet(f"background:{C['bg_card']};border-radius:7px;")
        ul = QVBoxLayout(ub); ul.setContentsMargins(10,8,10,8); ul.setSpacing(1)
        ul.addWidget(_lbl(info[0] if info else self._username,
                          style=f"color:{C['text_body']};font-size:12px;font-weight:600;background:transparent;border:none;"))
        ul.addWidget(_lbl((info[1].upper() if info else ""),
                          style=f"color:{C['text_dim']};font-size:10px;background:transparent;border:none;"))
        lay.addWidget(ub); lay.addSpacing(4)

        # Logout
        lo = QPushButton("   🚪   Logout")
        lo.setObjectName("navBtn"); lo.setFixedHeight(36)
        lo.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        lo.setStyleSheet(
            f"QPushButton{{color:{C['danger']};background:transparent;border:none;"
            f"border-radius:7px;padding:8px 12px;text-align:left;font-size:13px;}}"
            f"QPushButton:hover{{background:rgba(239,68,68,0.12);}}"
        )
        lo.clicked.connect(self._logout)
        lay.addWidget(lo)
        return sb

    def _build_stack(self):
        self._stack = QStackedWidget(); self._stack.setObjectName("contentPanel")
        self._panels = {
            "dashboard": DashboardPanel(),
            "students":  StudentsPanel(),
            "archive":   ArchivePanel(),
            "calendar":  CalendarPanel(),
            "settings":  SettingsPanel(self._username),
        }
        for p in self._panels.values(): self._stack.addWidget(p)
        return self._stack

    def _switch(self, key):
        for k, b in self._nav_btns.items():
            b.setProperty("active", k == key)
            b.style().unpolish(b); b.style().polish(b)
        p = self._panels[key]; self._stack.setCurrentWidget(p)
        if key == "dashboard": p.refresh()
        elif key == "students": p.load_table()
        elif key == "archive": p.load_table()
        fade_in(p, 240)

    def _logout(self):
        dlg = ConfirmDlg("Logout", "Sign out of the system?", self)
        dlg.exec()
        if dlg.ok:
            self.hide()
            QTimer.singleShot(80, _deferred_login)

# ══════════════════════════════════════════════
#  LOGIN WINDOW
# ══════════════════════════════════════════════
class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SIS — Sign In")
        self.setWindowIcon(QIcon(_logo_pixmap(64)))
        self.resize(880, 580); self.setMinimumSize(780, 520)
        self.setStyleSheet(LOGIN_QSS)
        self._build()

    def _build(self):
        cw = QWidget(); self.setCentralWidget(cw)
        root = QHBoxLayout(cw); root.setContentsMargins(0,0,0,0); root.setSpacing(0)

        # ── Left branding panel ─────────────────
        lp = QWidget(); lp.setObjectName("loginLeft")
        ll = QVBoxLayout(lp); ll.setContentsMargins(44,44,44,44); ll.setSpacing(10)
        ll.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        login_logo = QLabel()
        login_logo.setPixmap(_logo_pixmap(260))
        login_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        login_logo.setStyleSheet("background:transparent;border:none;")
        ll.addWidget(login_logo, alignment=Qt.AlignmentFlag.AlignCenter)
        ll.addSpacing(28)

        sep = QFrame(); sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background:{C['border']};max-height:1px;border:none;")
        ll.addWidget(sep); ll.addSpacing(20)

        for ico, txt in [("📊","Real-time Analytics"),("👨‍🎓","Student Management"),("📅","Academic Calendar")]:
            rw = QHBoxLayout()
            rw.addStretch()
            rw.addWidget(_lbl(ico, style="font-size:16px;background:transparent;border:none;"))
            rw.addSpacing(8)
            rw.addWidget(_lbl(txt, style=f"color:{C['text_body']};font-size:13px;font-weight:500;background:transparent;border:none;"))
            rw.addStretch()
            ll.addLayout(rw)

        ll.addStretch()
        ll.addWidget(_lbl("Vincent Baculo & Reyniel Calape",
            style=f"color:{C['text_dim']};font-size:11px;background:transparent;border:none;"),
            alignment=Qt.AlignmentFlag.AlignCenter)
        root.addWidget(lp, 1)

        # ── Right login panel ───────────────────
        rp = QWidget(); rp.setObjectName("loginRight")
        rl = QVBoxLayout(rp); rl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._card = QWidget(); self._card.setObjectName("loginCard")
        self._card.setFixedSize(390, 450)
        cl = QVBoxLayout(self._card); cl.setContentsMargins(34,28,34,28); cl.setSpacing(0)

        cl.addWidget(_lbl("Welcome back", obj="loginTitle"))
        cl.addSpacing(3)
        cl.addWidget(_lbl("Sign in to continue", obj="loginHint"))
        cl.addSpacing(24)

        cl.addWidget(_lbl("USERNAME", obj="fieldLabel")); cl.addSpacing(4)
        self._u = QLineEdit()
        self._u.setPlaceholderText("Enter username")
        self._u.setFixedHeight(46)
        cl.addWidget(self._u); cl.addSpacing(14)

        cl.addWidget(_lbl("PASSWORD", obj="fieldLabel")); cl.addSpacing(4)
        # Container holds the input + the toggle button overlaid on the right
        pw_wrap = QWidget(); pw_wrap.setFixedHeight(46)
        pw_wrap.setStyleSheet("background:transparent;border:none;")
        pw_lay = QHBoxLayout(pw_wrap); pw_lay.setContentsMargins(0,0,0,0); pw_lay.setSpacing(0)
        self._p = QLineEdit()
        self._p.setPlaceholderText("Enter password")
        self._p.setEchoMode(QLineEdit.EchoMode.Password)
        self._p.setFixedHeight(46)
        # Same full-round style as username — no pill splitting
        self._p.setStyleSheet(
            f"QLineEdit{{background:#E8EDF8;color:#1A2236;"
            f"border:1.5px solid #B8C4D8;border-radius:10px;"
            f"padding:11px 48px 11px 14px;font-size:14px;}}"
            f"QLineEdit:focus{{border:1.5px solid {C['accent']};background:#F0F4FF;}}"
            f"QLineEdit[error='true']{{border:1.5px solid {C['danger']};background:#FEE8E8;}}"
        )
        self._p.returnPressed.connect(self._login)
        pw_lay.addWidget(self._p)
        # Toggle button sits on top of the right edge of the input
        self._tog = QPushButton("👁"); self._tog.setObjectName("toggleBtn")
        self._tog.setParent(pw_wrap)
        self._tog.setFixedSize(40, 36)
        self._tog.setStyleSheet(
            f"QPushButton{{background:transparent;color:#5A6E8A;"
            f"border:none;font-size:15px;border-radius:7px;}}"
            f"QPushButton:hover{{color:{C['accent']};background:rgba(79,110,247,0.08);}}"
        )
        self._tog.clicked.connect(self._toggle_pw)
        # Position it after layout is done via a deferred call
        def _place_toggle():
            self._tog.move(pw_wrap.width() - 44, (pw_wrap.height() - 36) // 2)
        QTimer.singleShot(0, _place_toggle)
        cl.addWidget(pw_wrap); cl.addSpacing(8)

        self._err = _lbl("", obj="errorLbl")
        self._err.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(self._err); cl.addSpacing(16)

        self._login_btn = QPushButton("Sign In  →")
        self._login_btn.setObjectName("loginBtn")
        self._login_btn.setFixedHeight(46)
        self._login_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._login_btn.clicked.connect(self._login)
        cl.addWidget(self._login_btn); cl.addStretch()

        cl.addWidget(_lbl("Student Information System",
            style=f"color:{C['text_dim']};font-size:11px;background:transparent;border:none;"),
            alignment=Qt.AlignmentFlag.AlignCenter)

        rl.addWidget(self._card)
        root.addWidget(rp, 1)

    def showEvent(self, e):
        super().showEvent(e)
        QTimer.singleShot(30, lambda: fade_in(self._card, 500))

    def _toggle_pw(self):
        if self._p.echoMode() == QLineEdit.EchoMode.Password:
            self._p.setEchoMode(QLineEdit.EchoMode.Normal); self._tog.setText("🔒")
        else:
            self._p.setEchoMode(QLineEdit.EchoMode.Password); self._tog.setText("👁")

    def _login(self):
        press_anim(self._login_btn)
        u = self._u.text().strip(); p = self._p.text()
        if not u: flash_err(self._u)
        if not p: flash_err(self._p)
        if not u or not p:
            self._err.setText("⚠  Please fill in all fields."); return
        if db_verify(u, p):
            self._err.setText("")
            self._login_btn.setEnabled(False)
            self._do_transition(u)
        else:
            flash_err(self._u); flash_err(self._p)
            self._err.setText("✕  Invalid username or password.")
            self._shake()

    def _shake(self):
        orig = self._card.pos()
        a = QPropertyAnimation(self._card, b"pos")
        a.setDuration(300)
        for t, dx in [(0,0),(0.15,-10),(0.35,10),(0.55,-8),(0.75,8),(0.9,-4),(1,0)]:
            a.setKeyValueAt(t, QPoint(orig.x()+dx, orig.y()))
        self._shake_a = a
        a.start(QAbstractAnimation.DeletionPolicy.DeleteWhenStopped)

    def _do_transition(self, username):
        eff = QGraphicsOpacityEffect(self); self.setGraphicsEffect(eff)
        a = QPropertyAnimation(eff, b"opacity")
        a.setDuration(280); a.setStartValue(1.0); a.setEndValue(0.0)
        a.setEasingCurve(QEasingCurve.Type.OutCubic)
        def _done():
            mw = MainWindow(username)
            mw.showMaximized()
            self.close()
        a.finished.connect(_done)
        self._out_anim = a
        a.start(QAbstractAnimation.DeletionPolicy.DeleteWhenStopped)

# ══════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════
_login_win = None

def _deferred_login():
    global _login_win
    _login_win = LoginWindow()
    scr = QApplication.primaryScreen().availableGeometry()
    _login_win.move((scr.width()-_login_win.width())//2,
                    (scr.height()-_login_win.height())//2)
    _login_win.show()

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Student Information System")
    app.setStyle("Fusion")
    p = QPalette()
    p.setColor(QPalette.ColorRole.Window,         QColor(C["bg_base"]))
    p.setColor(QPalette.ColorRole.WindowText,     QColor(C["text_head"]))
    p.setColor(QPalette.ColorRole.Base,           QColor(C["bg_panel"]))
    p.setColor(QPalette.ColorRole.AlternateBase,  QColor(C["bg_card"]))
    p.setColor(QPalette.ColorRole.Text,           QColor(C["text_body"]))
    p.setColor(QPalette.ColorRole.Button,         QColor(C["bg_card"]))
    p.setColor(QPalette.ColorRole.ButtonText,     QColor(C["text_body"]))
    p.setColor(QPalette.ColorRole.Highlight,      QColor(C["accent"]))
    p.setColor(QPalette.ColorRole.HighlightedText,QColor("#FFFFFF"))
    app.setPalette(p)

    init_db()
    _deferred_login()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()