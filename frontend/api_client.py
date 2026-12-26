"""HTTP helpers for communicating with the Placement Portal FastAPI backend."""

from typing import Any, Callable

import requests


BASE_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT = 5

ApiResult = tuple[Any | None, str | None]


def _http_error_message(response: requests.Response | None) -> str:
    """Create a helpful message from an unsuccessful API response."""

    if response is None:
        return "The backend returned an HTTP error without a response body."

    try:
        response_data = response.json()
    except ValueError:
        response_data = None

    if isinstance(response_data, dict) and response_data.get("detail"):
        detail = response_data["detail"]
    else:
        detail = response.text.strip()

    if detail:
        return f"Backend returned HTTP {response.status_code}: {detail}"
    return f"Backend returned HTTP {response.status_code}."


def _request_json(
    request_method: Callable[..., requests.Response],
    endpoint: str,
    *,
    payload: dict[str, Any] | None = None,
    params: dict[str, Any] | None = None,
) -> ApiResult:
    """Send an HTTP request and return either decoded data or a useful error."""

    request_options: dict[str, Any] = {"timeout": REQUEST_TIMEOUT}
    if payload is not None:
        request_options["json"] = payload
    if params:
        request_options["params"] = params

    try:
        response = request_method(f"{BASE_URL}{endpoint}", **request_options)
        response.raise_for_status()

        if not response.content:
            return {}, None
        return response.json(), None
    except requests.Timeout:
        return None, "The request timed out while contacting the backend."
    except requests.ConnectionError:
        return None, f"Could not connect to the backend at {BASE_URL}."
    except requests.HTTPError as error:
        return None, _http_error_message(error.response)
    except ValueError:
        return None, "The backend returned a response that was not valid JSON."
    except requests.RequestException as error:
        return None, f"The HTTP request failed: {error}"


def check_backend_connectivity() -> ApiResult:
    """Check that the FastAPI backend responds to its health endpoint."""

    return _request_json(requests.get, "/health")


def fetch_dashboard_summary() -> ApiResult:
    """Fetch registration and company totals for the dashboard."""

    return _request_json(requests.get, "/dashboard/summary")


def fetch_all_companies() -> ApiResult:
    """Fetch every company from the backend."""

    return _request_json(requests.get, "/companies/")


def create_company(company_data: dict[str, Any]) -> ApiResult:
    """Create a company by sending its fields as JSON."""

    return _request_json(requests.post, "/companies/", payload=company_data)


def update_company(company_id: int, company_data: dict[str, Any]) -> ApiResult:
    """Update a company's details by sending its fields as JSON."""

    return _request_json(
        requests.put,
        f"/companies/{company_id}",
        payload=company_data,
    )


def delete_company(company_id: int) -> ApiResult:
    """Delete a company through the backend."""

    return _request_json(requests.delete, f"/companies/{company_id}")


def fetch_registrations(
    student_usn: str | None = None,
    student_name: str | None = None,
    company_id: int | None = None,
    branch: str | None = None,
    status: str | None = None,
) -> ApiResult:
    """Fetch registrations, optionally applying search and filter values."""

    filters = {
        "student_usn": student_usn,
        "student_name": student_name,
        "company_id": company_id,
        "branch": branch,
        "status": status,
    }
    params = {
        name: value
        for name, value in filters.items()
        if value is not None and value != ""
    }
    return _request_json(requests.get, "/registrations/", params=params)


def create_registration(registration_data: dict[str, Any]) -> ApiResult:
    """Create a student registration by sending its fields as JSON."""

    return _request_json(
        requests.post,
        "/registrations/",
        payload=registration_data,
    )


def update_registration(
    registration_id: int,
    registration_data: dict[str, Any],
) -> ApiResult:
    """Update a registration by sending its fields as JSON."""

    return _request_json(
        requests.put,
        f"/registrations/{registration_id}",
        payload=registration_data,
    )


def delete_registration(registration_id: int) -> ApiResult:
    """Delete a student registration through the backend."""

    return _request_json(
        requests.delete,
        f"/registrations/{registration_id}",
    )
