"""FastAPI application entry point for the Placement Drive Registration Portal."""

import sqlite3
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from .database import get_database_connection


class CompanyCreate(BaseModel):
    """Validate the company details sent to the create-company endpoint."""

    company_name: str
    min_cgpa: float = Field(..., ge=0, le=10)

    @field_validator("company_name")
    def trim_and_validate_company_name(cls, value: str) -> str:
        """Remove surrounding spaces and reject an empty company name."""

        cleaned_name = value.strip()
        if not cleaned_name:
            raise ValueError("Company name must not be empty")
        return cleaned_name


class CompanyUpdate(BaseModel):
    """Validate the replacement details for an existing company."""

    company_name: str
    min_cgpa: float = Field(..., ge=0, le=10)

    @field_validator("company_name")
    def trim_and_validate_company_name(cls, value: str) -> str:
        """Remove surrounding spaces and reject an empty company name."""

        cleaned_name = value.strip()
        if not cleaned_name:
            raise ValueError("Company name must not be empty")
        return cleaned_name


class RegistrationCreate(BaseModel):
    """Validate the student and company details for a registration."""

    student_usn: str
    student_name: str
    company_id: int = Field(..., gt=0)
    cgpa: float = Field(..., ge=0, le=10)
    branch: str

    @field_validator("student_usn", "student_name", "branch")
    def trim_and_validate_required_text(cls, value: str) -> str:
        """Trim required text and reject empty or whitespace-only values."""

        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError("This field must not be empty or whitespace-only")
        return cleaned_value


# Create the FastAPI application and give it a clear title in API documentation.
app = FastAPI(title="Placement Drive Registration Portal API")


@app.get("/")
def read_root() -> dict[str, str]:
    """Return a welcome message for visitors to the API."""

    return {"message": "Welcome to the Placement Drive Registration Portal API"}


@app.get("/health")
def health_check() -> dict[str, str]:
    """Return a simple response showing that the API is running."""

    return {"status": "running"}


@app.get("/db-health")
def database_health_check() -> dict[str, str]:
    """Check that the application can run a simple query against SQLite."""

    connection = None

    try:
        # A successful SELECT 1 confirms that SQLite can answer a query.
        connection = get_database_connection()
        connection.execute("SELECT 1")
        return {"status": "success", "message": "Database connectivity is successful"}
    except sqlite3.Error as error:
        # Give API clients a clear server error without exposing database details.
        raise HTTPException(
            status_code=500,
            detail="Database connectivity check failed",
        ) from error
    finally:
        # Close the connection even when the query fails.
        if connection is not None:
            connection.close()


@app.get("/companies/")
def list_companies() -> list[dict[str, int | str | float]]:
    """Return all companies, or an empty list when none are stored."""

    connection = None

    try:
        connection = get_database_connection()
        rows = connection.execute(
            """
            SELECT company_id, company_name, min_cgpa
            FROM companies
            ORDER BY company_id
            """
        ).fetchall()
        return [
            {
                "company_id": row[0],
                "company_name": row[1],
                "min_cgpa": row[2],
            }
            for row in rows
        ]
    except sqlite3.Error as error:
        # Keep internal database details out of the API response.
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve companies",
        ) from error
    finally:
        if connection is not None:
            connection.close()


@app.post("/companies/", status_code=201)
def create_company(company: CompanyCreate) -> dict[str, int | str | float]:
    """Add a company and return its database ID and saved details."""

    connection = None

    try:
        connection = get_database_connection()
        # Trim again here so the exact value inserted is always normalized.
        company_name = company.company_name.strip()
        cursor = connection.execute(
            """
            INSERT INTO companies (company_name, min_cgpa)
            VALUES (?, ?)
            """,
            (company_name, company.min_cgpa),
        )
        company_id = cursor.lastrowid
        connection.commit()

        return {
            "company_id": company_id,
            "company_name": company_name,
            "min_cgpa": company.min_cgpa,
        }
    except sqlite3.IntegrityError as error:
        if connection is not None:
            connection.rollback()

        if "UNIQUE constraint failed: companies.company_name" in str(error):
            raise HTTPException(
                status_code=409,
                detail="A company with this name already exists",
            ) from error
        raise HTTPException(
            status_code=500,
            detail="Could not save the company",
        ) from error
    except sqlite3.Error as error:
        if connection is not None:
            connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save the company",
        ) from error
    finally:
        if connection is not None:
            connection.close()


@app.put("/companies/{company_id}")
def update_company(
    company_id: int,
    company: CompanyUpdate,
) -> dict[str, int | str | float]:
    """Update an existing company and return its saved details."""

    connection = None

    try:
        connection = get_database_connection()
        existing_company = connection.execute(
            "SELECT company_id FROM companies WHERE company_id = ?",
            (company_id,),
        ).fetchone()

        if existing_company is None:
            raise HTTPException(status_code=404, detail="Company not found")

        company_name = company.company_name.strip()
        duplicate = connection.execute(
            """
            SELECT company_id
            FROM companies
            WHERE company_name = ? AND company_id != ?
            """,
            (company_name, company_id),
        ).fetchone()
        if duplicate is not None:
            raise HTTPException(
                status_code=409,
                detail="A company with this name already exists",
            )

        connection.execute(
            """
            UPDATE companies
            SET company_name = ?, min_cgpa = ?
            WHERE company_id = ?
            """,
            (company_name, company.min_cgpa, company_id),
        )
        # Keep linked registration statuses consistent with the company's new threshold.
        connection.execute(
            """
            UPDATE registrations
            SET status = CASE
                WHEN cgpa >= ? THEN 'Eligible'
                ELSE 'Not Eligible'
            END
            WHERE company_id = ?
            """,
            (company.min_cgpa, company_id),
        )
        connection.commit()

        return {
            "company_id": company_id,
            "company_name": company_name,
            "min_cgpa": company.min_cgpa,
        }
    except sqlite3.IntegrityError as error:
        if connection is not None:
            connection.rollback()

        if "UNIQUE constraint failed: companies.company_name" in str(error):
            raise HTTPException(
                status_code=409,
                detail="A company with this name already exists",
            ) from error
        raise HTTPException(
            status_code=500,
            detail="Could not update the company",
        ) from error
    except sqlite3.Error as error:
        if connection is not None:
            connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update the company",
        ) from error
    finally:
        if connection is not None:
            connection.close()


@app.delete("/companies/{company_id}")
def delete_company(company_id: int) -> dict[str, int | str]:
    """Delete an unreferenced company and report the result."""

    connection = None

    try:
        connection = get_database_connection()
        existing_company = connection.execute(
            "SELECT company_id FROM companies WHERE company_id = ?",
            (company_id,),
        ).fetchone()

        if existing_company is None:
            raise HTTPException(status_code=404, detail="Company not found")

        connection.execute(
            "DELETE FROM companies WHERE company_id = ?",
            (company_id,),
        )
        connection.commit()

        return {
            "company_id": company_id,
            "message": "Company deleted successfully",
        }
    except sqlite3.IntegrityError as error:
        if connection is not None:
            connection.rollback()

        if "FOREIGN KEY constraint failed" in str(error):
            raise HTTPException(
                status_code=409,
                detail="Cannot delete this company because student registrations are linked to it",
            ) from error
        raise HTTPException(
            status_code=500,
            detail="Could not delete the company",
        ) from error
    except sqlite3.Error as error:
        if connection is not None:
            connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not delete the company",
        ) from error
    finally:
        if connection is not None:
            connection.close()


@app.post("/registrations/", status_code=201)
def create_registration(
    registration: RegistrationCreate,
) -> dict[str, int | str | float]:
    """Create a student registration and calculate its eligibility status."""

    connection = None

    try:
        connection = get_database_connection()
        company = connection.execute(
            "SELECT company_id, min_cgpa FROM companies WHERE company_id = ?",
            (registration.company_id,),
        ).fetchone()

        if company is None:
            raise HTTPException(status_code=404, detail="Company not found")

        # Determine eligibility from the company's current minimum CGPA.
        status = (
            "Eligible"
            if registration.cgpa >= company[1]
            else "Not Eligible"
        )
        cursor = connection.execute(
            """
            INSERT INTO registrations (
                student_usn,
                student_name,
                company_id,
                cgpa,
                branch,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                registration.student_usn,
                registration.student_name,
                registration.company_id,
                registration.cgpa,
                registration.branch,
                status,
            ),
        )
        registration_id = cursor.lastrowid
        connection.commit()

        return {
            "registration_id": registration_id,
            "student_usn": registration.student_usn,
            "student_name": registration.student_name,
            "company_id": registration.company_id,
            "cgpa": registration.cgpa,
            "branch": registration.branch,
            "status": status,
        }
    except sqlite3.IntegrityError as error:
        if connection is not None:
            connection.rollback()

        if (
            "UNIQUE constraint failed: registrations.student_usn, "
            "registrations.company_id"
        ) in str(error):
            raise HTTPException(
                status_code=409,
                detail="This student is already registered for this company",
            ) from error
        raise HTTPException(
            status_code=500,
            detail="Could not create the registration",
        ) from error
    except sqlite3.Error as error:
        if connection is not None:
            connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create the registration",
        ) from error
    finally:
        if connection is not None:
            connection.close()


@app.get("/registrations/")
def list_registrations(
    student_usn: str | None = None,
    student_name: str | None = None,
    company_id: int | None = None,
    branch: str | None = None,
    status: Literal["Registered", "Eligible", "Not Eligible"] | None = None,
) -> list[dict[str, int | str | float]]:
    """Return registrations, optionally searching and filtering their fields."""

    connection = None

    try:
        connection = get_database_connection()
        conditions = []
        parameters = []

        # Text filters use case-insensitive partial matching.
        if student_usn is not None:
            conditions.append("LOWER(registrations.student_usn) LIKE LOWER(?)")
            parameters.append(f"%{student_usn}%")
        if student_name is not None:
            conditions.append("LOWER(registrations.student_name) LIKE LOWER(?)")
            parameters.append(f"%{student_name}%")
        if company_id is not None:
            conditions.append("registrations.company_id = ?")
            parameters.append(company_id)
        if branch is not None:
            conditions.append("LOWER(registrations.branch) LIKE LOWER(?)")
            parameters.append(f"%{branch}%")
        if status is not None:
            conditions.append("registrations.status = ?")
            parameters.append(status)

        query = """
            SELECT
                registrations.registration_id,
                registrations.student_usn,
                registrations.student_name,
                registrations.company_id,
                companies.company_name,
                registrations.cgpa,
                registrations.branch,
                registrations.status
            FROM registrations
            JOIN companies
                ON registrations.company_id = companies.company_id
            """
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY registrations.registration_id"

        rows = connection.execute(query, parameters).fetchall()
        return [
            {
                "registration_id": row[0],
                "student_usn": row[1],
                "student_name": row[2],
                "company_id": row[3],
                "company_name": row[4],
                "cgpa": row[5],
                "branch": row[6],
                "status": row[7],
            }
            for row in rows
        ]
    except sqlite3.Error as error:
        if connection is not None:
            connection.rollback()
        # Return a useful API message without exposing internal database details.
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve registrations",
        ) from error
    finally:
        if connection is not None:
            connection.close()


@app.put("/registrations/{registration_id}")
def update_registration(
    registration_id: int,
    registration: RegistrationCreate,
) -> dict[str, int | str | float]:
    """Update registration details and recalculate eligibility."""

    connection = None

    try:
        connection = get_database_connection()
        existing_registration = connection.execute(
            "SELECT registration_id FROM registrations WHERE registration_id = ?",
            (registration_id,),
        ).fetchone()
        if existing_registration is None:
            raise HTTPException(status_code=404, detail="Registration not found")

        company = connection.execute(
            "SELECT min_cgpa FROM companies WHERE company_id = ?",
            (registration.company_id,),
        ).fetchone()
        if company is None:
            raise HTTPException(status_code=404, detail="Company not found")

        duplicate = connection.execute(
            """
            SELECT registration_id
            FROM registrations
            WHERE student_usn = ?
                AND company_id = ?
                AND registration_id != ?
            """,
            (
                registration.student_usn,
                registration.company_id,
                registration_id,
            ),
        ).fetchone()
        if duplicate is not None:
            raise HTTPException(
                status_code=409,
                detail="This student is already registered for this company",
            )

        # Eligibility is based on the selected company's current minimum CGPA.
        status = (
            "Eligible"
            if registration.cgpa >= company[0]
            else "Not Eligible"
        )
        connection.execute(
            """
            UPDATE registrations
            SET student_usn = ?,
                student_name = ?,
                company_id = ?,
                cgpa = ?,
                branch = ?,
                status = ?
            WHERE registration_id = ?
            """,
            (
                registration.student_usn,
                registration.student_name,
                registration.company_id,
                registration.cgpa,
                registration.branch,
                status,
                registration_id,
            ),
        )
        connection.commit()

        return {
            "registration_id": registration_id,
            "student_usn": registration.student_usn,
            "student_name": registration.student_name,
            "company_id": registration.company_id,
            "cgpa": registration.cgpa,
            "branch": registration.branch,
            "status": status,
        }
    except sqlite3.IntegrityError as error:
        if connection is not None:
            connection.rollback()

        if (
            "UNIQUE constraint failed: registrations.student_usn, "
            "registrations.company_id"
        ) in str(error):
            raise HTTPException(
                status_code=409,
                detail="This student is already registered for this company",
            ) from error
        raise HTTPException(
            status_code=500,
            detail="Could not update the registration",
        ) from error
    except sqlite3.Error as error:
        if connection is not None:
            connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update the registration",
        ) from error
    finally:
        if connection is not None:
            connection.close()


@app.delete("/registrations/{registration_id}")
def delete_registration(registration_id: int) -> dict[str, int | str]:
    """Delete an existing registration and return a confirmation."""

    connection = None

    try:
        connection = get_database_connection()
        existing_registration = connection.execute(
            "SELECT registration_id FROM registrations WHERE registration_id = ?",
            (registration_id,),
        ).fetchone()
        if existing_registration is None:
            raise HTTPException(status_code=404, detail="Registration not found")

        connection.execute(
            "DELETE FROM registrations WHERE registration_id = ?",
            (registration_id,),
        )
        connection.commit()

        return {
            "registration_id": registration_id,
            "message": "Registration deleted successfully",
        }
    except sqlite3.Error as error:
        if connection is not None:
            connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not delete the registration",
        ) from error
    finally:
        if connection is not None:
            connection.close()


@app.get("/dashboard/summary")
def dashboard_summary() -> dict[str, int]:
    """Return company and registration totals grouped by registration status."""

    connection = None

    try:
        connection = get_database_connection()
        total_companies = connection.execute(
            "SELECT COUNT(*) FROM companies"
        ).fetchone()[0]
        registration_counts = connection.execute(
            """
            SELECT
                COUNT(*),
                COUNT(CASE WHEN status = 'Eligible' THEN 1 END),
                COUNT(CASE WHEN status = 'Not Eligible' THEN 1 END),
                COUNT(CASE WHEN status = 'Registered' THEN 1 END)
            FROM registrations
            """
        ).fetchone()

        return {
            "total_companies": total_companies,
            "total_registrations": registration_counts[0],
            "eligible_count": registration_counts[1],
            "not_eligible_count": registration_counts[2],
            "registered_count": registration_counts[3],
        }
    except sqlite3.Error as error:
        if connection is not None:
            connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve dashboard summary",
        ) from error
    finally:
        if connection is not None:
            connection.close()
