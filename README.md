## Student ID Scanner: A Linked List-Based Attendance Monitoring System

## Video Presentation
(https://drive.google.com/drive/folders/1vtTWSOTpAsBgtANF2Xe5TRhx4Qk3c6UW?usp=drive_link)

## Group Members
Leader: Ogalesco, Xyian Reiss Thurdi S.
- Acierto, Macky Xhed
- Canina, John Leste
- Chico, Rainier Louise
- Dupio, Allan Joe Jr. P.
- Salazar, Joseph Cedrick
- San Pedro, John Paolo D.
- Tapar, Cseanrie Kiel

## Project Description

The Student ID Scanner Attendance Monitoring System is a web-based application developed using Python, Flask, and MySQL. It aims to simplify and improve the process of monitoring student attendance through student ID scanning and digital record management.

The system allows users to register students, generate QR codes for student identification, scan student IDs to record attendance, and view attendance records through a dashboard. It also provides attendance statistics and record management features.

The project incorporates a Doubly Linked List data structure to organize and manage attendance records, demonstrating the practical application of data structures in a real-world attendance monitoring system.

## Folder structure – one folder per feature

```
app.py                  starts Flask and registers the four modules
core/                   shared code: database, ID validation, students + attendance logic\n  doubly_linked_list.py  stores queried attendance records in a doubly linked list
templates/ static/      shared layout (base.html) and stylesheet

scanner/                WEB QR SCANNER  (homepage "/")
    routes.py             POST /scan  (add attendance), GET /last (last scanned)
    templates/ static/    page + scanner.js (auto-capture) + bundled html5-qrcode library

dashboard/              DASHBOARD  ("/dashboard", "/dashboard/records")
    routes.py             statistics, and records: display / search / sort / count /
                          add / update / delete / export CSV

registration/           STUDENT REGISTRATION  ("/registration")
    routes.py photos.py   add student info + photo (upload or webcam), live duplicate-ID check
    templates/ static/

qr_generation/          QR GENERATION  ("/qr")
    routes.py generator.py  view + download one QR (PNG) or all QR codes (ZIP)
    templates/
```

## Records format
Every attendance record uses exactly these keys:

| key          | example                                   |
|--------------|-------------------------------------------|
| `student_id` | `2025-00123-MN-0`  (YYYY-NNNNN-BR-N)      |
| `name`       | `Juan Dela Cruz`                          |
| `section`    | `BSCpE 2-1`                               |
| `status`     | `Present` / `Late` / `Absent` / `Excused` |
| `timestamp`  | `2025-08-14 07:58:31`                     |

## Features and where they are
| Feature                | Where                                                                  |
|------------------------|------------------------------------------------------------------------|
| Add attendance         | scanner (auto) and Dashboard → Records → "Add attendance manually"     |
| Display all records    | Records page                                                           |
| Update attendance      | Records page – change the status dropdown, press Update                |
| Search student         | Records page search box (ID / name / section / status); also on Registration and QR pages |
| Delete record          | Records page – Delete                                                  |
| Count attendance       | Dashboard totals; Records page shows the count + a Present/Late/Absent/Excused breakdown for the current search |
| Check duplicate ID     | Registration (live check while typing); scanner blocks a 2nd scan for the same student on the same day |
| Sort attendance        | Records page – sort by time, ID, name, section or status, asc/desc     |
| Display last scanned   | Scanner page ("Last scanned" panel, also restored after reload)        |
| Export attendance      | Records page → Export CSV (exports what you are currently viewing)     |

## Installation and Setup

1. Install Python

Download and install Python from:

https://www.python.org/downloads/

Make sure Python is accessible from your terminal.

2. Install MySQL

Install and configure MySQL Server on your computer.

Create the project database:

CREATE DATABASE student_attendance;

3. Download or Clone the Project

Place the project folder in your preferred directory.

Example:

StudentIDScanner_DoublyLinkedList/
├── venv/
└── StudentIDScanner/
    ├── app.py
    ├── core/
    ├── dashboard/
    ├── qr_generation/
    ├── registration/
    └── scanner/

4. Open the Project

Open Visual Studio Code.

Select:

File → Open Folder → StudentIDScanner

Open the VS Code terminal.

5. Create a Virtual Environment

From the parent project directory, execute:

py -m venv venv

Activate the virtual environment:

.\venv\Scripts\Activate.ps1

If the virtual environment already exists, you may skip this step.

6. Install Required Packages

With the virtual environment activated, run:

py -m pip install flask mysql-connector-python python-dotenv opencv-python Pillow "qrcode[pil]"

7. Configure the Environment Variables

Create a .env file in the same folder as app.py.

Add the following configuration:

DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_NAME=student_attendance
SECRET_KEY=change_this_secret
LATE_AFTER=

Replace YOUR_MYSQL_PASSWORD with your configured MySQL password.

8. Run the Application

Make sure your terminal is inside the StudentIDScanner folder and your virtual environment is activated.

Execute:

py app.py

9. Access the Website

Open a web browser and visit:

http://127.0.0.1:5000

The Student ID Scanner Attendance Monitoring System should now be accessible locally.

## Usage Instructions

1. Open the application using your browser.

2. Register student information in the registration module.

3. Generate a QR code associated with the student's ID.

4. Scan the student's QR code using the scanner module.

5. View attendance records and statistics through the dashboard.

6. Manage and review attendance information using the system's available features.

## Notes
* **Camera:** browsers only allow it on `http://localhost` / `127.0.0.1` or on `https://`.
  Opening the site from a phone through your PC's IP address (http://192.168.x.x) will block the
  camera – use HTTPS (e.g. an ngrok / Cloudflare tunnel) for that. The scanner library is bundled,
  so no internet is needed.
* **Late status:** set `LATE_AFTER=08:15` in `.env` and scans after that time are saved as `Late`.
* **Before real school use** add admin login, CSRF protection and HTTPS. Anyone who can reach the
  site can currently open the dashboard and edit records.

## Doubly linked list

Attendance records fetched for the dashboard are placed into `core/doubly_linked_list.py`.
Each node stores one record and has both `previous` and `next` links. The list supports
adding records (`append`), forward traversal (`traverse_forward`), backward traversal
(`traverse_backward`), and searching by student ID (`find`). The dashboard's record
display keeps the database's requested sort order by traversing the list from head to tail.
