# Database Design

## 1. Database Overview

The Placement Drive Registration Portal will use SQLite as its database. The database file will be named `placement.db`.

This document describes the database design for **PHASE 2** only. It does not create the database or add Python application code. All future database operations must be performed through the FastAPI backend. The Streamlit frontend must call FastAPI through HTTP requests and must not access SQLite directly.

The design has two main tables:

1. `companies`: stores placement companies and each company's minimum CGPA.
2. `registrations`: stores a student's registration for a company.

## 2. Table Structures

### 2.1 `companies`

| Column | SQLite type | Constraints |
|---|---|---|
| `company_id` | `INTEGER` | `PRIMARY KEY` |
| `company_name` | `TEXT` | `NOT NULL`, `UNIQUE` |
| `min_cgpa` | `REAL` | `NOT NULL`, `CHECK (min_cgpa >= 0 AND min_cgpa <= 10)` |

```sql
CREATE TABLE companies (
    company_id INTEGER PRIMARY KEY,
    company_name TEXT NOT NULL UNIQUE,
    min_cgpa REAL NOT NULL
        CHECK (min_cgpa >= 0 AND min_cgpa <= 10)
);
```

#### Column Descriptions

- `company_id`: unique internal number for one company.
- `company_name`: the company's name. `UNIQUE` prevents two company rows with the same name.
- `min_cgpa`: the minimum CGPA required by that company. It must be from 0 to 10.

### 2.2 `registrations`

| Column | SQLite type | Constraints |
|---|---|---|
| `registration_id` | `INTEGER` | `PRIMARY KEY` |
| `student_usn` | `TEXT` | `NOT NULL` |
| `company_id` | `INTEGER` | `NOT NULL`, `FOREIGN KEY` |
| `cgpa` | `REAL` | `NOT NULL`, `CHECK (cgpa >= 0 AND cgpa <= 10)` |
| `branch` | `TEXT` | `NOT NULL` |
| `status` | `TEXT` | `NOT NULL`, `CHECK (status IN ('Registered', 'Eligible', 'Not Eligible'))` |

```sql
CREATE TABLE registrations (
    registration_id INTEGER PRIMARY KEY,
    student_usn TEXT NOT NULL,
    company_id INTEGER NOT NULL,
    cgpa REAL NOT NULL
        CHECK (cgpa >= 0 AND cgpa <= 10),
    branch TEXT NOT NULL,
    status TEXT NOT NULL
        CHECK (status IN ('Registered', 'Eligible', 'Not Eligible')),
    UNIQUE (student_usn, company_id),
    FOREIGN KEY (company_id)
        REFERENCES companies(company_id)
);
```

#### Column Descriptions

- `registration_id`: unique internal number for one registration.
- `student_usn`: the student University Seat Number.
- `company_id`: the company selected for this registration. It must match a company in `companies`.
- `cgpa`: the student's CGPA for this registration. It must be from 0 to 10.
- `branch`: the student's branch.
- `status`: one of `Registered`, `Eligible`, or `Not Eligible`.

## 3. Primary and Foreign Keys

### Primary Keys

The `company_id` column is the primary key of `companies`. The `registration_id` column is the primary key of `registrations`. SQLite gives each integer primary key a unique, non-repeating row identifier.

### Foreign Key

`registrations.company_id` is a foreign key that references `companies.company_id`.

This foreign key means a registration cannot point to a company that does not exist. It also keeps company names and minimum CGPA values in one central place.

For example, if `company_id = 2` exists in `companies`, registrations may use `company_id = 2`. A registration cannot use `company_id = 999` if no company with that ID exists.

### Foreign-Key Enforcement

Defining a foreign key in a SQLite table is not enough by itself. SQLite foreign-key enforcement must be enabled for every database connection using:

```sql
PRAGMA foreign_keys = ON;
```

This command must be executed on each FastAPI database connection before data changes are performed. When enforcement is enabled, SQLite rejects an invalid `registrations.company_id` instead of allowing a registration to refer to a company that is missing. The application must also handle the resulting validation or database error and provide a clear response.

## 4. One-to-Many Relationship

One company can have many registrations.

- One row in `companies` is the parent row.
- Many rows in `registrations` are the child rows.
- Each registration belongs to exactly one company.

This is a **one-to-many** relationship:

```text
companies (one) ----< registrations (many)
              company_id
```

The link is `companies.company_id` to `registrations.company_id`. This avoids copying the company name or minimum CGPA into every registration row.

## 5. Constraints and Duplicate Prevention

The following constraints protect the data:

- `PRIMARY KEY` uniquely identifies each company and registration.
- `NOT NULL` prevents required values from being missing.
- `UNIQUE` on `company_name` prevents duplicate company names.
- `UNIQUE (student_usn, company_id)` prevents the same student from registering for the same company more than once.
- `CHECK` on `cgpa` prevents values outside the 0 to 10 range.
- `CHECK` on `min_cgpa` prevents company minimum CGPA values outside the 0 to 10 range.
- `CHECK` on `status` prevents invalid status text.
- `FOREIGN KEY` prevents a registration from referring to a missing company.

### Empty Value Validation

`NOT NULL` only prevents a column from containing SQL `NULL`. It does **not** prevent an empty string such as `""` or a whitespace-only string such as `"   "`.

FastAPI backend validation must therefore reject missing, empty, and whitespace-only values for:

- **Student USN**: for example, `"   "` must not be accepted.
- **Company name**: for example, `""` must not be accepted as a company name.
- **Branch**: for example, `"   "` must not be accepted.

The backend should check the trimmed value, so leading or trailing spaces do not make otherwise invalid input acceptable. It may store a cleaned text value after validation.

## 6. Eligibility Business Logic

Eligibility is calculated by comparing the student's CGPA in a registration with the selected company's `min_cgpa`:

```text
if registration.cgpa >= company.min_cgpa:
    status = "Eligible"
else:
    status = "Not Eligible"
```

The comparison is inclusive: a student whose CGPA exactly equals the company's minimum CGPA is **Eligible**.

The backend FastAPI application should perform this calculation when a registration is created or updated. For example, if a registration has CGPA `8.0` and the selected company has `min_cgpa = 7.5`, the calculated status is `Eligible`.

### Status Definitions

- **Registered**: reserved for a registration that is awaiting eligibility evaluation. It is the initial status assigned when a new registration is created, and it should normally change immediately after FastAPI evaluates the CGPA.
- **Eligible**: the student's CGPA is greater than or equal to the selected company's minimum CGPA.
- **Not Eligible**: the student's CGPA is lower than the selected company's minimum CGPA.

The status should not be entered freely in the frontend. FastAPI should control eligibility status so that it stays consistent with the stored CGPA and company minimum.

### Registration Status Workflow

The normal workflow for a new registration is:

1. FastAPI validates the USN, company selection, CGPA, and branch.
2. FastAPI initially assigns the status `Registered`.
3. FastAPI reads the minimum CGPA of the selected company.
4. FastAPI immediately compares the student's CGPA with that minimum.
5. FastAPI changes the status to `Eligible` if `cgpa >= min_cgpa`.
6. FastAPI changes the status to `Not Eligible` if `cgpa < min_cgpa`.

The `Registered` status should remain only for records that are temporarily awaiting evaluation, such as during an interrupted or explicitly pending workflow. It should not be treated as a final outcome in a normally completed registration.

Eligibility should be recalculated in these situations:

- when a registration is first created;
- when a registration's CGPA changes;
- when a registration's company selection changes; or
- when the selected company's `min_cgpa` changes.

When an existing registration is edited, the backend must update the relevant registration values and immediately recalculate the status using the currently stored company minimum CGPA. If the company change or CGPA change affects whether the student meets the threshold, the status must change accordingly.

## 7. Changing a Company's Minimum CGPA

If a company's `min_cgpa` changes after registrations have already been created, the existing registration records should not be deleted or recreated.

The backend should re-evaluate every registration belonging to that company using the new minimum:

1. Read all registrations where `company_id` matches the changed company.
2. Compare each registration's `cgpa` with the new `min_cgpa`.
3. Set the status to `Eligible` or `Not Eligible` as appropriate.

No registration should remain eligible or not eligible based on an outdated company threshold. The dashboard should then count the newly recalculated statuses.

## 7.1 Dashboard Status Counts

The dashboard must show and count registrations in all three statuses:

- number of `Registered` registrations;
- number of `Eligible` registrations; and
- number of `Not Eligible` registrations.

The counts should come from the registrations currently stored in SQLite. They must not be static values or frontend-only calculations. The FastAPI backend should provide the dashboard data, and the Streamlit frontend should display it after requesting it through HTTP.

## 8. Example Records

**All records in this section are clearly illustrative. The company names and CGPA values are sample design data, not real placement eligibility criteria.**

### Illustrative `companies` Records

| company_id | company_name | min_cgpa |
|---:|---|---:|
| 1 | Example Company A | 7.5 |
| 2 | Example Company B | 8.0 |

### Illustrative `registrations` Records

| registration_id | student_usn | company_id | cgpa | branch | status |
|---:|---|---:|---:|---|---|
| 1 | 1AB23CS001 | 1 | 8.2 | Computer Science | Eligible |
| 2 | 1AB23CS002 | 1 | 7.4 | Computer Science | Not Eligible |
| 3 | 1AB23EC001 | 2 | 8.0 | Electronics | Eligible |

The row for `1AB23EC001` is Eligible because 8.0 is greater than or equal to the illustrative minimum 8.0.

## 9. Important Design Decisions

- SQLite's `INTEGER PRIMARY KEY` is used for simple, unique numeric identifiers.
- `TEXT` is used for names, USNs, branches, and status values.
- `REAL` is used for CGPA values because CGPA is a decimal number.
- Company names and registration pairs are constrained to be unique.
- The duplicate registration rule uses `(student_usn, company_id)`, not only the USN, because a student may register for multiple different companies.
- Status values are restricted to the three required statuses.
- Eligibility is derived from stored CGPA and company threshold values rather than manually maintained as independent information.
- Foreign-key enforcement must be enabled with `PRAGMA foreign_keys = ON` on every database connection.
- `NOT NULL` constraints do not replace FastAPI validation of empty and whitespace-only text.
- New registrations are assigned `Registered` and immediately evaluated, while `Registered` remains reserved for records awaiting evaluation.
- CGPA edits, company-selection edits, and company minimum-CGPA edits require eligibility recalculation.
- The dashboard must report counts for `Registered`, `Eligible`, and `Not Eligible`.
- Changing a company's minimum CGPA should trigger a consistency update for existing registrations.
- The database file will not be created in this phase.
- API and frontend implementation is outside this phase and is not included in this document.
