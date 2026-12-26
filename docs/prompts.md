# AI Prompt Log

Record each AI prompt, its purpose, and the resulting file changes here.

| Prompt number | Date | Exact prompt given to AI | Purpose of the prompt | Files created or modified | AI generation result |
|---|---|---|---|---|---|
| 1 | 24 December 2026 | Add PHASE 2 database design documentation and record this exact prompt as the next AI prompt entry | Database design for the Placement Drive Registration Portal | `docs/database_design.md` created; `docs/prompts.md` appended | A beginner-friendly database design document covering the requested tables, constraints, relationship, eligibility logic, status behavior, threshold updates, and illustrative records; with this prompt recorded exactly |
| 2 | 24 December 2026 | Improve the existing database design document and append this exact prompt as the next prompt entry | Improve foreign-key enforcement, empty-value validation, registration status workflow, eligibility recalculation, and dashboard counts | `docs/database_design.md` updated; `docs/prompts.md` appended | Updated database design documentation and added this exact prompt to the prompt log |
| 5 | 25 December 2026 | Add a database connectivity test endpoint to the existing FastAPI application | Verify SQLite connectivity through a simple API health endpoint | `backend/main.py` updated; `docs/prompts.md` appended | Added `/db-health` with a `SELECT 1` check, HTTP 500 handling, and guaranteed connection cleanup |
| 6 | 25 December 2026 | Add the Add Company API endpoint to the FastAPI application | Validate and save company name and minimum CGPA through FastAPI | `backend/main.py` updated; `docs/prompts.md` appended | Added company creation validation, database insertion, duplicate conflict handling, rollback, and connection cleanup |
| 7 | 25 December 2026 | Replace Pydantic `validator` with Pydantic v2 `field_validator` for company-name validation | Update only the company-name validation API to the Pydantic v2 validator API | `backend/main.py` updated; `docs/prompts.md` appended | Replaced the deprecated validator while preserving trimming and empty-name validation, and recorded this prompt |
| 8 | 25 December 2026 | Add the View All Companies API endpoint | Return all companies from the existing database through a safe GET endpoint | `backend/main.py` updated; `docs/prompts.md` appended | Added a read-only company listing endpoint with empty-list behavior, safe database error handling, and connection cleanup |
| 9 | 25 December 2026 | Add the Update Company API endpoint | Validate and update an existing company's name and minimum CGPA through FastAPI | `backend/main.py` updated; `docs/prompts.md` appended | Added validated company updates, missing/duplicate handling, transaction rollback, and connection cleanup |
| 10 | 25 December 2026 | Add the Delete Company API endpoint | Delete an existing unreferenced company while protecting linked registrations | `backend/main.py` updated; `docs/prompts.md` appended | Added company deletion with not-found and foreign-key conflict responses, rollback, and connection cleanup |
| 11 | 25 December 2026 | Create the Student Registration request model | Add validated registration input data without creating a registration endpoint | `backend/main.py` updated; `docs/prompts.md` appended | Added a Pydantic model with trimmed, required text fields and CGPA/company ID bounds |
| 12 | 25 December 2026 | Update the registrations table to support student names | Add `student_name` and safely migrate existing SQLite databases without losing registration data | `backend/database.py` updated; `docs/prompts.md` appended | Added the required column for new databases and a repeat-safe migration for existing tables |
| 13 | 25 December 2026 | Implement the Create Student Registration API endpoint | Create validated registrations, calculate eligibility, and handle duplicates safely | `backend/main.py` updated; `docs/prompts.md` appended | Added registration creation with backend eligibility calculation, validation, safe database errors, and transaction handling |
| 14 | 25 December 2026 | Add the GET registrations API endpoint | Retrieve registrations joined with company names and ordered by registration ID | `backend/main.py` updated; `docs/prompts.md` appended | Added a read-only registrations list endpoint with safe SQLite error handling and connection cleanup |
| 15 | 25 December 2026 | Add the PUT student registration API endpoint | Update registration details, recalculate eligibility, and preserve duplicate protection | `backend/main.py` updated; `docs/prompts.md` appended | Added registration updates with validation, not-found/duplicate handling, transaction safety, and connection cleanup |
| 16 | 25 December 2026 | Add the DELETE student registration API endpoint | Delete a registration by ID with safe transaction and missing-record handling | `backend/main.py` updated; `docs/prompts.md` appended | Added registration deletion with existence checks, generic SQLite error handling, rollback, and connection cleanup |
| 17 | 25 December 2026 | Add optional search and filters to `GET /registrations/` | Search registrations by text fields and filter by company ID or status | `backend/main.py` updated; `docs/prompts.md` appended | Added parameterized, case-insensitive text matching and exact company/status filters while preserving join and ordering |
| 18 | 25 December 2026 | Add the dashboard summary API endpoint | Provide aggregate company, registration, and registration-status counts | `backend/main.py` updated; `docs/prompts.md` appended | Added `/dashboard/summary` with SQLite aggregate counts, safe error handling, and connection cleanup |
| 19 | 25 December 2026 | Recalculate linked registration eligibility when updating a company's minimum CGPA | Keep registration statuses consistent with the company's updated eligibility threshold | `backend/main.py` updated; `docs/prompts.md` appended | Added a parameterized registration-status update in the same transaction as the company update |
| 20 | 25 December 2026 | Create the frontend HTTP API client | Provide reusable Streamlit-to-FastAPI helpers for connectivity, companies, registrations, and dashboard data | `frontend/api_client.py` created; `docs/prompts.md` appended | Added reusable requests-based API functions with filter support, timeouts, and graceful error results |
| 21 | 25 December 2026 | Create the main Streamlit application | Provide the project dashboard and navigation while communicating only through the API client | `frontend/app.py` created; `docs/prompts.md` appended | Added a wide-layout Streamlit dashboard, backend status feedback, API-based metrics, refresh control, and placeholder navigation pages |
| 22 | 25 December 2026 | Implement the Company Management page | View companies and create, update, or delete them through the API client | `frontend/app.py` updated; `docs/prompts.md` appended | Added company table and forms with API error handling, deletion confirmation, and refreshed data after successful actions |
| 23 | 25 December 2026 | Implement the Add Registration page | Create registrations through the API client using company choices and display calculated eligibility | `frontend/app.py` updated; `docs/prompts.md` appended | Added a validated registration form, API error handling, empty-company guidance, and the returned eligibility status |
| 24 | 25 December 2026 | Implement the Manage Registrations page | Search, edit, and delete student registrations through the API client | `frontend/app.py` updated; `docs/prompts.md` appended | Added registration filters, editable fields, delete confirmation, API feedback, and refreshed data after successful changes |
| 25 | 25 December 2026 | Create the root project README | Explain the portal, setup, architecture, existing APIs, and documentation for a college project submission | `README.md` created; `docs/prompts.md` appended | Added a beginner-friendly README based on the existing project files and recorded this exact prompt |

<details>
<summary>Exact prompt</summary>

```text
We are starting PHASE 2: DATABASE DESIGN for our
Placement Drive Registration Portal.

PROJECT TECHNOLOGY:
- Python
- FastAPI (REST API backend)
- Streamlit (frontend)
- SQLite (database)
- Database filename: placement.db

IMPORTANT ARCHITECTURE:
All database operations must be performed through
the FastAPI backend. Streamlit must communicate
with FastAPI using HTTP requests. Streamlit must
never directly access SQLite.

PROJECT REQUIREMENTS:

1. Add student registration with:
   - Student USN
   - Company
   - CGPA
   - Branch

2. View all registration records in a table.

3. Edit and delete registration records.

4. Search and filter using:
   - Student USN
   - Company
   - Branch
   - Registration status

5. Track three registration statuses:
   - Registered
   - Eligible
   - Not Eligible

6. Provide a dashboard showing the number of
   registrations in each status.

BUSINESS RULE:
Each company has its own minimum CGPA requirement.
A student is Eligible if their CGPA is greater than
or equal to the selected company's minimum CGPA.
Otherwise, the student is Not Eligible.

DATABASE DESIGN TASKS:

1. Design two main tables:

   A. companies
   - company_id (Primary Key)
   - company_name
   - min_cgpa

   B. registrations
   - registration_id (Primary Key)
   - student_usn
   - company_id (Foreign Key)
   - cgpa
   - branch
   - status

2. Define appropriate SQLite data types.

3. Define primary keys, foreign keys, UNIQUE
   constraints, NOT NULL constraints and CHECK
   constraints wherever appropriate.

4. Prevent duplicate registrations for the same
   student USN and company.

5. Ensure CGPA and company minimum CGPA are
   between 0 and 10.

6. Explain the one-to-many relationship between
   companies and registrations.

7. Explain how eligibility will be calculated.

8. Explain how the three statuses should work.
   Define when a registration remains Registered
   and when it becomes Eligible or Not Eligible.

9. Explain what should happen if a company's
   minimum CGPA changes after students register.

DOCUMENTATION REQUIREMENTS:

Create only:
docs/database_design.md

The document must include:
- Database overview
- Table structures
- Column descriptions
- Constraints
- Primary and foreign keys
- Relationship explanation
- Eligibility business logic
- Example records (clearly labelled illustrative)
- Important design decisions

AI PROMPT RECORD:

Append this exact prompt to docs/prompts.md
as the next prompt entry.

Record:
- Prompt number
- Date: 24 December 2026
- Purpose
- Exact prompt
- Expected output

IMPORTANT RESTRICTIONS:
- Do not generate Python application code.
- Do not create the actual SQLite database yet.
- Do not modify requirements.txt or other files.
- Do not invent real company eligibility criteria.
- Do not skip any requirement.
- Explain technical concepts in beginner-friendly language.

After completing the task, summarize the files created
and modified.
```

</details>

| 4 | 25 December 2026 | Create the initial FastAPI application with welcome and health endpoints | Add a FastAPI bootstrap without database or business logic | `backend/main.py` created; `docs/prompts.md` appended | Created the API application and documented this exact prompt |

<details>
<summary>Exact prompt</summary>

```text
We are developing a college project called **Placement Drive Registration Portal**.

Our current architecture:

- Frontend: Streamlit
- Backend: FastAPI
- Database: SQLite
- All database operations must eventually happen through FastAPI APIs.
- Python virtual environment is already created.
- Required dependencies are already installed from requirements.txt.
**Task: Create only **`backend/main.py`**.**

Requirements:

1. Create a FastAPI application instance.
2. Give the application a meaningful title: "Placement Drive Registration Portal API".
3. Add a simple GET endpoint `/` that returns a JSON welcome message.
4. Add a GET endpoint `/health` that returns a JSON response indicating the API is running.
5. Include clear, beginner-friendly comments.
6. Do not implement database connections, CRUD operations, registration logic, or company management yet.
7. Do not modify any existing files except `docs/prompts.md`.
8. Append this exact prompt to `docs/prompts.md`, with the date and purpose.
9. Do not invent or record errors or fixes that have not occurred.
After creating the file, explain how to run the FastAPI server using Uvicorn.
```

</details>

| 3 | 24 December 2026 | Implement the SQLite database and database initialization modules for PHASE 3 | Create the actual SQLite database implementation at `database/placement.db` using only the two requested backend modules | `backend/database.py` created; `backend/init_db.py` created; `database/placement.db` created; `docs/prompts.md` appended | Implemented SQLite table creation with foreign-key enforcement and documented the exact prompt |

<details>
<summary>Exact prompt</summary>

```text
We are starting PHASE 3: DATABASE IMPLEMENTATION
for the Placement Drive Registration Portal.

First, read and follow:
- docs/database_design.md
- requirements.txt

PROJECT TECHNOLOGY:
- Python
- SQLite
- FastAPI (backend, to be implemented later)
- Streamlit (frontend, to be implemented later)

DATABASE LOCATION:
database/placement.db

TASK:

Implement the actual SQLite database using Python's
built-in sqlite3 module.

Create the following files:

1. backend/database.py
2. backend/init_db.py

DATABASE REQUIREMENTS:

Create two tables exactly according to the approved
database design:

A. companies
- company_id INTEGER PRIMARY KEY
- company_name TEXT NOT NULL UNIQUE
- min_cgpa REAL NOT NULL
- CHECK min_cgpa is between 0 and 10

B. registrations
- registration_id INTEGER PRIMARY KEY
- student_usn TEXT NOT NULL
- company_id INTEGER NOT NULL
- cgpa REAL NOT NULL
- branch TEXT NOT NULL
- status TEXT NOT NULL
- CHECK cgpa is between 0 and 10
- CHECK status is Registered, Eligible or Not Eligible
- UNIQUE(student_usn, company_id)
- Foreign key referencing companies(company_id)

IMPLEMENTATION REQUIREMENTS:

1. Use Python's built-in sqlite3 module.
2. Store the database at database/placement.db.
3. Construct the database path safely using pathlib,
   based on the project directory, not the current
   terminal working directory.
4. Enable foreign key enforcement on every connection
   using PRAGMA foreign_keys = ON.
5. Implement a reusable database connection function.
6. Implement an initialize_database() function.
7. Create tables using CREATE TABLE IF NOT EXISTS.
8. Handle database connections safely and close them.
9. Include appropriate exception handling.
10. Add clear comments and beginner-friendly docstrings.
11. Make initialization safe to run multiple times
    without creating duplicate tables.

IMPORTANT RESTRICTIONS:

- Do not implement CRUD operations yet.
- Do not implement FastAPI endpoints yet.
- Do not implement Streamlit pages.
- Do not insert fabricated company or student records.
- Do not modify requirements.txt.
- Do not modify docs/database_design.md.
- Do not modify existing documentation templates.
- Do not create unnecessary files.

DOCUMENTATION:

Append this exact prompt to docs/prompts.md as
the next prompt entry.

Record the date: 24 December 2026.

Do not invent any errors or fixes in error_log.md
or fixes.md. Only record actual errors and fixes
if they occur.

After implementation, explain:
- Files created
- How the database is initialized
- How to run the initialization script
- How foreign keys are enforced
- How to verify the database and tables
```

</details>
| 2 | 24 December 2026 | Add the following improvements to the existing database design document | Improve database design requirements for foreign-key enforcement, validation, status workflow, recalculation, and dashboard counts | `docs/database_design.md` updated; `docs/prompts.md` appended | Updated database design documentation and added this exact prompt to the prompt log |

<details>
<summary>Exact prompt</summary>

```text
We have reviewed docs/database_design.md.

Make the following improvements to the existing document:

1. SQLite Foreign Key Enforcement:
Explain that SQLite foreign-key enforcement must be enabled
for every database connection using:
PRAGMA foreign_keys = ON;

2. Empty Value Validation:
Explain that NOT NULL does not prevent empty strings
or whitespace-only strings.
Document the need for backend validation for:
- Student USN
- Company name
- Branch

3. Registration Status Workflow:
Clearly define the workflow:
- A new registration is initially assigned Registered.
- FastAPI immediately evaluates the student's CGPA
  against the selected company's minimum CGPA.
- The status becomes Eligible or Not Eligible.
- Registered is reserved for records awaiting evaluation.

4. Eligibility Recalculation:
Confirm that eligibility must be recalculated when:
- CGPA changes.
- Company selection changes.
- Company's minimum CGPA changes.

5. Ensure the dashboard counts all three statuses.

DOCUMENTATION:
- Update only docs/database_design.md.
- Append this exact prompt to docs/prompts.md as
  the next prompt entry.
- Record the date as 24 December 2026.
- Preserve all existing useful content.
- Do not generate Python code.
- Do not create the SQLite database.
- Do not modify any other files.

After completing, summarize the changes.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
We are continuing the Placement Drive Registration Portal project.

The following files already exist:

- `backend/main.py`
- `backend/database.py`
- `backend/init_db.py`
- `database/placement.db`
**Task: Update only **`backend/main.py`** to add a database connection test endpoint.**

Requirements:

1. Keep the existing `/` and `/health` endpoints unchanged.
2. Import `get_database_connection` from `backend/database.py` using the appropriate relative import.
3. Add a GET endpoint `/db-health`.
4. Inside this endpoint, obtain a connection using `get_database_connection()`.
5. Execute `SELECT 1` to verify that SQLite responds.
6. Return a JSON response indicating database connectivity is successful.
7. Always close the database connection using a `finally` block.
8. If the database connection fails, return an appropriate HTTP 500 error using FastAPI's HTTPException.
9. Do not create another database file or another connection function.
10. Do not implement CRUD operations or modify any other files.
11. Append this exact prompt to `docs/prompts.md` with the date and purpose.
12. Do not invent errors or fixes.
Keep the code beginner-friendly and add useful comments.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Continue the Placement Drive Registration Portal project.

**Task: Add only the Delete Company API endpoint.**

Modify only `backend/main.py`.

Requirements:

1. Add a DELETE endpoint `/companies/{company_id}`.
2. Accept the company ID as a path parameter.
3. Check whether the company exists before deleting it.
4. If the company does not exist, return HTTP 404 with the message "Company not found".
5. Delete the company from the existing `companies` table using a parameterized SQL query.
6. If the company is referenced by records in the registrations table, prevent deletion and return HTTP 409 with a clear message such as "Cannot delete this company because student registrations are linked to it".
7. Use transaction commit after successful deletion.
8. Roll back the transaction when a database operation fails.
9. Always close the database connection using a finally block.
10. Return a clear JSON success response containing the deleted company ID and a message.
11. Handle SQLite foreign-key errors safely without exposing internal database details.
12. Preserve all existing endpoints and functionality.
13. Do not modify the database schema or create another database.
14. Do not implement student registration endpoints yet.
15. Append this exact prompt to `docs/prompts.md` with the date and purpose. Do not invent errors or fixes.
Keep the code beginner-friendly and add useful comments.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
We are continuing the Placement Drive Registration Portal project.

**Task: Add only the Add Company API endpoint.**

Modify only **`backend/main.py`**.

Requirements:

1. Create a Pydantic request model named `CompanyCreate`.
2. Include:

- company_name: string, required and not empty after trimming whitespace.
- min_cgpa: float, required and between 0 and 10 inclusive.
3. Add a POST endpoint `/companies/`.
4. Insert the company into the existing `companies` table using the reusable `get_database_connection()` function from `backend/database.py`.
5. Trim whitespace from the company name before inserting.
6. Commit the transaction after successful insertion.
7. Return the newly created company's ID, name, and minimum CGPA.
8. Handle duplicate company names with HTTP 409 Conflict.
9. Handle invalid input with appropriate HTTP 422 validation responses.
10. Roll back the transaction if a database operation fails.
11. Always close the database connection using a finally block.
12. Do not implement viewing, editing, or deleting companies yet.
13. Do not modify the database schema or create another database.
14. Preserve all existing endpoints.
15. Append this exact prompt to `docs/prompts.md` with the date and purpose. Do not invent errors or fixes.
Keep the code beginner-friendly and explain the changes.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Update only the Pydantic company-name validation in `backend/main.py`.

Requirements:

1. Replace the deprecated Pydantic `validator` with Pydantic v2 `field_validator`.
2. Import `field_validator` from pydantic.
3. Keep the existing company-name trimming and empty-name validation behavior unchanged.
4. Do not change the API endpoint, database operations, response format, or other code.
5. Append this exact prompt to `docs/prompts.md` with the date and purpose.
6. Do not record any errors or fixes that did not occur.
Keep the implementation beginner-friendly.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Continue the Placement Drive Registration Portal project.

**Task: Add only the View All Companies API endpoint.**

Modify only `backend/main.py`.

Requirements:

1. Add a GET endpoint `/companies/`.
2. Retrieve all records from the existing `companies` table using `get_database_connection()` from `backend/database.py`.
3. Return a JSON list containing:

- company_id
- company_name
- min_cgpa
4. Use a parameterized or safe SELECT query.
5. Close the database connection using a `finally` block.
6. If a database error occurs, return an appropriate HTTP 500 response without exposing internal database details.
7. Return an empty list if no companies exist.
8. Preserve all existing endpoints and validation logic.
9. Do not implement update or delete operations yet.
10. Do not modify the database schema or create another database.
11. Append this exact prompt to `docs/prompts.md` with the date and purpose.
12. Do not invent or record errors or fixes that have not occurred.
Keep the implementation beginner-friendly and add useful comments.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Continue the Placement Drive Registration Portal project.

**Task: Add only the Update Company API endpoint.**

Modify only `backend/main.py`.

Requirements:

1. Create a Pydantic request model named `CompanyUpdate`.
2. Include:

- `company_name`: required string, must not be empty after trimming whitespace.
- `min_cgpa`: required float between 0 and 10 inclusive.
3. Use Pydantic v2 `field_validator` for company-name validation.
4. Add a PUT endpoint `/companies/{company_id}`.
5. Find the company using its company_id in the existing `companies` table.
6. If the company does not exist, return HTTP 404.
7. Update the company name and minimum CGPA.
8. Prevent duplicate company names. If another company already uses the requested name, return HTTP 409.
9. Use parameterized SQL queries.
10. Commit the transaction after a successful update.
11. Roll back the transaction if a database operation fails.
12. Always close the database connection using a finally block.
13. Return the updated company_id, company_name and min_cgpa.
14. Preserve all existing endpoints and functionality.
15. Do not implement company deletion or student registration operations yet.
16. Do not modify the database schema or create another database.
17. Append this exact prompt to `docs/prompts.md` with the date and purpose. Do not invent errors or fixes.
Keep the code beginner-friendly and add useful comments.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Continue the Placement Drive Registration Portal project.

**Task: Create the Student Registration request model only.**

Modify `backend/main.py`.

Requirements:

1. Create a Pydantic model named `RegistrationCreate`.
2. Include these required fields:

- `student_usn`: string.
- `student_name`: string.
- `company_id`: integer greater than 0.
- `cgpa`: float between 0 and 10 inclusive.
- `branch`: string.
3. Use Pydantic V2 `field_validator` for `student_usn`, `student_name`, and `branch`.
4. Remove leading and trailing whitespace from all three string fields.
5. Reject empty or whitespace-only values with clear validation messages.
6. Keep the existing CompanyCreate and CompanyUpdate models unchanged.
7. Do not create registration API endpoints yet.
8. Do not modify the database schema or any other files except `backend/main.py` and `docs/prompts.md`.
9. Preserve all existing API functionality.
10. Append this exact prompt to `docs/prompts.md` with the date and purpose.
Keep the model beginner-friendly and include a useful docstring.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Continue the Placement Drive Registration Portal project.

Task: Update the SQLite registrations table to support student names.

Modify only `backend/database.py` and `docs/prompts.md`.

Requirements:

1. Add a `student_name TEXT NOT NULL` column to the registrations table definition.
2. Preserve all existing columns, constraints, primary keys, foreign keys, and the unique constraint on (student_usn, company_id).
3. Ensure existing company records are not affected.
4. Handle existing databases safely. Since the registrations table may already exist without student_name, implement a safe migration using SQLite PRAGMA table_info and ALTER TABLE where appropriate.
5. Do not drop or recreate existing tables.
6. Do not delete existing records.
7. Ensure database initialization remains safe to run multiple times.
8. Preserve foreign-key enforcement.
9. Append this exact prompt to docs/prompts.md with the date and purpose.
Do not modify backend/main.py or create any API endpoints.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Continue the Placement Drive Registration Portal project.

Task: Implement only the Create Student Registration API endpoint.

Modify only backend/main.py and docs/prompts.md.

Requirements:

1. Implement POST /registrations/ with HTTP status code 201 on success.
2. Use the existing RegistrationCreate Pydantic model.
3. Verify that the company_id exists in the companies table. If not, return HTTP 404 with "Company not found".
4. Retrieve the company's min_cgpa from SQLite.
5. Calculate eligibility:

- If student cgpa >= company min_cgpa, status must be "Eligible".
- Otherwise, status must be "Not Eligible".
6. Insert student_usn, student_name, company_id, cgpa, branch and calculated status into registrations.
7. Do not accept status from the client. The backend must calculate it.
8. Use parameterized SQL queries.
9. Prevent duplicate registration for the same student_usn and company_id. Return HTTP 409 with a clear message if a duplicate exists.
10. Commit after a successful insert.
11. Roll back on database errors.
12. Handle SQLite IntegrityError and other SQLite errors safely without exposing internal database details.
13. Always close the connection in a finally block.
14. Return a JSON response containing registration_id, student_usn, student_name, company_id, cgpa, branch and status.
15. Preserve all existing endpoints and models.
16. Do not implement GET, PUT or DELETE registration endpoints yet.
17. Do not modify the database schema or any other files except backend/main.py and docs/prompts.md.
18. Append this exact prompt to docs/prompts.md with the date and purpose.
Keep the code beginner-friendly with useful comments.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Create a GET API endpoint in `backend/main.py` to retrieve all student registration records.

Requirements:

1. Endpoint: `GET /registrations/`
2. Retrieve all records from the `registrations` table.
3. Join the `companies` table to include the company name instead of displaying only its ID.
4. Return these fields:

- registration_id
- student_usn
- student_name
- company_id
- company_name
- cgpa
- branch
- status
5. Use parameter-free SELECT SQL.
6. Order records by registration_id.
7. Handle SQLite errors and close the database connection safely using try/except/finally.
8. Do not modify existing endpoints or database structure.
9. Append this exact prompt to `docs/prompts.md`.
Generate only the required changes in `backend/main.py` and `docs/prompts.md`.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Implement a PUT API endpoint in `backend/main.py` to update an existing student registration.

Endpoint: PUT `/registrations/{registration_id}`

Requirements:

1. Accept the following fields using the existing RegistrationCreate Pydantic model:

- student_usn
- student_name
- company_id
- cgpa
- branch
2. Check whether the registration ID exists. If not, return HTTP 404.
3. Check whether the supplied company ID exists. If not, return HTTP 404 with "Company not found".
4. Recalculate eligibility using the company's current minimum CGPA:

- CGPA >= minimum CGPA: Eligible
- CGPA < minimum CGPA: Not Eligible
5. Update all supplied registration fields and the calculated status.
6. Preserve the existing duplicate-registration protection. If another registration already exists for the same student USN and company ID, return HTTP 409.
7. Use parameterized SQL queries.
8. Commit successful updates and rollback on database errors.
9. Close the database connection safely using try/except/finally.
10. Return the updated registration details, including registration_id and status.
11. Do not modify existing endpoints or database structure.
12. Append this exact prompt to `docs/prompts.md`.
Generate only the required changes in `backend/main.py` and `docs/prompts.md`.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Implement a DELETE API endpoint in `backend/main.py` to delete an existing student registration.

Endpoint: DELETE `/registrations/{registration_id}`

Requirements:

1. Accept registration_id as a path parameter.
2. Check whether the registration exists before deleting it.
3. If it does not exist, return HTTP 404 with the message "Registration not found".
4. If it exists, delete that registration using a parameterized SQL DELETE query.
5. Commit the transaction after successful deletion.
6. Rollback if a database error occurs.
7. Close the database connection safely using try/except/finally.
8. Return a JSON response containing the deleted registration_id and a success message.
9. Do not modify existing endpoints, models, or database structure.
10. Append this exact prompt to `docs/prompts.md`.
Generate only the required changes in `backend/main.py` and `docs/prompts.md`.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Update the existing `GET /registrations/` endpoint in `backend/main.py` to support optional search and filtering.

Requirements:

1. Keep the existing endpoint URL: `GET /registrations/`.
2. Add these optional query parameters:

- `student_usn`
- `student_name`
- `company_id`
- `branch`
- `status`
3. Search `student_usn`, `student_name`, and `branch` using case-insensitive partial matching.
4. Filter `company_id` using an exact match.
5. Filter `status` using an exact match. Allow only `Registered`, `Eligible`, and `Not Eligible`.
6. If no query parameters are provided, return all registrations as before.
7. Use parameterized SQL queries to prevent SQL injection.
8. Build the WHERE conditions safely using fixed SQL condition strings and parameter values.
9. Preserve the existing JOIN with the companies table and the existing response fields.
10. Preserve the current ordering by registration ID.
11. Return an empty list when no records match.
12. Handle database errors properly, including rollback if needed, and always close the database connection.
13. Do not modify other endpoints, database tables, or existing functionality.
After implementing:

- Explain the changes briefly.
- Show the updated endpoint code.
- Do not create duplicate endpoints.
- Append this exact prompt to `docs/prompts.md` with the date and purpose, following its existing format.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Implement a dashboard summary endpoint in the existing `backend/main.py`.

Requirements:

1. Create a new GET endpoint: `/dashboard/summary`.
2. Return these statistics:

- total_companies
- total_registrations
- eligible_count
- not_eligible_count
- registered_count
3. Use SQLite aggregate queries such as COUNT and conditional aggregation.
4. Count companies from the companies table.
5. Count registrations and their statuses from the registrations table.
6. If there are no records, return zero for every count.
7. Use the existing `get_database_connection()` function.
8. Handle SQLite errors with an HTTP 500 response and a clear message.
9. Always close the database connection.
10. Do not modify any existing endpoint, database table, or business logic.
11. Add a clear docstring and appropriate Python return type annotation.
12. Append this exact prompt to `docs/prompts.md`, following its existing format and recording the date and purpose.
After implementation, explain the endpoint briefly and show the generated code. Do not run tests yet.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Update the existing PUT `/companies/{company_id}` endpoint in `backend/main.py` to recalculate the eligibility status of all registrations linked to that company whenever its minimum CGPA changes.

Requirements:

1. Preserve all existing company update functionality and validation.
2. After successfully updating the company's name and minimum CGPA, recalculate the status of every registration belonging to that company.
3. Use this eligibility rule:

- If registration CGPA >= company's new minimum CGPA, status = 'Eligible'.
- Otherwise, status = 'Not Eligible'.
4. Use a parameterized SQL UPDATE statement.
5. Perform the company update and registration status recalculation within the same database transaction.
6. Commit only after both updates succeed.
7. If a database error occurs, roll back the transaction.
8. Preserve existing HTTP responses and error handling for:

- Company not found (404).
- Duplicate company name (409).
- Invalid input (422).
9. Do not modify other endpoints, database tables, or frontend files.
10. Add a brief code comment explaining why registration statuses must be recalculated.
11. Append this exact prompt to `docs/prompts.md`, following its existing format and recording the date and purpose.
After implementation, show the complete updated PUT `/companies/{company_id}` endpoint and briefly explain the changes. Do not run tests yet.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Create a new file named `frontend/api_client.py` for communicating with the existing FastAPI backend.

Project context:

- FastAPI backend is in `backend/main.py`.
- Backend runs locally at `http://127.0.0.1:8000`.
- The project uses SQLite, but the frontend must NEVER access SQLite directly.
- The frontend must communicate with the backend exclusively through HTTP requests using the `requests` library.
Requirements:

1. Define a BASE_URL constant for the backend.
2. Implement reusable functions for:

- Checking backend connectivity.
- Fetching dashboard summary.
- Fetching all companies.
- Creating a company.
- Updating a company.
- Deleting a company.
- Fetching registrations with optional search/filter parameters.
- Creating a registration.
- Updating a registration.
- Deleting a registration.
3. Use the correct HTTP methods and endpoint paths already implemented in `backend/main.py`.
4. Use requests.get, requests.post, requests.put, and requests.delete as appropriate.
5. Pass request data as JSON for POST and PUT.
6. Support optional registration filters: student_usn, student_name, company_id, branch, and status. Omit filters that are None or empty.
7. Add a reasonable request timeout.
8. Handle connection errors, timeout errors, and HTTP errors gracefully. Return useful error information rather than crashing the Streamlit application.
9. Keep functions readable, beginner-friendly, and properly documented.
10. Do not import or use sqlite3 anywhere in this file.
11. Do not modify existing backend files.
12. Append this exact prompt to docs/prompts.md with the date and purpose, following its existing format.
After creating the file, explain its functions and show the complete generated code. Do not create any Streamlit pages yet.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Implement the Company Management page in the existing `frontend/app.py`.

Use the existing functions from `frontend/api_client.py`. Do not access SQLite directly.

Requirements:

1. Display all companies in a readable Streamlit table.
2. Add a form to create a company with:

- Company Name
- Minimum CGPA (0–10)
3. Add an edit section:

- Select an existing company.
- Allow updating company name and minimum CGPA.
4. Add a delete section:

- Select a company and delete it after confirmation.
5. Display clear success and error messages based on API responses.
6. Handle duplicate company names, invalid CGPA and foreign-key deletion conflicts gracefully.
7. Refresh the company list after successful operations.
8. Implement this functionality only when the sidebar selection is "Company Management".
9. Preserve the existing Dashboard and navigation functionality.
10. Keep the design simple and professional.
11. Append this exact prompt to `docs/prompts.md` with the date and purpose, following its existing format.
Show the complete updated `frontend/app.py`. Do not implement registration pages yet.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Implement the **Add Registration** page in the existing `frontend/app.py`.

Use the existing functions from `frontend/api_client.py`. Do not access SQLite directly.

Requirements:

1. Show a registration form with:

- Student USN
- Student Name
- Company (populate a dropdown using `fetch_all_companies()`)
- CGPA (0–10)
- Branch
2. Use `st.form` and a submit button.
3. Validate that all text fields contain non-whitespace values.
4. Submit registration data using `create_registration()`.
5. Display clear success and error messages based on the API response.
6. Show the calculated registration status (Eligible or Not Eligible) after successful submission.
7. Handle the case where no companies are available by showing a helpful message.
8. Handle backend connection errors gracefully.
9. Preserve the existing Dashboard and Company Management functionality.
10. Implement this page only when the sidebar selection is "Add Registration".
11. Keep the design simple and professional.
12. Append this exact prompt to `docs/prompts.md` with the date and purpose, following its existing format.
Show the complete updated `frontend/app.py`. Do not implement Manage Registrations yet.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Implement the Manage Registrations page in the existing `frontend/app.py`.

Use only the existing functions from `frontend/api_client.py`. Do not access SQLite directly.

Requirements:

1. Display all student registrations in a readable Streamlit table.
2. Add search and filter controls for:

- Student USN
- Student Name
- Company
- Branch
- Registration Status (Registered, Eligible, Not Eligible)
3. Use `fetch_registrations()` to retrieve records. Pass only the active filters.
4. Add an Edit Registration section:

- Select an existing registration.
- Allow editing Student USN, Student Name, Company, CGPA, and Branch.
- Populate the form with the selected registration's existing values.
- Submit updates using `update_registration()`.
- Display the recalculated status returned by the backend.
5. Add a Delete Registration section:

- Select a registration.
- Require a confirmation checkbox before deletion.
- Use `delete_registration()`.
6. Display clear success and error messages.
7. Refresh the registration list after successful updates or deletions.
8. Handle empty registration lists and backend errors gracefully.
9. Preserve the existing Dashboard, Company Management, and Add Registration pages.
10. Keep the interface simple and professional.
11. Append this exact prompt to `docs/prompts.md` with the date and purpose, following its existing format.
Show the complete updated `frontend/app.py`. Do not modify backend files or `api_client.py`.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Create the main Streamlit application in `frontend/app.py` for the Placement Drive Registration Portal.

Project context:

- The API client already exists in `frontend/api_client.py`.
- FastAPI backend runs at [http://127.0.0.1:8000](http://127.0.0.1:8000).
- All database operations must happen through the API client. Never use sqlite3 or connect directly to the database.
Requirements:

1. Configure the Streamlit page title as "Placement Drive Registration Portal".
2. Use a wide page layout.
3. Add a clear application heading and a short description.
4. Add a sidebar navigation menu with these pages:

- Dashboard
- Company Management
- Add Registration
- Manage Registrations
5. For now, implement the Dashboard page only. Other navigation pages can display a simple "Coming soon" message.
6. Import and use `check_backend_connectivity()` from `api_client.py`.
7. Show a clear success or error message for backend connectivity.
8. Import and use `fetch_dashboard_summary()` to retrieve dashboard statistics.
9. Display these five statistics using Streamlit metric cards:

- Total Companies
- Total Registrations
- Eligible Students
- Not Eligible Students
- Registered Students
10. Handle API errors gracefully and do not crash if the backend is unavailable.
11. Add a refresh button to reload dashboard statistics.
12. Keep the UI clean, professional, beginner-friendly, and suitable for a college project demonstration.
13. Do not modify backend files or api_client.py.
14. Append this exact prompt to `docs/prompts.md` with the date and purpose, following its existing format.
After creating the file, explain its functions and show the complete generated code. Do not create other page functionality yet.
```

</details>

<details>
<summary>Exact prompt</summary>

```text
Create a professional and beginner-friendly `README.md` in the root folder of the Placement-Portal project.

Use the actual existing project files and implementation. Do not invent features, credentials, technologies, or commands.

Include these sections:

1. Project Title and Overview

- Placement Drive Registration Portal
- Explain its purpose and the problem it solves.
2. Features

- Dashboard with registration statistics.
- Company management (add, view, edit, delete).
- Student registration.
- Automatic eligibility calculation based on company minimum CGPA.
- Search and filters.
- Edit and delete registrations.
3. Technologies Used

- Python
- Streamlit
- FastAPI
- SQLite
- Requests
- Git and GitHub
4. System Architecture

- Explain Streamlit frontend → Requests HTTP client → FastAPI backend → SQLite database.
- Clarify that all database operations happen through the backend API.
5. Project Folder Structure

- Show the actual important folders and files.
6. Installation and Setup (Windows)

- Clone the repository (use a placeholder repository URL).
- Create and activate a virtual environment.
- Install dependencies using `pip install -r requirements.txt`.
- Initialize the database using the correct existing command.
7. How to Run

- Explain how to start the FastAPI backend in one terminal.
- Explain how to start Streamlit in another terminal.
- Include the correct local URLs.
8. API Endpoints

- Document the actual implemented company, registration, dashboard, health, and database health endpoints.
- Include HTTP methods and short descriptions.
9. Eligibility Calculation

- CGPA greater than or equal to minimum CGPA = Eligible.
- CGPA below minimum CGPA = Not Eligible.
- Explain that changing a company's minimum CGPA recalculates linked registration statuses.
10. Database Design

- Explain the companies and registrations tables.
- Mention primary keys, foreign keys, unique constraints, and CGPA validation.
11. Documentation Files

- Explain docs/database_design.md, docs/prompts.md, docs/error_log.md, and docs/fixes.md.
12. Future Improvements

- Mention only reasonable possible future enhancements, clearly marked as planned and not currently implemented.
Keep the README professional, clear, and suitable for a college project submission.

Append this exact prompt to `docs/prompts.md` with the date and purpose, following its existing format.

Do not modify application code or other documentation files. Show the complete generated README.md.
```

</details>
