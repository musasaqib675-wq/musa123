# StudentHub — Student Management System

A Flask-based student management web application with an SQLite database.

## Features
- Dashboard with student, attendance, and grade statistics
- Add, view, search, edit, and delete student records
- Daily attendance (Present, Absent, Late)
- Add and delete course grade records
- Persistent SQLite database
- Responsive dashboard interface

## Requirements
- Python 3.10 or newer
- PyCharm
- Internet connection for the optional Google Font used in the interface

## Run in PyCharm
1. Extract the `StudentHub` folder.
2. Open PyCharm and choose **Open**.
3. Select the extracted `StudentHub` folder (the folder containing `app.py`).
4. Open the PyCharm Terminal at the bottom.
5. Create a virtual environment if needed:
   - Windows: `py -m venv .venv`
   - Activate: `.venv\\Scripts\\activate`
6. Install packages: `python -m pip install -r requirements.txt`
7. Run: `python app.py`
8. Open `http://127.0.0.1:5000` in your browser.

The SQLite database file `studenthub.db` is created automatically the first time the app runs.

## Project structure
```text
StudentHub/
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── studenthub.db          (created automatically on first run)
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── students.html
│   ├── student_form.html
│   ├── attendance.html
│   └── grades.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── script.js
```

## Important
This is a local academic project starter. Before any public deployment, replace the development secret key, disable debug mode, add authentication/authorization, and configure production hosting and backups.
