# Placement Drive Registration Portal

## 1. Project Title and Overview

The **Placement Drive Registration Portal** is a college project for managing placement companies and student applications to their placement drives. It provides one place to maintain company eligibility thresholds, register students, and review registration outcomes.

The portal helps reduce manual tracking and makes eligibility decisions consistent by comparing a student's CGPA with the minimum CGPA set for the selected company.

## 2. Features

### Module 1 – Company Management

- Add, view, edit, and delete companies.
- Set a minimum CGPA for each company.

### Module 2 – Student Registration Management

- Register students with their USN, name, company, CGPA, and branch.
- Automatically calculate eligibility using the selected company's minimum CGPA.
- Search and filter registrations by student USN, student name, company, branch, and status.
- Edit and delete existing registrations.

### Dashboard – Combined Overview of Both Modules

- View the number of companies and registrations.
- Review registration counts for Registered, Eligible, and Not Eligible.
- See feedback when the backend cannot be reached or an API request fails.

## 3. Technologies Used

- **Python** — application language.
- **Streamlit** — web interface.
- **FastAPI** — REST API backend.
- **SQLite** — application database.
- **Requests** — HTTP communication from the Streamlit frontend to FastAPI.
- **Git and GitHub** — version control and repository hosting tools for the project.

## 4. System Architecture

The application is separated into a frontend, API client, backend, and database:

```text
Streamlit frontend
        |
        | HTTP requests (Requests library)
        v
FastAPI backend
        |
        | database operations
        v
SQLite database (database/placement.db)
```

All database operations happen through the FastAPI backend. The Streamlit frontend sends HTTP requests through `frontend/api_client.py` and does not connect to SQLite directly.

## 5. Project Folder Structure

```text
Placement-Portal/
├── backend/
│   ├── database.py       # SQLite connection and database initialization helpers
│   ├── init_db.py        # Database initialization command
│   └── main.py           # FastAPI application and API endpoints
├── database/
│   └── placement.db      # SQLite database created by the initialization command
├── docs/
│   ├── database_design.md
│   ├── error_log.md
│   ├── fixes.md
│   └── prompts.md
├── frontend/
│   ├── api_client.py     # HTTP helper functions for the backend API
│   └── app.py            # Streamlit application
├── requirements.txt
└── README.md
```

The initialization command generates `database/placement.db` locally, and the database file is excluded from Git. Retain the generated database file in the final submission folder.

No test files are currently present; use `tests/` for future test code.

## 6. Installation and Setup (Windows)

Open PowerShell and run these commands from the location where you want the project:

1. Clone the repository. Replace the example URL with the repository URL you use:

   ```powershell
        git clone https://github.com/bishalgupta911bg-web/Placement_portal.git
        cd Placement_portal

   ```

2. Create and activate a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install the project dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Initialize the SQLite database:

   ```powershell
   python -m backend.init_db
   ```

The initialization command creates the `database/placement.db` file and required tables if they do not already exist. It can be run again to initialize the database safely.

## 7. How to Run

Start the backend and frontend in separate PowerShell terminals. In each terminal, change to the project folder and activate the virtual environment first.

**Terminal 1 — FastAPI backend**

```powershell
uvicorn backend.main:app --reload
```

The backend runs at <http://127.0.0.1:8000>. Interactive API documentation is available at <http://127.0.0.1:8000/docs>.

**Terminal 2 — Streamlit frontend**

```powershell
streamlit run frontend/app.py
```

The Streamlit application is available at <http://localhost:8501>.

## 8. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Returns a welcome message from the API. |
| `GET` | `/health` | Checks whether the API is running. |
| `GET` | `/db-health` | Checks whether the backend can query the SQLite database. |
| `GET` | `/companies/` | Lists companies. |
| `POST` | `/companies/` | Creates a company. |
| `PUT` | `/companies/{company_id}` | Updates a company's name and minimum CGPA. |
| `DELETE` | `/companies/{company_id}` | Deletes a company if no registrations depend on it. |
| `GET` | `/registrations/` | Lists registrations with their company names. Optional query parameters: `student_usn`, `student_name`, `company_id`, `branch`, and `status`. |
| `POST` | `/registrations/` | Creates a student registration and calculates its eligibility. |
| `PUT` | `/registrations/{registration_id}` | Updates a registration and recalculates its eligibility. |
| `DELETE` | `/registrations/{registration_id}` | Deletes a registration. |
| `GET` | `/dashboard/summary` | Returns company and registration totals, including counts for each status. |

For `GET /registrations/`, USN, student name, and branch are case-insensitive partial searches. Company ID and status are exact filters. Valid statuses are `Registered`, `Eligible`, and `Not Eligible`. With no filters, the endpoint returns all registrations.

## 9. Eligibility Calculation

The backend compares the registration CGPA with the selected company's minimum CGPA:

- CGPA greater than or equal to the minimum CGPA → **Eligible**
- CGPA below the minimum CGPA → **Not Eligible**

When a company's minimum CGPA changes, the backend recalculates the statuses of registrations linked to that company so their outcomes use the current threshold. Registration CGPA or company-selection changes are also evaluated by the backend when a registration is updated.

## 10. Database Design

The SQLite database contains two main tables:

- **`companies`** — `company_id` is the primary key. `company_name` is required and unique. `min_cgpa` is required and checked to be between 0 and 10.
- **`registrations`** — `registration_id` is the primary key. The table stores `student_usn`, `student_name`, `company_id`, `cgpa`, `branch`, and `status`. `company_id` is a foreign key to `companies.company_id`.

The relationship is one-to-many: a company can have multiple registrations, and each registration belongs to one company. A unique constraint on `(student_usn, company_id)` prevents the same student from registering for the same company more than once. Both company minimum CGPA and registration CGPA are checked to be within 0 to 10. The backend enables SQLite foreign-key enforcement on database connections.

For the complete schema and design decisions, see [`docs/database_design.md`](docs/database_design.md).

## 11. Documentation Files

- [`docs/database_design.md`](docs/database_design.md) — documents the tables, constraints, relationship, eligibility rules, and database design decisions.
- [`docs/prompts.md`](docs/prompts.md) — records project prompts, their purposes, and the resulting file changes.
- [`docs/error_log.md`](docs/error_log.md) — template for recording errors and the circumstances in which they occur.
- [`docs/fixes.md`](docs/fixes.md) — template for recording root causes, resolution steps, and verification results for logged errors.

The error log and fix log each currently contain their instructions and a blank row for future entries; no error or fix entry is recorded yet.

## 12. Future Improvements

The following are possible future improvements and are **planned ideas only; they are not currently implemented**:

- Add user authentication and role-based access for students and placement administrators.
- Add pagination and data export for large registration lists.
- Add automated tests for API endpoints and frontend workflows.
- Prepare deployment, database backup, and recovery procedures for a production environment.
