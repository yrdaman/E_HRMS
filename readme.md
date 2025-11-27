# E-HRMS (Electronic Human Resource Management System) Backend 🏢

This project is a centralized backend API for a complete Human Resource Management System, built with FastAPI and PostgreSQL.

It provides a secure, role-based API for managing all core HR workflows.

---

## Core Modules Implemented 📦

- **Authentication (JWT)** 🔐  
  Secure user registration and login (/auth/login) with role-based access control.

- **Employee Management** 👥  
  Full CRUD (Create, Read, Update, Delete) for all employee records, including personal data and salary information.

- **Attendance Management** ⏰  
  API endpoints for employees to clock-in and clock-out, with logic to prevent duplicates.

- **Leave Management** 📝  
  A complete workflow for employees to request leave and for Admins/HR to approve or reject those requests.

- **Payroll Automation** 💰  
  A complex module to generate detailed payslips. It automatically calculates a pro-rated base salary, deductions from approved leave, and net pay for any given pay period.

---

## Tech Stack 🛠️

- Framework: FastAPI ⚡  
- Database: PostgreSQL 🐘  
- ORM: SQLAlchemy 🧱  
- Authentication: JWT (passlib, python-jose) 🔐  
- Validation: Pydantic ✅

---

## How to Run This Project ▶️

1. Clone/Download the Project:

   git clone [https://github.com/yrdaman/E_HRMS.git]  
   cd ehrms_project

2. Create a `.env` file:  
   In the main project folder (where `app/` is), create a file named `.env` and add your database URL:

   ```
   # Example .env file
   DATABASE_URL=postgresql://your_postgres_user:your_password@localhost/ehrms_db
   JWT_SECRET_KEY=a_very_long_and_random_string_for_security
   ```

3. Create the Database:  
   You must manually create the PostgreSQL database:

   ```
   CREATE DATABASE ehrms_db;
   ```

4. Create Virtual Environment & Install Dependencies:

   ```
   # Create venv
   py -3.12 -m venv venv

   # Activate venv (Windows)
   .\venv\Scripts\activate

   # Install all required libraries
   pip install -r requirements.txt
   ```

5. Run the Server:

   ```
   uvicorn app.main:app --reload
   ```

6. Test the API:  
   Go to http://127.0.0.1:8000/docs to see and test all available API endpoints.

---

## Project Structure 📁

```
E_HRMS
    |   .gitignore
    |   readme.md
    |   requirements.txt
    |   
    \---app
        |   main.py
        |   __init__.py
        |   
        +---auth
        |       dependencies.py
        |       models.py
        |       router.py
        |       schemas.py
        |       service.py
        |       __init__.py
        |       
        +---core
        |       config.py
        |       database.py
        |       __init__.py
        |       
        \---modules
            |   __init__.py
            |
            +---attendance
            |       models.py
            |       router.py
            |       schemas.py
            |       service.py
            |       __init__.py
            |
            +---employee
            |       models.py
            |       router.py
            |       schemas.py
            |       service.py
            |       __init__.py
            |
            +---leave
            |       models.py
            |       router.py
            |       schemas.py
            |       service.py
            |       __init__.py
            |
            \---payroll
                    models.py
                    router.py
                    schemas.py
                    service.py
                    __init__.py
```