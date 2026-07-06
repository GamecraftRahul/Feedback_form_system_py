# 📝 Feedback Form Management System (Python)

A **Feedback Form Management System** developed using **Python**, **Tkinter**, **ttkbootstrap**, and **MySQL**. The application enables administrators to create customizable feedback forms, while respondents can securely submit feedback. It also provides reporting features to analyze responses, making it an excellent project for learning database-driven GUI applications.

---

## 📌 Features

- 👨‍💼 Admin & Respondent Login
- 📝 Create Custom Feedback Forms
- ❓ Add Multiple Questions
- 📋 View Available Feedback Forms
- ✍️ Submit Feedback Responses
- 📊 View Feedback Reports
- 🗄️ MySQL Database Integration
- 🎨 Modern GUI using ttkbootstrap
- 💾 Secure Data Storage
- 📈 Response Analysis Dashboard

---

## 🛠️ Technologies Used

- Python 3.x
- Tkinter
- ttkbootstrap
- MySQL
- mysql-connector-python
- JSON

---

## 📂 Project Structure

```text
Feedback_form_system_py/
│
├── Feedback Form System/
│   ├── feedback_form_system.py
│   ├── feed_form_sys.sql
│
├── README.md
└── .gitignore
```

---

## 📸 Application Modules

### 🔐 Login Module

- Admin Login
- Respondent Login
- Role-Based Access

---

### 👨‍💼 Admin Panel

- Create New Feedback Forms
- Add Multiple Questions
- Manage Existing Forms
- View Submitted Responses
- Generate Feedback Reports

---

### 👤 Respondent Panel

- View Active Feedback Forms
- Answer Questions
- Submit Feedback
- Store Responses in Database

---

### 📊 Reports Module

- Display Submitted Feedback
- Analyze Responses
- Review Overall Feedback Data

---

## ⚙️ Requirements

Install the required Python packages before running the project.

```bash
pip install mysql-connector-python ttkbootstrap
```

---

## 🗃️ Database Setup

### Step 1

Create a MySQL database.

```sql
CREATE DATABASE feedback_system;
```

### Step 2

Import the SQL file.

```
feed_form_sys.sql
```

### Step 3

Update the database configuration inside the Python file.

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "YOUR_PASSWORD",
    "database": "feedback_system"
}
```

---

## ▶️ How to Run

Clone the repository.

```bash
git clone https://github.com/your-username/Feedback_form_system_py.git
```

Navigate to the project directory.

```bash
cd Feedback_form_system_py
```

Run the application.

```bash
python "Feedback Form System/feedback_form_system.py"
```

---

## 💻 User Roles

### 👨‍💼 Admin

- Create Feedback Forms
- Add Questions
- View Reports
- Analyze Responses

### 👤 Respondent

- Login
- Select Feedback Form
- Submit Responses

---

## 🔒 Security Features

- Role-Based Login
- Input Validation
- Database Error Handling
- Secure Database Connectivity

---

## 📚 Learning Objectives

This project demonstrates:

- Python GUI Development
- Tkinter & ttkbootstrap
- Modern Desktop UI Design
- MySQL Database Connectivity
- CRUD Operations
- Role-Based Access Control
- Dynamic Form Generation
- JSON Data Handling
- Report Generation
- Exception Handling

---

## 🚀 Future Improvements

- Password Authentication
- Email Verification
- OTP Login
- Feedback Export to PDF
- Feedback Export to Excel
- Charts & Analytics Dashboard
- Search & Filter Feedback
- Anonymous Feedback Option
- Multi-Admin Support
- Cloud Database Integration

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository

2. Create a feature branch.

```bash
git checkout -b feature-name
```

3. Commit your changes.

```bash
git commit -m "Added new feature"
```

4. Push to GitHub.

```bash
git push origin feature-name
```

5. Open a Pull Request.

---

## 📄 License

This project is intended for educational and learning purposes. Feel free to use, modify, and enhance it.

---

## ⭐ Support

If you found this project useful, consider giving it a **Star ⭐** on GitHub.

---

## 👨‍💻 Author

**Rahul Kulkarni**

GitHub: https://github.com/your-github-username
