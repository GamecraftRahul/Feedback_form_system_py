"""
Feedback Form Management System
Single-file Python app using ttkbootstrap (modern ttk theme) + tkinter + mysql-connector

Requirements:
  pip install mysql-connector-python ttkbootstrap

Usage:
 - Update DB_CONFIG with your MySQL credentials.
 - This UI includes: simple Login (admin/respondent selection), Form list, Fill form, Create form (admin), View reports (admin).

Note: This is a demonstration app. For production, harden auth, use parameterized queries carefully, and validate inputs.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import ttkbootstrap as tb
from ttkbootstrap.constants import *
import mysql.connector
from mysql.connector import Error
from datetime import datetime
import json

# ---------------------- DATABASE CONFIG ----------------------
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',       # change to your mysql user
    'password': 'RAHUL123',       # change to your mysql password
    'database': 'feedback_system'  # DB created earlier
}

# ---------------------- DB HELPERS ----------------------

def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        messagebox.showerror('DB Error', f'Could not connect to database:\n{e}')
        return None


def fetchall(query, params=None):
    conn = get_db_connection()
    if not conn:
        return []
    cur = conn.cursor(dictionary=True)
    cur.execute(query, params or ())
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def execute(query, params=None, commit=True):
    conn = get_db_connection()
    if not conn:
        return None
    cur = conn.cursor()
    cur.execute(query, params or ())
    last_id = cur.lastrowid
    if commit:
        conn.commit()
    cur.close()
    conn.close()
    return last_id


# ---------------------- GUI APP ----------------------
class FeedbackApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Feedback Form Management System')
        self.style = tb.Style('litera')
        self.root.geometry('900x600')

        self.current_user = None
        self.current_role = None  # 'admin' or 'respondent'

        self.create_login_screen()

    # ------------------ Login Screen ------------------
    def create_login_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

        frame = tb.Frame(self.root, padding=20)
        frame.pack(expand=True, fill=BOTH)

        tb.Label(frame, text='Feedback Form Management', font=('Inter', 20, 'bold')).pack(pady=(0,10))
        tb.Label(frame, text='Choose role to continue', font=('Inter', 12)).pack(pady=(0,10))

        btn_frame = tb.Frame(frame)
        btn_frame.pack(pady=10)

        tb.Button(btn_frame, text='Admin (create forms & view reports)', width=30,
                  command=lambda: self.show_login_dialog('admin')).grid(row=0, column=0, padx=8, pady=8)
        tb.Button(btn_frame, text='Respondent (fill forms)', width=30,
                  command=lambda: self.show_login_dialog('respondent')).grid(row=0, column=1, padx=8, pady=8)

        tb.Separator(frame).pack(fill=X, pady=12)
        tb.Label(frame, text='Instructions', font=('Inter', 11, 'bold')).pack()
        instr = (
            '• Admin can create new feedback forms and questions, and view aggregated reports.\n'
            '• Respondent can select any active form and submit feedback.\n'
            '• Make sure the MySQL server is running and DB `feedback_system` exists.\n'
        )
        tb.Label(frame, text=instr, justify=LEFT).pack(pady=8)

    def show_login_dialog(self, role):
        self.current_role = role
        name = simpledialog.askstring('Enter name', 'Please enter your full name:', parent=self.root)
        if not name:
            return
        email = simpledialog.askstring('Enter email', 'Enter email (optional):', parent=self.root)

        # Insert or find user
        try:
            conn = get_db_connection()
            if not conn:
                return
            cur = conn.cursor()
            # check
            cur.execute('SELECT user_id FROM users WHERE email=%s', (email,)) if email else cur.execute('SELECT user_id FROM users WHERE full_name=%s', (name,))
            row = cur.fetchone()
            if row and row[0]:
                user_id = row[0]
            else:
                cur.execute('INSERT INTO users (full_name, email, role, created_at) VALUES (%s, %s, %s, %s)',
                            (name, email or None, role, datetime.now()))
                conn.commit()
                user_id = cur.lastrowid
            cur.close()
            conn.close()
            self.current_user = {'user_id': user_id, 'full_name': name, 'email': email, 'role': role}
            self.create_main_screen()
        except Error as e:
            messagebox.showerror('DB Error', str(e))

    # ------------------ Main Screen ------------------
    def create_main_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

        container = tb.Frame(self.root)
        container.pack(fill=BOTH, expand=True)

        # Top toolbar
        toolbar = tb.Frame(container)
        toolbar.pack(fill=X, padx=8, pady=8)

        tb.Label(toolbar, text=f"Hello, {self.current_user['full_name']} ({self.current_role})", font=('Inter', 11)).pack(side=LEFT)
        tb.Button(toolbar, text='Logout', command=self.logout).pack(side=RIGHT)

        if self.current_role == 'admin':
            tb.Button(toolbar, text='Create New Form', bootstyle='success', command=self.open_create_form).pack(side=RIGHT, padx=6)
            tb.Button(toolbar, text='View Reports', command=self.open_reports).pack(side=RIGHT, padx=6)

        # Left: forms list
        body = tb.Frame(container)
        body.pack(fill=BOTH, expand=True, padx=10, pady=6)

        left = tb.Frame(body, width=280)
        left.pack(side=LEFT, fill=Y)

        tb.Label(left, text='Available Forms', font=('Inter', 13, 'bold')).pack(anchor=W, padx=6, pady=(4,8))
        self.forms_list = tk.Listbox(left, width=40, height=25)
        self.forms_list.pack(padx=6, pady=6)
        self.forms_list.bind('<<ListboxSelect>>', self.on_form_select)

        # Right: form detail / fill
        self.right = tb.Frame(body)
        self.right.pack(side=LEFT, fill=BOTH, expand=True, padx=12)

        self.form_title_lbl = tb.Label(self.right, text='Select a form to view details', font=('Inter', 16, 'bold'))
        self.form_title_lbl.pack(anchor=W)

        self.form_desc = tb.Label(self.right, text='', wraplength=520, justify=LEFT)
        self.form_desc.pack(anchor=W, pady=(4,12))

        self.questions_frame = tb.Frame(self.right)
        self.questions_frame.pack(fill=BOTH, expand=True)

        self.load_forms()

    def logout(self):
        self.current_user = None
        self.current_role = None
        self.create_login_screen()

    # ------------------ Load Forms ------------------
    def load_forms(self):
        self.forms_list.delete(0, tk.END)
        rows = fetchall('SELECT form_id, title, description, is_active, created_at FROM forms ORDER BY created_at DESC')
        self.forms = rows
        for r in rows:
            status = '' if r['is_active'] else ' (inactive)'
            label = f"{r['title']}{status}"
            self.forms_list.insert(tk.END, label)

    def on_form_select(self, evt):
        sel = self.forms_list.curselection()
        if not sel:
            return
        idx = sel[0]
        form = self.forms[idx]
        self.current_form = form
        self.show_form_detail(form['form_id'])

    def show_form_detail(self, form_id):
        # fetch form
        rows = fetchall('SELECT * FROM forms WHERE form_id=%s', (form_id,))
        if not rows:
            messagebox.showerror('Error', 'Form not found')
            return
        form = rows[0]
        self.form_title_lbl.config(text=form['title'])
        self.form_desc.config(text=form['description'] or '')

        # clear questions frame
        for w in self.questions_frame.winfo_children():
            w.destroy()

        qs = fetchall('SELECT * FROM questions WHERE form_id=%s ORDER BY seq ASC', (form_id,))
        if not qs:
            tb.Label(self.questions_frame, text='No questions for this form yet.').pack()
            return

        self.answer_widgets = []
        for q in qs:
            qframe = tb.Frame(self.questions_frame)
            qframe.pack(fill=X, pady=6)
            lbl = tb.Label(qframe, text=f"Q{q['seq']}. {q['question_text']}", font=('Inter', 10, 'bold'))
            lbl.pack(anchor=W)

            if q['q_type'] == 'text':
                txt = tk.Text(qframe, height=3, width=60)
                txt.pack(anchor=W, pady=4)
                self.answer_widgets.append(('text', q['question_id'], txt))
            elif q['q_type'] == 'rating':
                # show 1-5 radio buttons
                var = tk.IntVar(value=5)
                rbframe = tb.Frame(qframe)
                rbframe.pack(anchor=W, pady=4)
                for val in range(1, 6):
                    tb.Radiobutton(rbframe, text=str(val), variable=var, value=val).pack(side=LEFT, padx=4)
                self.answer_widgets.append(('rating', q['question_id'], var))
            elif q['q_type'] == 'choice':
                choices = (q['choices'] or '')
                choices_list = [c.strip() for c in choices.split(',') if c.strip()]
                var = tk.StringVar(value=choices_list[0] if choices_list else '')
                cmb = ttk.Combobox(qframe, values=choices_list, textvariable=var, state='readonly')
                cmb.pack(anchor=W, pady=4)
                self.answer_widgets.append(('choice', q['question_id'], var))

        btn_text = 'Submit Response' if self.current_role == 'respondent' else 'View Responses'
        action_btn = tb.Button(self.questions_frame, text=btn_text, bootstyle='primary', command=self.on_action_for_form)
        action_btn.pack(pady=8)

    def on_action_for_form(self):
        if self.current_role == 'respondent':
            self.submit_response()
        else:
            self.open_responses_for_form(self.current_form['form_id'])

    # ------------------ Submit Response ------------------
    def submit_response(self):
        if not messagebox.askyesno('Confirm', 'Submit your responses?'):
            return
        # create response
        res_id = execute('INSERT INTO responses (form_id, user_id, submitted_at) VALUES (%s, %s, %s)',
                         (self.current_form['form_id'], self.current_user['user_id'], datetime.now()))
        if not res_id:
            messagebox.showerror('Error', 'Could not create response')
            return
        # insert answers
        for typ, qid, widget in self.answer_widgets:
            if typ == 'text':
                val = widget.get('1.0', tk.END).strip()
                execute('INSERT INTO answers (response_id, question_id, answer_text, created_at) VALUES (%s, %s, %s, %s)',
                        (res_id, qid, val, datetime.now()))
            elif typ == 'rating':
                val = widget.get()
                execute('INSERT INTO answers (response_id, question_id, rating_value, created_at) VALUES (%s, %s, %s, %s)',
                        (res_id, qid, val, datetime.now()))
            elif typ == 'choice':
                val = widget.get()
                execute('INSERT INTO answers (response_id, question_id, answer_text, created_at) VALUES (%s, %s, %s, %s)',
                        (res_id, qid, val, datetime.now()))
        messagebox.showinfo('Thanks', 'Your feedback has been submitted!')

    # ------------------ Admin: Create Form ------------------
    def open_create_form(self):
        dlg = CreateFormDialog(self.root)
        self.root.wait_window(dlg.top)
        if dlg.result:
            form_info, questions = dlg.result
            # insert form
            form_id = execute('INSERT INTO forms (title, description, is_active, created_at) VALUES (%s, %s, %s, %s)',
                              (form_info['title'], form_info['description'], 1 if form_info.get('is_active', True) else 0, datetime.now()))
            # insert questions
            seq = 1
            for q in questions:
                execute('INSERT INTO questions (form_id, question_text, q_type, choices, seq) VALUES (%s, %s, %s, %s, %s)',
                        (form_id, q['text'], q['type'], q.get('choices'), seq))
                seq += 1
            messagebox.showinfo('Saved', 'Form created successfully')
            self.load_forms()

    # ------------------ Admin: Reports ------------------
    def open_reports(self):
        ReportsWindow(self.root)

    def open_responses_for_form(self, form_id):
        ResponsesWindow(self.root, form_id)


# ------------------ Create Form Dialog ------------------
class CreateFormDialog:
    def __init__(self, parent):
        self.top = tb.Toplevel(parent)
        self.top.title('Create New Form')
        self.top.geometry('700x600')

        self.result = None

        frm = tb.Frame(self.top, padding=10)
        frm.pack(fill=BOTH, expand=True)

        tb.Label(frm, text='Form Title', font=('Inter', 11)).pack(anchor=W)
        self.title_entry = tb.Entry(frm, width=80)
        self.title_entry.pack(pady=4)

        tb.Label(frm, text='Description', font=('Inter', 11)).pack(anchor=W)
        self.desc_txt = tk.Text(frm, height=4, width=80)
        self.desc_txt.pack(pady=4)

        tb.Separator(frm).pack(fill=X, pady=8)
        tb.Label(frm, text='Questions', font=('Inter', 12, 'bold')).pack(anchor=W)

        self.questions_box = tb.Frame(frm)
        self.questions_box.pack(fill=BOTH, expand=True, pady=6)

        self.questions = []
        self.render_questions()

        btns = tb.Frame(frm)
        btns.pack(fill=X, pady=8)
        tb.Button(btns, text='Add Question', command=self.add_question).pack(side=LEFT, padx=6)
        tb.Button(btns, text='Save Form', bootstyle='success', command=self.on_save).pack(side=RIGHT, padx=6)
        tb.Button(btns, text='Cancel', command=self.top.destroy).pack(side=RIGHT)

    def render_questions(self):
        for w in self.questions_box.winfo_children():
            w.destroy()
        for i, q in enumerate(self.questions):
            qf = tb.Frame(self.questions_box, padding=6, relief='ridge')
            qf.pack(fill=X, pady=6)
            tb.Label(qf, text=f'Question {i+1}', font=('Inter', 10, 'bold')).pack(anchor=W)
            tb.Label(qf, text='Text').pack(anchor=W)
            ent = tb.Entry(qf, width=80)
            ent.insert(0, q.get('text',''))
            ent.pack()
            tb.Label(qf, text='Type').pack(anchor=W)
            cmb = ttk.Combobox(qf, values=['text','rating','choice'], state='readonly')
            cmb.set(q.get('type','text'))
            cmb.pack()
            tb.Label(qf, text='Choices (comma separated) - only for choice type').pack(anchor=W)
            ch = tb.Entry(qf, width=80)
            ch.insert(0, q.get('choices','') or '')
            ch.pack()
            # store widget refs
            q['widgets'] = (ent, cmb, ch)
            tb.Button(qf, text='Remove', bootstyle='danger', command=lambda idx=i: self.remove_question(idx)).pack(anchor=E, pady=6)

    def add_question(self):
        self.questions.append({'text':'', 'type':'text', 'choices':''})
        self.render_questions()

    def remove_question(self, idx):
        self.questions.pop(idx)
        self.render_questions()

    def on_save(self):
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showerror('Error', 'Title is required')
            return
        desc = self.desc_txt.get('1.0', tk.END).strip()
        qlist = []
        for q in self.questions:
            ent, cmb, ch = q['widgets']
            text = ent.get().strip()
            qtype = cmb.get()
            choices = ch.get().strip()
            if not text:
                messagebox.showerror('Error', 'Each question must have text')
                return
            qlist.append({'text': text, 'type': qtype, 'choices': choices})
        self.result = ({'title': title, 'description': desc}, qlist)
        self.top.destroy()


# ------------------ Reports Window ------------------
class ReportsWindow:
    def __init__(self, parent):
        self.top = tb.Toplevel(parent)
        self.top.title('Reports')
        self.top.geometry('900x600')

        frm = tb.Frame(self.top, padding=10)
        frm.pack(fill=BOTH, expand=True)

        left = tb.Frame(frm, width=260)
        left.pack(side=LEFT, fill=Y)
        tb.Label(left, text='Forms', font=('Inter', 12, 'bold')).pack(anchor=W)
        self.lb = tk.Listbox(left, width=40, height=30)
        self.lb.pack(padx=6, pady=6)
        self.lb.bind('<<ListboxSelect>>', self.on_select)

        right = tb.Frame(frm)
        right.pack(side=LEFT, fill=BOTH, expand=True, padx=12)
        self.result_area = tk.Text(right, state='normal')
        self.result_area.pack(fill=BOTH, expand=True)

        self.load_forms()

    def load_forms(self):
        rows = fetchall('SELECT form_id, title FROM forms ORDER BY created_at DESC')
        self.forms = rows
        for r in rows:
            self.lb.insert(tk.END, r['title'])

    def on_select(self, evt):
        sel = self.lb.curselection()
        if not sel:
            return
        idx = sel[0]
        form = self.forms[idx]
        self.generate_report(form['form_id'])

    def generate_report(self, form_id):
        self.result_area.config(state='normal')
        self.result_area.delete('1.0', tk.END)
        # avg rating per question
        qs = fetchall('SELECT question_id, question_text, q_type FROM questions WHERE form_id=%s ORDER BY seq', (form_id,))
        for q in qs:
            if q['q_type'] == 'rating':
                row = fetchall('SELECT AVG(rating_value) as avgv, COUNT(*) as cnt FROM answers a JOIN responses r ON a.response_id=r.response_id WHERE a.question_id=%s AND r.form_id=%s', (q['question_id'], form_id))
                avgv = row[0]['avgv'] if row and row[0]['avgv'] is not None else 'No responses'
                self.result_area.insert(tk.END, f"{q['question_text']}\n  Average rating: {avgv}\n\n")
            elif q['q_type'] == 'text':
                rows = fetchall('SELECT a.answer_text, r.submitted_at, u.full_name FROM answers a JOIN responses r ON a.response_id=r.response_id LEFT JOIN users u ON r.user_id=u.user_id WHERE a.question_id=%s AND r.form_id=%s ORDER BY r.submitted_at DESC', (q['question_id'], form_id))
                self.result_area.insert(tk.END, f"{q['question_text']}\n")
                if not rows:
                    self.result_area.insert(tk.END, '  No text responses\n\n')
                else:
                    for r in rows:
                        who = r['full_name'] or 'Anonymous'
                        when = r['submitted_at']
                        txt = (r['answer_text'] or '').strip()
                        self.result_area.insert(tk.END, f"  - {who} ({when}): {txt}\n")
                    self.result_area.insert(tk.END, '\n')
            elif q['q_type'] == 'choice':
                rows = fetchall('SELECT a.answer_text, COUNT(*) as cnt FROM answers a JOIN responses r ON a.response_id=r.response_id WHERE a.question_id=%s AND r.form_id=%s GROUP BY a.answer_text', (q['question_id'], form_id))
                self.result_area.insert(tk.END, f"{q['question_text']}\n")
                if not rows:
                    self.result_area.insert(tk.END, '  No responses\n\n')
                else:
                    for r in rows:
                        self.result_area.insert(tk.END, f"  - {r['answer_text']}: {r['cnt']}\n")
                    self.result_area.insert(tk.END, '\n')
        self.result_area.config(state='disabled')


# ------------------ Responses Window ------------------
class ResponsesWindow:
    def __init__(self, parent, form_id):
        self.top = tb.Toplevel(parent)
        self.top.title('Responses')
        self.top.geometry('800x600')

        frm = tb.Frame(self.top, padding=10)
        frm.pack(fill=BOTH, expand=True)

        self.form_id = form_id
        rows = fetchall('SELECT title FROM forms WHERE form_id=%s', (form_id,))
        title = rows[0]['title'] if rows else 'Responses'
        tb.Label(frm, text=f'Responses for: {title}', font=('Inter', 13, 'bold')).pack(anchor=W)

        self.tree = ttk.Treeview(frm, columns=('resp_id', 'user', 'submitted'), show='headings')
        self.tree.heading('resp_id', text='ID')
        self.tree.heading('user', text='User')
        self.tree.heading('submitted', text='Submitted At')
        self.tree.pack(fill=BOTH, expand=True, pady=6)
        self.tree.bind('<Double-1>', self.on_open_response)

        self.load_responses()

    def load_responses(self):
        rows = fetchall('SELECT r.response_id, u.full_name, r.submitted_at FROM responses r LEFT JOIN users u ON r.user_id=u.user_id WHERE r.form_id=%s ORDER BY r.submitted_at DESC', (self.form_id,))
        for r in rows:
            self.tree.insert('', tk.END, values=(r['response_id'], r['full_name'] or 'Anonymous', r['submitted_at']))

    def on_open_response(self, evt):
        sel = self.tree.selection()
        if not sel:
            return
        item = sel[0]
        vals = self.tree.item(item, 'values')
        response_id = vals[0]
        # show answers
        rows = fetchall('SELECT q.question_text, q.q_type, a.answer_text, a.rating_value FROM answers a JOIN questions q ON a.question_id=q.question_id WHERE a.response_id=%s ORDER BY q.seq', (response_id,))
        s = ''
        for r in rows:
            if r['q_type'] == 'rating':
                s += f"{r['question_text']}\n  Rating: {r['rating_value']}\n\n"
            else:
                s += f"{r['question_text']}\n  {r['answer_text']}\n\n"
        messagebox.showinfo('Response Detail', s)


# ------------------ App Entry ------------------

def ensure_tables_exist():
    # Optionally create tables if not present (helpful for first-run). Uses same schema as earlier SQL.
    queries = [
        "CREATE TABLE IF NOT EXISTS users (user_id INT AUTO_INCREMENT PRIMARY KEY, full_name VARCHAR(120) NOT NULL, email VARCHAR(150) UNIQUE, phone VARCHAR(30), role ENUM('respondent','admin') DEFAULT 'respondent', created_at DATETIME DEFAULT CURRENT_TIMESTAMP)",
        "CREATE TABLE IF NOT EXISTS forms (form_id INT AUTO_INCREMENT PRIMARY KEY, title VARCHAR(200) NOT NULL, description TEXT, is_active TINYINT(1) DEFAULT 1, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)",
        "CREATE TABLE IF NOT EXISTS questions (question_id INT AUTO_INCREMENT PRIMARY KEY, form_id INT NOT NULL, question_text TEXT NOT NULL, q_type ENUM('text','rating','choice') NOT NULL DEFAULT 'text', choices TEXT DEFAULT NULL, seq INT DEFAULT 0, FOREIGN KEY (form_id) REFERENCES forms(form_id) ON DELETE CASCADE)",
        "CREATE TABLE IF NOT EXISTS responses (response_id INT AUTO_INCREMENT PRIMARY KEY, form_id INT NOT NULL, user_id INT DEFAULT NULL, submitted_at DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (form_id) REFERENCES forms(form_id) ON DELETE CASCADE, FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL)",
        "CREATE TABLE IF NOT EXISTS answers (answer_id INT AUTO_INCREMENT PRIMARY KEY, response_id INT NOT NULL, question_id INT NOT NULL, answer_text TEXT, rating_value INT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY (response_id) REFERENCES responses(response_id) ON DELETE CASCADE, FOREIGN KEY (question_id) REFERENCES questions(question_id) ON DELETE CASCADE)"
    ]
    conn = get_db_connection()
    if not conn:
        return
    cur = conn.cursor()
    for q in queries:
        cur.execute(q)
    conn.commit()
    cur.close()
    conn.close()


if __name__ == '__main__':
    root = tb.Window(themename='litera')
    ensure_tables_exist()
    app = FeedbackApp(root)
    root.mainloop()
