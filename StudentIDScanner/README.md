## Student ID Scanner: A Linked List-Based Attendance Monitoring System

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

## Setup
1. Install and start **MySQL Server**.
2. Copy `.env.example` to `.env` and put your MySQL password in `DB_PASSWORD`.
3. Create a virtual environment and install packages:
   ```
   python -m venv venv
   venv\Scripts\activate          (Windows)    |    source venv/bin/activate   (Mac/Linux)
   pip install -r requirements.txt
   ```
4. Run `python app.py` – the database and tables are created automatically on first run
   (`database.sql` is included if you prefer to run it yourself in MySQL Workbench).
5. Open http://127.0.0.1:5000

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
