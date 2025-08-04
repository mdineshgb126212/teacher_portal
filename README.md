# Teacher Portal 

This is a logic-driven teacher portal API built using Django and Django REST Framework. It handles custom authentication, student management, and audit logging.


## Features

- Teacher login with custom password hashing (bcrypt)
- Secure session tokens using in-memory store
- Student CRUD operations via REST APIs
- Prevents invalid marks (range: 0 to 100)
- Audit logs of inserts, updates, and deletes
- Marks merged if student & subject already exist
- Inline student updates and deletions from UI
- No use of Django default auth/session system

## Security

- Passwords are hashed and salted with bcrypt
- Session tokens are HTTP-only and time-limited
- Input validation on both client and server
- All database interactions use parameterized queries
- Basic protections in place for XSS, CSRF, and SQLi

## Tech Stack

- Python 3.11.9
- Django 5.2.4
- Django REST Framework
- bcrypt (for password hashing)
- Custom session/token handling logic

##  Setup Instructions
1. Clone the repository:
   
- git clone https://github.com/dinesh939233-source/teacher_portal.git
- cd teacher_portal

2. Create virtual environment and activate:

- python -m venv env  
- env\Scripts\activate


3. Install dependencies

- pip install -r requirements.txt

4. Apply database migrations

- python manage.py migrate

5. Run the Server

- python manage.py runserver

6. Access the page

- Login:http://127.0.0.1:8000/api/

## Challenges faced

- Creating custom session handling from scratch (without Django auth)
- Implementing bcrypt while keeping logic clean
- Handling dynamic inline edits + validation in the frontend
- Handling all edge cases for mark validation, updates, and deletions
- Designing logic for mark merging on duplicate name/subject
- Logging every change without missing edge cases
- Keeping the frontend simple but functional with just HTML/JS


## Approximate Time Taken

- Auth system & session logic(~3hours)
- Student APIs & validations(~3hours)
- Frontend layout + inline handling(~2hours)
- Audit logging & testing(~2hours)
- Total(~10hours)