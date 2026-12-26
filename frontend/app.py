"""Streamlit entry point for the Placement Drive Registration Portal."""

import streamlit as st

from api_client import (
    check_backend_connectivity,
    create_company,
    create_registration,
    delete_company,
    fetch_all_companies,
    fetch_dashboard_summary,
    fetch_registrations,
    update_company,
    update_registration,
    delete_registration,
)


PAGE_TITLE = "Placement Drive Registration Portal"


def show_dashboard() -> None:
    """Display backend status and the latest placement dashboard totals."""

    st.subheader("Dashboard")
    st.caption("A quick overview of placement companies and student registrations.")

    # Clicking the button reruns this page, which fetches fresh API data.
    st.button("Refresh dashboard", help="Reload the latest statistics from the backend.")

    _, connectivity_error = check_backend_connectivity()
    if connectivity_error:
        st.error(f"Could not connect to the backend: {connectivity_error}")
        st.info("Check that the FastAPI server is running at http://127.0.0.1:8000.")
        return

    st.success("Backend is connected.")

    summary, summary_error = fetch_dashboard_summary()
    if summary_error:
        st.error(f"Could not load dashboard statistics: {summary_error}")
        return

    if not isinstance(summary, dict):
        st.error("The backend returned dashboard data in an unexpected format.")
        return

    statistic_keys = (
        "total_companies",
        "total_registrations",
        "eligible_count",
        "not_eligible_count",
        "registered_count",
    )
    try:
        values = [int(summary[key]) for key in statistic_keys]
    except (KeyError, TypeError, ValueError):
        st.error("The backend response is missing valid dashboard statistics.")
        return

    labels = (
        "Total Companies",
        "Total Registrations",
        "Eligible Students",
        "Not Eligible Students",
        "Registered Students",
    )
    columns = st.columns(5)
    for column, label, value in zip(columns, labels, values):
        column.metric(label, value)


def show_company_management() -> None:
    """Display, create, update, and delete companies through the API client."""

    st.subheader("Company Management")
    st.caption("View and maintain placement companies and their minimum CGPA.")

    success_message = st.session_state.pop("company_action_success", None)
    if success_message:
        st.success(success_message)

    companies, error = fetch_all_companies()
    if error:
        st.error(f"Could not load companies: {error}")
        return
    if not isinstance(companies, list):
        st.error("The backend returned company data in an unexpected format.")
        return

    required_fields = {"company_id", "company_name", "min_cgpa"}
    if any(
        not isinstance(company, dict) or not required_fields.issubset(company)
        for company in companies
    ):
        st.error("The backend returned a company record with missing fields.")
        return

    st.markdown("### All Companies")
    if companies:
        company_rows = [
            {
                "Company ID": company["company_id"],
                "Company Name": company["company_name"],
                "Minimum CGPA": company["min_cgpa"],
            }
            for company in companies
        ]
        st.dataframe(company_rows, use_container_width=True, hide_index=True)
    else:
        st.info("No companies have been added yet.")

    st.markdown("### Add a Company")
    with st.form("create_company_form"):
        new_company_name = st.text_input("Company Name")
        new_min_cgpa = st.number_input(
            "Minimum CGPA (0-10)",
            min_value=0.0,
            max_value=10.0,
            value=0.0,
            step=0.1,
            format="%.2f",
        )
        create_submitted = st.form_submit_button("Create Company")

    if create_submitted:
        if not new_company_name.strip():
            st.error("Company name must not be empty.")
        else:
            created_company, error = create_company(
                {
                    "company_name": new_company_name,
                    "min_cgpa": new_min_cgpa,
                }
            )
            if error:
                st.error(f"Could not create company: {error}")
            else:
                created_name = (
                    created_company.get("company_name", new_company_name)
                    if isinstance(created_company, dict)
                    else new_company_name
                )
                st.session_state["company_action_success"] = (
                    f"Company '{created_name}' was created successfully."
                )
                st.rerun()

    if not companies:
        return

    company_options = {
        f"{company['company_name']} (ID: {company['company_id']})": company
        for company in companies
    }

    st.markdown("### Edit a Company")
    selected_edit_label = st.selectbox(
        "Select a company to edit",
        list(company_options),
        key="edit_company_selection",
    )
    selected_company = company_options[selected_edit_label]
    selected_company_id = selected_company["company_id"]

    with st.form("edit_company_form"):
        edited_company_name = st.text_input(
            "Company Name",
            value=selected_company["company_name"],
            key=f"edit_company_name_{selected_company_id}",
        )
        edited_min_cgpa = st.number_input(
            "Minimum CGPA (0-10)",
            min_value=0.0,
            max_value=10.0,
            value=float(selected_company["min_cgpa"]),
            step=0.1,
            format="%.2f",
            key=f"edit_company_cgpa_{selected_company_id}",
        )
        update_submitted = st.form_submit_button("Save Changes")

    if update_submitted:
        if not edited_company_name.strip():
            st.error("Company name must not be empty.")
        else:
            updated_company, error = update_company(
                selected_company_id,
                {
                    "company_name": edited_company_name,
                    "min_cgpa": edited_min_cgpa,
                },
            )
            if error:
                st.error(f"Could not update company: {error}")
            else:
                updated_name = (
                    updated_company.get("company_name", edited_company_name)
                    if isinstance(updated_company, dict)
                    else edited_company_name
                )
                st.session_state["company_action_success"] = (
                    f"Company '{updated_name}' was updated successfully."
                )
                st.rerun()

    st.markdown("### Delete a Company")
    with st.form("delete_company_form"):
        selected_delete_label = st.selectbox(
            "Select a company to delete",
            list(company_options),
            key="delete_company_selection",
        )
        confirm_delete = st.checkbox(
            "I confirm that I want to delete this company."
        )
        delete_submitted = st.form_submit_button("Delete Company")

    if delete_submitted:
        if not confirm_delete:
            st.warning("Confirm the deletion before continuing.")
        else:
            company_to_delete = company_options[selected_delete_label]
            deleted_company, error = delete_company(
                company_to_delete["company_id"]
            )
            if error:
                st.error(f"Could not delete company: {error}")
            else:
                message = (
                    deleted_company.get(
                        "message",
                        "Company was deleted successfully.",
                    )
                    if isinstance(deleted_company, dict)
                    else "Company was deleted successfully."
                )
                st.session_state["company_action_success"] = message
                st.rerun()


def show_add_registration() -> None:
    """Create a student registration through the FastAPI client."""

    st.subheader("Add Registration")
    st.caption("Enter the student's details and select a placement company.")

    companies, error = fetch_all_companies()
    if error:
        st.error(f"Could not load companies: {error}")
        return
    if not isinstance(companies, list):
        st.error("The backend returned company data in an unexpected format.")
        return
    if not companies:
        st.info("No companies are available. Add a company before registering a student.")
        return

    required_fields = {"company_id", "company_name"}
    if any(
        not isinstance(company, dict) or not required_fields.issubset(company)
        for company in companies
    ):
        st.error("The backend returned a company record with missing fields.")
        return

    company_options = {
        f"{company['company_name']} (ID: {company['company_id']})": company[
            "company_id"
        ]
        for company in companies
    }

    with st.form("add_registration_form"):
        student_usn = st.text_input("Student USN")
        student_name = st.text_input("Student Name")
        selected_company = st.selectbox(
            "Company",
            list(company_options),
        )
        cgpa = st.number_input(
            "CGPA (0-10)",
            min_value=0.0,
            max_value=10.0,
            value=0.0,
            step=0.1,
            format="%.2f",
        )
        branch = st.text_input("Branch")
        submitted = st.form_submit_button("Submit Registration")

    if not submitted:
        return

    text_fields = {
        "Student USN": student_usn,
        "Student Name": student_name,
        "Branch": branch,
    }
    empty_fields = [
        label for label, value in text_fields.items() if not value.strip()
    ]
    if empty_fields:
        st.error(
            "Please enter a non-empty value for: "
            + ", ".join(empty_fields)
            + "."
        )
        return

    registration, error = create_registration(
        {
            "student_usn": student_usn.strip(),
            "student_name": student_name.strip(),
            "company_id": company_options[selected_company],
            "cgpa": cgpa,
            "branch": branch.strip(),
        }
    )
    if error:
        st.error(f"Could not create registration: {error}")
        return
    if not isinstance(registration, dict):
        st.error("The backend returned registration data in an unexpected format.")
        return

    status = registration.get("status")
    if status not in {"Eligible", "Not Eligible"}:
        st.error("The backend did not return a valid calculated registration status.")
        return

    st.success(
        f"Registration {registration.get('registration_id', '')} was created successfully."
    )
    st.info(f"Calculated registration status: {status}")


def show_manage_registrations() -> None:
    """Search, update, and delete student registrations through the API client."""

    st.subheader("Manage Registrations")
    st.caption("Search registration records and manage their details.")

    success_message = st.session_state.pop("registration_action_success", None)
    if success_message:
        st.success(success_message)

    companies, company_error = fetch_all_companies()
    company_filter_options = {"All companies": None}
    available_companies = []
    if company_error:
        st.warning(f"Could not load companies for the filter: {company_error}")
    elif isinstance(companies, list):
        for company in companies:
            if (
                isinstance(company, dict)
                and "company_id" in company
                and "company_name" in company
            ):
                available_companies.append(company)
                label = f"{company['company_name']} (ID: {company['company_id']})"
                company_filter_options[label] = company["company_id"]
    else:
        st.warning("The backend returned company data in an unexpected format.")

    st.markdown("### Search and Filter")
    filter_columns = st.columns(5)
    student_usn_filter = filter_columns[0].text_input("Student USN")
    student_name_filter = filter_columns[1].text_input("Student Name")
    selected_company_filter = filter_columns[2].selectbox(
        "Company",
        list(company_filter_options),
    )
    branch_filter = filter_columns[3].text_input("Branch")
    status_filter = filter_columns[4].selectbox(
        "Registration Status",
        ("All statuses", "Registered", "Eligible", "Not Eligible"),
    )

    active_filters = {}
    if student_usn_filter.strip():
        active_filters["student_usn"] = student_usn_filter.strip()
    if student_name_filter.strip():
        active_filters["student_name"] = student_name_filter.strip()
    selected_company_id = company_filter_options[selected_company_filter]
    if selected_company_id is not None:
        active_filters["company_id"] = selected_company_id
    if branch_filter.strip():
        active_filters["branch"] = branch_filter.strip()
    if status_filter != "All statuses":
        active_filters["status"] = status_filter

    registrations, error = fetch_registrations(**active_filters)
    if error:
        st.error(f"Could not load registrations: {error}")
        return
    if not isinstance(registrations, list):
        st.error("The backend returned registration data in an unexpected format.")
        return

    required_fields = {
        "registration_id",
        "student_usn",
        "student_name",
        "company_id",
        "company_name",
        "cgpa",
        "branch",
        "status",
    }
    if any(
        not isinstance(registration, dict)
        or not required_fields.issubset(registration)
        for registration in registrations
    ):
        st.error("The backend returned a registration record with missing fields.")
        return

    st.markdown("### Student Registrations")
    if not registrations:
        st.info("No registrations match the selected search and filters.")
        return

    registration_rows = [
        {
            "Registration ID": registration["registration_id"],
            "Student USN": registration["student_usn"],
            "Student Name": registration["student_name"],
            "Company": registration["company_name"],
            "Company ID": registration["company_id"],
            "CGPA": registration["cgpa"],
            "Branch": registration["branch"],
            "Status": registration["status"],
        }
        for registration in registrations
    ]
    st.dataframe(registration_rows, width="stretch", hide_index=True)

    registration_options = {
        (
            f"{registration['student_usn']} | {registration['student_name']} | "
            f"{registration['company_name']} (Registration ID: "
            f"{registration['registration_id']})"
        ): registration
        for registration in registrations
    }

    st.markdown("### Edit a Registration")
    selected_edit_label = st.selectbox(
        "Select a registration to edit",
        list(registration_options),
        key="edit_registration_selection",
    )
    selected_registration = registration_options[selected_edit_label]
    selected_registration_id = selected_registration["registration_id"]

    edit_company_options = {
        f"{company['company_name']} (ID: {company['company_id']})": company[
            "company_id"
        ]
        for company in available_companies
    }
    current_company_label = (
        f"{selected_registration['company_name']} "
        f"(ID: {selected_registration['company_id']})"
    )
    if current_company_label not in edit_company_options:
        edit_company_options[current_company_label] = selected_registration[
            "company_id"
        ]
    edit_company_labels = list(edit_company_options)
    current_company_index = edit_company_labels.index(current_company_label)

    with st.form("edit_registration_form"):
        edited_student_usn = st.text_input(
            "Student USN",
            value=selected_registration["student_usn"],
            key=f"edit_registration_usn_{selected_registration_id}",
        )
        edited_student_name = st.text_input(
            "Student Name",
            value=selected_registration["student_name"],
            key=f"edit_registration_name_{selected_registration_id}",
        )
        edited_company_label = st.selectbox(
            "Company",
            edit_company_labels,
            index=current_company_index,
            key=f"edit_registration_company_{selected_registration_id}",
        )
        edited_cgpa = st.number_input(
            "CGPA (0-10)",
            min_value=0.0,
            max_value=10.0,
            value=float(selected_registration["cgpa"]),
            step=0.1,
            format="%.2f",
            key=f"edit_registration_cgpa_{selected_registration_id}",
        )
        edited_branch = st.text_input(
            "Branch",
            value=selected_registration["branch"],
            key=f"edit_registration_branch_{selected_registration_id}",
        )
        update_submitted = st.form_submit_button("Save Registration Changes")

    if update_submitted:
        text_fields = {
            "Student USN": edited_student_usn,
            "Student Name": edited_student_name,
            "Branch": edited_branch,
        }
        empty_fields = [
            label for label, value in text_fields.items() if not value.strip()
        ]
        if empty_fields:
            st.error(
                "Please enter a non-empty value for: "
                + ", ".join(empty_fields)
                + "."
            )
        else:
            updated_registration, error = update_registration(
                selected_registration_id,
                {
                    "student_usn": edited_student_usn.strip(),
                    "student_name": edited_student_name.strip(),
                    "company_id": edit_company_options[edited_company_label],
                    "cgpa": edited_cgpa,
                    "branch": edited_branch.strip(),
                },
            )
            if error:
                st.error(f"Could not update registration: {error}")
            elif not isinstance(updated_registration, dict):
                st.error("The backend returned updated data in an unexpected format.")
            else:
                updated_status = updated_registration.get("status")
                if updated_status not in {"Eligible", "Not Eligible"}:
                    st.error(
                        "The backend did not return a valid calculated "
                        "registration status."
                    )
                else:
                    st.session_state["registration_action_success"] = (
                        f"Registration {selected_registration_id} updated "
                        f"successfully. Calculated status: {updated_status}."
                    )
                    st.rerun()

    st.markdown("### Delete a Registration")
    selected_delete_label = st.selectbox(
        "Select a registration to delete",
        list(registration_options),
        key="delete_registration_selection",
    )
    registration_to_delete = registration_options[selected_delete_label]
    with st.form("delete_registration_form"):
        confirm_delete = st.checkbox(
            "I confirm that I want to delete this registration."
        )
        delete_submitted = st.form_submit_button("Delete Registration")

    if delete_submitted:
        if not confirm_delete:
            st.warning("Confirm the deletion before continuing.")
        else:
            deleted_registration, error = delete_registration(
                registration_to_delete["registration_id"]
            )
            if error:
                st.error(f"Could not delete registration: {error}")
            else:
                success_message = (
                    deleted_registration.get(
                        "message",
                        "Registration deleted successfully.",
                    )
                    if isinstance(deleted_registration, dict)
                    else "Registration deleted successfully."
                )
                st.session_state["registration_action_success"] = success_message
                st.rerun()


st.set_page_config(page_title=PAGE_TITLE, layout="wide")

st.title(PAGE_TITLE)
st.caption(
    "Manage placement drive information and monitor student registration outcomes."
)

with st.sidebar:
    st.header("Navigation")
    selected_page = st.radio(
        "Choose a page",
        (
            "Dashboard",
            "Company Management",
            "Add Registration",
            "Manage Registrations",
        ),
        label_visibility="collapsed",
    )

if selected_page == "Dashboard":
    show_dashboard()
elif selected_page == "Company Management":
    show_company_management()
elif selected_page == "Add Registration":
    show_add_registration()
elif selected_page == "Manage Registrations":
    show_manage_registrations()
else:
    st.header(selected_page)
    st.info("Coming soon")
