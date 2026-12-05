
import time

import streamlit as st
import pandas as pd

from src.service import get_protected_customers
from src.audit import create_audit_table, log_access, view_audit_logs
from src.auth import authenticate_user, create_auth_table
from src.analytics import get_security_statistics, get_recent_activity


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="PrivacyShield",
    page_icon="🛡️",
    layout="wide"
)

SESSION_TIMEOUT = 600  # 10 minutes


# =====================================
# DATABASE INITIALIZATION
# =====================================

create_audit_table()
create_auth_table()


# =====================================
# SESSION INITIALIZATION
# =====================================

if "user" not in st.session_state:
    st.session_state.user = None

if "last_activity" not in st.session_state:
    st.session_state.last_activity = time.time()


# =====================================
# SESSION TIMEOUT CHECK
# =====================================

if st.session_state.user is not None:

    current_time = time.time()

    inactive_time = (
        current_time - st.session_state.last_activity
    )

    if inactive_time > SESSION_TIMEOUT:

        user = st.session_state.user

        log_access(
            user["username"],
            user["role"],
            "SESSION_TIMEOUT",
            "app_users",
            "SUCCESS"
        )

        st.session_state.user = None
        st.session_state.last_activity = current_time

        st.warning("Your session expired due to inactivity.")
        st.rerun()

    else:
        st.session_state.last_activity = current_time


# =====================================
# LOGIN PAGE
# =====================================

def login_page():

    st.title("🛡️ PrivacyShield")
    st.subheader("Employee Login")

    st.write(
        "Smart Data Masking System for PII Protection"
    )

    with st.form("login_form"):

        username = st.text_input("Employee Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button("Login")

        if submitted:

            if not username or not password:

                st.warning("Enter both username and password.")

            else:

                user = authenticate_user(
                    username,
                    password
                )

                if user:

                    st.session_state.user = user
                    st.session_state.last_activity = time.time()

                    log_access(
                        user["username"],
                        user["role"],
                        "LOGIN",
                        "app_users",
                        "SUCCESS"
                    )

                    st.success("Login successful!")
                    st.rerun()

                else:

                    log_access(
                        username,
                        "Unauthenticated",
                        "LOGIN",
                        "app_users",
                        "FAILED"
                    )

                    st.error(
                        "Invalid username or password, "
                        "or login temporarily locked."
                    )


# =====================================
# EMPLOYEE DASHBOARD
# =====================================

def dashboard():

    user = st.session_state.user

    employee_name = user["username"]
    role = user["role"]

    # HEADER
    st.title("🛡️ PrivacyShield")

    st.subheader(
        "Smart Data Masking System for PII Protection"
    )

    st.info(
        "Protecting sensitive banking information through "
        "role-based access control and dynamic data masking."
    )

    # =================================
    # EMPLOYEE PROFILE
    # =================================

    st.sidebar.header("Employee Profile")

    st.sidebar.write("Employee:", employee_name)
    st.sidebar.write("Role:", role)

    if st.sidebar.button("Logout"):

        log_access(
            employee_name,
            role,
            "LOGOUT",
            "app_users",
            "SUCCESS"
        )

        st.session_state.user = None
        st.session_state.last_activity = time.time()

        st.rerun()

    st.sidebar.caption(
        "Session timeout: 10 minutes of inactivity"
    )

    # =================================
    # SECURITY OVERVIEW
    # =================================

    st.header("📊 Security Overview")

    try:

        stats = get_security_statistics()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Customers Protected",
            f"{stats['customers']:,}"
        )

        col2.metric(
            "Transactions",
            f"{stats['transactions']:,}"
        )

        col3.metric(
            "Employee Accounts",
            f"{stats['employees']:,}"
        )

        col4.metric(
            "Audit Events",
            f"{stats['audit_events']:,}"
        )

    except Exception as error:

        st.warning(
            f"Unable to load security statistics: {error}"
        )

    st.divider()

    # =================================
    # RECENT SECURITY ACTIVITY
    # =================================

    st.header("🔍 Recent Security Activity")

    if role in ["Auditor", "Admin"]:

        try:

            activity = get_recent_activity(limit=10)

            if activity:

                st.dataframe(
                    pd.DataFrame(activity),
                    width="stretch",
                    hide_index=True
                )

            else:

                st.info("No recent security activity.")

        except Exception as error:

            st.error(
                f"Unable to retrieve recent activity: {error}"
            )

    else:

        st.info(
            "Recent security activity is restricted "
            "to Auditors and Admins."
        )

    st.divider()

    # =================================
    # CUSTOMER DATA
    # =================================

    st.header("👥 Customer Data")

    if st.button("View Protected Customer Records"):

        try:

            records = get_protected_customers(
                role,
                limit=20
            )

            log_access(
                employee_name,
                role,
                "VIEW_CUSTOMERS",
                "customers",
                "SUCCESS"
            )

            st.success(
                f"Access granted for {role}"
            )

            if records:

                st.dataframe(
                    pd.DataFrame(records),
                    width="stretch",
                    hide_index=True
                )

            else:

                st.warning("No customer records found.")

        except Exception:

            log_access(
                employee_name,
                role,
                "VIEW_CUSTOMERS",
                "customers",
                "FAILED"
            )

            st.error(
                "Unable to retrieve customer records."
            )

    st.divider()

    # =================================
    # AUDIT LOGS
    # =================================

    st.header("📋 Audit Logs")

    if role in ["Auditor", "Admin"]:

        if st.button("View All Audit Logs"):

            try:

                logs = view_audit_logs()

                log_access(
                    employee_name,
                    role,
                    "VIEW_AUDIT_LOGS",
                    "audit_logs",
                    "SUCCESS"
                )

                if logs:

                    st.dataframe(
                        pd.DataFrame(logs),
                        width="stretch",
                        hide_index=True
                    )

                else:

                    st.info("No audit records available.")

            except Exception:

                st.error("Unable to retrieve audit logs.")

    else:

        st.warning(
            "Only Auditors and Admins can view audit logs."
        )

    st.divider()

    # FOOTER

    st.caption(
        "PrivacyShield | PostgreSQL | Employee Authentication | "
        "Dynamic PII Masking | Security Analytics | Audit Logging"
    )


# =====================================
# APPLICATION ROUTING
# =====================================

if st.session_state.user is None:

    login_page()

else:

    dashboard()
