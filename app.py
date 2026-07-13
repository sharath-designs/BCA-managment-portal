import streamlit as st
import pandas as pd
import sqlite3
import os

# ------------------------------------------------------------------
# Global System & Application Configurations
# ------------------------------------------------------------------
st.set_page_config(
    page_title="BCA Placement", 
    layout="wide", 
    page_icon="🎓",
    initial_sidebar_state="collapsed"
)

DB_FILE = "placement_system.db"

# ------------------------------------------------------------------
# Authentication Layer Engine
# ------------------------------------------------------------------
def check_authentication():
    """Manages system session states for admin gatekeeping."""
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    # If already logged in, skip the login interface
    if st.session_state.authenticated:
        return True

    # Render clean Center-Aligned Login Panel
    _, auth_container, _ = st.columns([1, 2, 1])
    with auth_container:
        st.markdown("<h2 style='text-align: center;'>🔒 Admin Gatekeeper Login</h2>", unsafe_allow_html=True)
        with st.form("admin_login_form"):
            input_username = st.text_input("Admin Username ID", placeholder="Enter username...")
            input_password = st.text_input("Admin Security Password", type="password", placeholder="Enter password...")
            login_submit = st.form_submit_button("Authenticate Session Access", type="primary", use_container_width=True)

            if login_submit:
                try:
                    # Fetches secrets from your local .streamlit/secrets.toml or deployment cloud environment
                    correct_username = st.secrets["admin_credentials"]["username"]
                    correct_password = st.secrets["admin_credentials"]["password"]

                    if input_username == correct_username and input_password == correct_password:
                        st.session_state.authenticated = True
                        st.success("Access Granted. Initializing portal architecture...")
                        st.rerun()
                    else:
                        st.error("Authentication Denied: Invalid Username or Password Credentials.")
                except KeyError:
                    st.error("Configuration Failure: Admin credentials not found in application secrets setup.")
    return False

# Enforce Security Check Before Loading App Features
if check_authentication():
    # ------------------------------------------------------------------
    # Persistent Database Engine Infrastructure (SQLite)
    # ------------------------------------------------------------------
    def init_db():
        """Initializes the permanent database architecture if it does not exist."""
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                reg_no TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                section TEXT NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recruitment (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                reg_no TEXT NOT NULL,
                name TEXT NOT NULL,
                section TEXT NOT NULL,
                status TEXT NOT NULL,
                UNIQUE(company, reg_no)
            )
        ''')
        conn.commit()
        conn.close()

    def load_data_from_db():
        """Extracts structural tables safely into active dataframe formats."""
        conn = sqlite3.connect(DB_FILE)
        students_df = pd.read_sql_query("SELECT reg_no AS [Reg No], name AS [Name], section AS [Section] FROM students", conn)
        recruitment_df = pd.read_sql_query("SELECT company AS [Company], reg_no AS [Reg No], name AS [Name], section AS [Section], status AS [Status] FROM recruitment", conn)
        conn.close()
        return students_df, recruitment_df

    # Trigger permanent physical storage setup
    init_db()

    # Prevent page refreshes from wiping out live structural edits
    if "students_df" not in st.session_state or "recruitment_df" not in st.session_state:
        st.session_state.students_df, st.session_state.recruitment_df = load_data_from_db()

    # ------------------------------------------------------------------
    # Application Header & Workspace Branding
    # ------------------------------------------------------------------
    header_left, header_right = st.columns([5, 1])
    with header_left:
        st.title("🎓 BCA Student Placement & Management Portal")
    with header_right:
        st.write("") # Padding adjustment
        if st.button("🔒 Log Out", use_container_width=True, type="secondary"):
            st.session_state.authenticated = False
            st.rerun()
            
    st.write("An enterprise-grade platform matching academic rosters to corporate recruitment pipelines with permanent storage.")
    st.markdown("---")

    tab1, tab2, tab3 = st.tabs([
        "📋 Student Directory Control", 
        "🏢 Corporate Recruitment Workflow", 
        "📊 Analytics Intelligence Desk"
    ])

    # ------------------------------------------------------------------
    # Tab 1: Student Directory Control (With FIXED Persistent Deletions)
    # ------------------------------------------------------------------
    with tab1:
        st.header("Roster & Registry Management")
        
        total_students = len(st.session_state.students_df)
        sec_counts = st.session_state.students_df["Section"].value_counts() if total_students > 0 else {}
        
        kpi1, kpi2, kpi3, kpi4 = st.columns(4)
        kpi1.metric("Total Registered Students", total_students)
        kpi2.metric("Section A Cohort", int(sec_counts.get("A", 0)))
        kpi3.metric("Section B Cohort", int(sec_counts.get("B", 0)))
        kpi4.metric("Section C Cohort", int(sec_counts.get("C", 0)))
        st.markdown("---")
        
        workspace_left, workspace_right = st.columns([1, 2])
        
        with workspace_left:
            st.subheader("📥 Roster Data Ingestion")
            ingest_mode = st.radio("Choose Ingestion Engine:", ["Single Entry Form", "Bulk CSV Upload"], horizontal=True)
            
            if ingest_mode == "Single Entry Form":
                with st.form("manual_add_student_form", clear_on_submit=True):
                    reg_no = st.text_input("Registration Number", placeholder="e.g., 01 or BCA01").strip()
                    name = st.text_input("Full Student Name", placeholder="e.g., Rajesh Kumar").strip()
                    section = st.selectbox("Assign Academic Section", ["A", "B", "C"])
                    submit_btn = st.form_submit_button("Commit Record to Roster", type="primary", use_container_width=True)
                    
                    if submit_btn:
                        if not reg_no or not name:
                            st.error("Validation Error: All tracking attributes are required.")
                        elif not st.session_state.students_df.empty and reg_no in st.session_state.students_df["Reg No"].astype(str).values:
                            st.error(f"Collision Alert: Key '{reg_no}' already exists.")
                        else:
                            conn = sqlite3.connect(DB_FILE)
                            cursor = conn.cursor()
                            cursor.execute("INSERT INTO students (reg_no, name, section) VALUES (?, ?, ?)", (reg_no, name, section))
                            conn.commit()
                            conn.close()
                            
                            st.session_state.students_df, st.session_state.recruitment_df = load_data_from_db()
                            st.success(f"Successfully registered {name} ({reg_no})")
                            st.rerun()
                            
            elif ingest_mode == "Bulk CSV Upload":
                st.caption("Upload a header-matched CSV file containing columns: `Reg No`, `Name`, `Section`")
                uploaded_file = st.file_uploader("Choose CSV File", type=["csv"], label_visibility="collapsed")
                
                if uploaded_file is not None:
                    try:
                        uploaded_df = pd.read_csv(uploaded_file, dtype=str)
                        required_cols = {"Reg No", "Name", "Section"}
                        
                        if not required_cols.issubset(set(uploaded_df.columns)):
                            st.error("Schema Violation: CSV must contain 'Reg No', 'Name', and 'Section' headers.")
                        else:
                            uploaded_df["Reg No"] = uploaded_df["Reg No"].fillna("").str.strip()
                            uploaded_df["Name"] = uploaded_df["Name"].fillna("").str.strip()
                            uploaded_df["Section"] = uploaded_df["Section"].fillna("").str.strip().str.upper()
                            
                            uploaded_df = uploaded_df[uploaded_df["Reg No"] != ""]
                            
                            valid_sections = uploaded_df["Section"].isin(["A", "B", "C"]).all()
                            duplicate_check = uploaded_df["Reg No"].duplicated().any()
                            exist_check = False if st.session_state.students_df.empty else uploaded_df["Reg No"].isin(st.session_state.students_df["Reg No"].astype(str)).any()
                            
                            if not valid_sections:
                                st.error("Validation Error: Column 'Section' must only contain values A, B, or C.")
                            elif duplicate_check:
                                st.error("Validation Error: Upload package contains internal duplicate keys.")
                            elif exist_check:
                                st.error("Conflict Error: Some Registration Numbers already exist in the database.")
                            else:
                                conn = sqlite3.connect(DB_FILE)
                                for _, row in uploaded_df.iterrows():
                                    conn.execute("INSERT INTO students (reg_no, name, section) VALUES (?, ?, ?)", (row["Reg No"], row["Name"], row["Section"]))
                                conn.commit()
                                conn.close()
                                
                                st.session_state.students_df, st.session_state.recruitment_df = load_data_from_db()
                                st.success(f"Bulk engine ingested {len(uploaded_df)} profiles cleanly!")
                                st.rerun()
                    except Exception as e:
                        st.error(f"Parsing Failure: {str(e)}")
                        
            st.markdown("---")
            
            with st.expander("🛠️ Advanced Developer Utilities", expanded=False):
                if st.button("🚨 Purge Entire Master Student Directory", type="secondary", use_container_width=True):
                    conn = sqlite3.connect(DB_FILE)
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM students")
                    cursor.execute("DELETE FROM recruitment")
                    conn.commit()
                    conn.close()
                    st.session_state.students_df = pd.DataFrame(columns=["Reg No", "Name", "Section"])
                    st.session_state.recruitment_df = pd.DataFrame(columns=["Company", "Reg No", "Name", "Section", "Status"])
                    st.success("All permanent storage database tables wiped clean.")
                    st.rerun()

        with workspace_right:
            st.subheader("👥 Live Interactive Roster Grid")
            
            f_col1, f_col2 = st.columns([2, 1])
            with f_col1:
                search_query = st.text_input("🔍 Quick Global Directory Search", placeholder="Search via Name or Registration Key...").strip().lower()
            with f_col2:
                section_filter = st.multiselect("Isolate Segments:", ["A", "B", "C"], default=["A", "B", "C"])
                
            processed_view = st.session_state.students_df.copy()
            if not processed_view.empty:
                processed_view["Reg No"] = processed_view["Reg No"].astype(str)
                if search_query:
                    processed_view = processed_view[
                        processed_view["Name"].str.lower().str.contains(search_query, na=False) | 
                        processed_view["Reg No"].str.lower().str.contains(search_query, na=False)
                    ]
                processed_view = processed_view[processed_view["Section"].isin(section_filter)]
                
                processed_view = processed_view.reset_index(drop=True)
                processed_view.index = processed_view.index + 1
            
            st.write("💡 *To delete, click a row number to highlight it, press `Delete` on your keyboard, then hit save below:*")
            
            grid_response = st.data_editor(
                processed_view,
                use_container_width=True,
                hide_index=False, 
                num_rows="dynamic",
                column_config={
                    "Reg No": st.column_config.TextColumn("🔑 Registration Number", required=True),
                    "Name": st.column_config.TextColumn("Student Full Name", required=True),
                    "Section": st.column_config.SelectboxColumn("Assigned Section", options=["A", "B", "C"], required=True)
                },
                key="directory_state_editor"
            )
            
            save_col1, save_col2 = st.columns([1, 1])
            with save_col1:
                commit_action = st.button("💾 Commit Grid Modifications to Database", type="primary", use_container_width=True)
            with save_col2:
                template_csv = "Reg No,Name,Section\n01,Jane Doe,A\n02,John Smith,B"
                st.download_button("📥 Download Schema Template CSV", data=template_csv, file_name="roster_template.csv", mime="text/csv", use_container_width=True)
                
            if commit_action:
                editor_changes = st.session_state.directory_state_editor
                conn = sqlite3.connect(DB_FILE)
                cursor = conn.cursor()
                
                try:
                    if editor_changes.get("deleted_rows"):
                        for row_idx in editor_changes["deleted_rows"]:
                            dropped_reg = str(processed_view.iloc[row_idx - 1]["Reg No"])
                            cursor.execute("DELETE FROM students WHERE reg_no = ?", (dropped_reg,))
                            cursor.execute("DELETE FROM recruitment WHERE reg_no = ?", (dropped_reg,))
                    
                    if editor_changes.get("added_rows"):
                        for added_row in editor_changes["added_rows"]:
                            reg_id = str(added_row.get("Reg No", "")).strip()
                            std_name = added_row.get("Name", "").strip()
                            std_sec = added_row.get("Section", "A")
                            if reg_id and std_name:
                                cursor.execute("INSERT OR IGNORE INTO students (reg_no, name, section) VALUES (?, ?, ?)", (reg_id, std_name, std_sec))
                    
                    if editor_changes.get("edited_rows"):
                        for target_idx, column_modifications in editor_changes["edited_rows"].items():
                            actual_reg_key = str(processed_view.iloc[int(target_idx) - 1]["Reg No"])
                            for targeted_column, targeted_value in column_modifications.items():
                                db_field = targeted_column.lower().replace(" ", "_")
                                cursor.execute(f"UPDATE students SET {db_field} = ? WHERE reg_no = ?", (targeted_value, actual_reg_key))
                                if db_field in ["name", "section"]:
                                    cursor.execute(f"UPDATE recruitment SET {db_field} = ? WHERE reg_no = ?", (targeted_value, actual_reg_key))
                    
                    conn.commit()
                    conn.close()
                    
                    st.session_state.students_df, st.session_state.recruitment_df = load_data_from_db()
                    st.success("Transaction Complete: SQLite Database refreshed and updated permanently.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Database Error: {str(e)}")
                    conn.close()

    # ------------------------------------------------------------------
    # Tab 2: Corporate Recruitment Workflow
    # ------------------------------------------------------------------
    with tab2:
        st.header("Hiring Pipeline Management")
        flow_prof, flow_comp = st.columns(2)
        
        with flow_prof:
            st.subheader("👨‍🏫 1. Institutional Shortlisting (Multi-Select)")
            target_company = st.text_input("Corporate Employer Entity (e.g., TCS, Accenture)", key="target_comp_input").strip()
            prof_sec_select = st.multiselect("Narrow Cohorts by Section Segment:", ["A", "B", "C"], default=["A", "B", "C"])
            
            if prof_sec_select and not st.session_state.students_df.empty:
                eligible_subset = st.session_state.students_df[st.session_state.students_df["Section"].isin(prof_sec_select)].copy()
                eligible_subset["Reg No"] = eligible_subset["Reg No"].astype(str)
            else:
                eligible_subset = pd.DataFrame(columns=["Reg No", "Name", "Section"])
                
            student_menu_items = eligible_subset.apply(
                lambda r: f"{r['Reg No']} - {r['Name']} (Sec {r['Section']})", axis=1
            ).tolist() if not eligible_subset.empty else []
            
            selected_nominees = st.multiselect("Select Candidates to Push", options=student_menu_items)
            nominate_action = st.button("Push Selected to Company Pipeline", type="primary", use_container_width=True)
            
            if nominate_action:
                if not target_company or not selected_nominees:
                    st.error("Workflow Blocked: Must enter an employer name and select at least one candidate.")
                else:
                    conn = sqlite3.connect(DB_FILE)
                    success_count = 0
                    for candidate_str in selected_nominees:
                        extracted_reg = candidate_str.split(" - ")[0]
                        meta_info = st.session_state.students_df[st.session_state.students_df["Reg No"].astype(str) == extracted_reg].iloc[0]
                        
                        try:
                            conn.execute(
                                "INSERT INTO recruitment (company, reg_no, name, section, status) VALUES (?, ?, ?, ?, ?)",
                                (target_company, str(meta_info["Reg No"]), meta_info["Name"], meta_info["Section"], "Shortlisted by Company")
                            )
                            success_count += 1
                        except sqlite3.IntegrityError:
                            pass 
                            
                    conn.commit()
                    conn.close()
                    
                    st.session_state.students_df, st.session_state.recruitment_df = load_data_from_db()
                    if success_count > 0:
                        st.success(f"Dispatched {success_count} profiles permanently to {target_company}!")
                    st.rerun()

        with flow_comp:
            st.subheader("🏢 2. Evaluative Corporate Recruiter Panel (Multi-Select)")
            
            if st.session_state.recruitment_df.empty:
                st.info("System State Empty: Clean corporate evaluation structure currently waiting for data.")
            else:
                corporate_entities = st.session_state.recruitment_df["Company"].unique()
                selected_evaluator = st.selectbox("Log In as Authenticated Recruiter:", corporate_entities)
                comp_workflow_sec = st.multiselect("Filter Target Profiles by Section:", ["A", "B", "C"], default=["A", "B", "C"])
                
                filtered_company_pool = st.session_state.recruitment_df[
                    (st.session_state.recruitment_df["Company"] == selected_evaluator) &
                    (st.session_state.recruitment_df["Section"].isin(comp_workflow_sec))
                ].copy()
                filtered_company_pool["Reg No"] = filtered_company_pool["Reg No"].astype(str)
                
                if filtered_company_pool.empty:
                    st.info(f"No active profiles awaiting items under {selected_evaluator} for selected sections.")
                else:
                    candidate_labels = filtered_company_pool.apply(
                        lambda row: f"{row['Reg No']} - {row['Name']} (Sec {row['Section']}) [{row['Status']}]", axis=1
                    ).tolist()
                    
                    selected_candidate_strs = st.multiselect("Choose Candidates for Assessment", options=candidate_labels)
                    recruiter_verdict = st.radio("Final Evaluation Decision:", ["Selected", "Rejected"])
                    execute_verdict_btn = st.button("Commit Outcome Determination", use_container_width=True)
                    
                    if execute_verdict_btn:
                        if not selected_candidate_strs:
                            st.error("Workflow Blocked: Please choose at least one candidate.")
                        else:
                            extracted_eval_ids = [c_str.split(" - ")[0] for c_str in selected_candidate_strs]
                            
                            conn = sqlite3.connect(DB_FILE)
                            cursor = conn.cursor()
                            for r_id in extracted_eval_ids:
                                cursor.execute(
                                    "UPDATE recruitment SET status = ? WHERE company = ? AND reg_no = ?",
                                    (recruiter_verdict, selected_evaluator, r_id)
                                )
                            conn.commit()
                            conn.close()
                            
                            st.session_state.students_df, st.session_state.recruitment_df = load_data_from_db()
                            st.success(f"Committed Verdict: successfully updated {len(extracted_eval_ids)} candidates.")
                            st.rerun()

        st.markdown("---")
        st.subheader("📈 Global Pipeline Log Engine")
        log_sec_filter = st.multiselect("Filter Global Pipeline Log View by Section Rows:", ["A", "B", "C"], default=["A", "B", "C"])
        
        if log_sec_filter and not st.session_state.recruitment_df.empty:
            live_filtered_logs = st.session_state.recruitment_df[st.session_state.recruitment_df["Section"].isin(log_sec_filter)].copy()
            live_filtered_logs["Reg No"] = live_filtered_logs["Reg No"].astype(str)
            live_filtered_logs = live_filtered_logs.reset_index(drop=True)
            live_filtered_logs.index = live_filtered_logs.index + 1
        else:
            live_filtered_logs = pd.DataFrame(columns=st.session_state.recruitment_df.columns)
            
        st.write("💡 *To delete an application row, click its number, press `Delete` on your keyboard, then hit save below:*")
        
        edited_log_response = st.data_editor(
            live_filtered_logs,
            use_container_width=True,
            hide_index=False,
            num_rows="dynamic",
            column_config={
                "Company": st.column_config.TextColumn("Corporate Employer", disabled=True),
                "Reg No": st.column_config.TextColumn("🔑 Registration Key", disabled=True),
                "Name": st.column_config.TextColumn("Student Identity Label", disabled=True),
                "Section": st.column_config.TextColumn("Academic Section Segment", disabled=True),
                "Status": st.column_config.SelectboxColumn("Recruitment Pipeline Status", options=["Shortlisted by Company", "Selected", "Rejected"], required=True)
            },
            key="pipeline_log_state_editor"
        )
        
        commit_log_changes_btn = st.button("💾 Save Pipeline Changes / Permanent Deletions", type="primary", use_container_width=True)
        
        if commit_log_changes_btn:
            log_changes = st.session_state.pipeline_log_state_editor
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            
            try:
                if log_changes.get("deleted_rows"):
                    for row_idx in log_changes["deleted_rows"]:
                        dropped_comp = live_filtered_logs.iloc[row_idx - 1]["Company"]
                        dropped_reg = str(live_filtered_logs.iloc[row_idx - 1]["Reg No"])
                        cursor.execute("DELETE FROM recruitment WHERE company = ? AND reg_no = ?", (dropped_comp, dropped_reg))
                
                if log_changes.get("edited_rows"):
                    for target_idx, column_modifications in log_changes["edited_rows"].items():
                        actual_comp = live_filtered_logs.iloc[int(target_idx) - 1]["Company"]
                        actual_reg = str(live_filtered_logs.iloc[int(target_idx) - 1]["Reg No"])
                        for targeted_column, targeted_value in column_modifications.items():
                            if targeted_column == "Status":
                                cursor.execute("UPDATE recruitment SET status = ? WHERE company = ? AND reg_no = ?", (targeted_value, actual_comp, actual_reg))
                
                conn.commit()
                conn.close()
                st.session_state.students_df, st.session_state.recruitment_df = load_data_from_db()
                st.success("Log Modifications & Deletions committed permanently to DB.")
                st.rerun()
            except Exception as e:
                st.error(f"Error updating logs: {str(e)}")
                conn.close()

    # ------------------------------------------------------------------
    # Tab 3: Analytics Intelligence Desk
    # ------------------------------------------------------------------
    with tab3:
        st.header("📊 Executive Analytics & Metrics Desk")
        
        if st.session_state.recruitment_df.empty:
            st.info("Analytics engine sleeping: Populate pipeline parameters to drive dashboard computations.")
        else:
            total_tracked_profiles = len(st.session_state.recruitment_df)
            total_placed_headcount = len(st.session_state.recruitment_df[st.session_state.recruitment_df["Status"] == "Selected"])
            total_rejected_headcount = len(st.session_state.recruitment_df[st.session_state.recruitment_df["Status"] == "Rejected"])
            conversion_yield_percentage = (total_placed_headcount / total_tracked_profiles) * 100 if total_tracked_profiles > 0 else 0
            
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Global Submissions", total_tracked_profiles)
            m2.metric("Confirmed Placed headcount 🎉", total_placed_headcount)
            m3.metric("BCA Rejections Logged", total_rejected_headcount)
            m4.metric("Net Conversion Yield", f"{conversion_yield_percentage:.1f}%")
            
            st.markdown("---")
            st.subheader("🔍 Single Company Report Generator & Insights Desk")
            
            company_list = ["All Companies"] + list(st.session_state.recruitment_df["Company"].unique())
            
            rep_col1, rep_col2, rep_col3 = st.columns(3)
            with rep_col1:
                selected_report_company = st.selectbox("Isolate Specific Company Track:", options=company_list, index=0)
            with rep_col2:
                analytic_sec_filter = st.multiselect("Isolate Section Rows:", ["A", "B", "C"], default=["A", "B", "C"])
            with rep_col3:
                analytic_status_filter = st.multiselect(
                    "Isolate Pipeline Status Types:", 
                    options=["Shortlisted by Company", "Selected", "Rejected"], 
                    default=["Shortlisted by Company", "Selected", "Rejected"]
                )
                
            final_summary_report = st.session_state.recruitment_df.copy()
            if not final_summary_report.empty:
                final_summary_report["Reg No"] = final_summary_report["Reg No"].astype(str)
                
            if selected_report_company != "All Companies":
                final_summary_report = final_summary_report[final_summary_report["Company"] == selected_report_company]
                
            final_summary_report = final_summary_report[
                (final_summary_report["Status"].isin(analytic_status_filter)) &
                (final_summary_report["Section"].isin(analytic_sec_filter))
            ]
            
            if not final_summary_report.empty:
                final_summary_report = final_summary_report.reset_index(drop=True)
                final_summary_report.index = final_summary_report.index + 1
            
            if selected_report_company != "All Companies":
                comp_total = len(final_summary_report)
                comp_placed = len(final_summary_report[final_summary_report["Status"] == "Selected"])
                comp_rate = (comp_placed / comp_total * 100) if comp_total > 0 else 0
                st.info(f"📊 **{selected_report_company} Summary Segment:** {comp_total} filtered pipelines | {comp_placed} Hired | Selection Yield Rate: {comp_rate:.1f}%")
                
            st.write("💡 *To clear any entries out of this specific report segment permanently, select row highlights -> `Delete` -> save button below:*")
            edited_report_response = st.data_editor(
                final_summary_report,
                use_container_width=True,
                hide_index=False,
                num_rows="dynamic",
                column_config={
                    "Company": st.column_config.TextColumn("Corporate Track", disabled=True),
                    "Reg No": st.column_config.TextColumn("🔑 Student ID", disabled=True),
                    "Name": st.column_config.TextColumn("Candidate Name", disabled=True),
                    "Section": st.column_config.TextColumn("Section", disabled=True),
                    "Status": st.column_config.TextColumn("Status", disabled=True)
                },
                key="report_state_editor"
            )
            
            commit_rep_changes_btn = st.button("💾 Save Report Table Changes (Permanent Deletions)", key="rep_save_btn", use_container_width=True)
            if commit_rep_changes_btn:
                rep_changes = st.session_state.report_state_editor
                if rep_changes.get("deleted_rows"):
                    conn = sqlite3.connect(DB_FILE)
                    cursor = conn.cursor()
                    for row_idx in rep_changes["deleted_rows"]:
                        dropped_comp = final_summary_report.iloc[row_idx - 1]["Company"]
                        dropped_reg = str(final_summary_report.iloc[row_idx - 1]["Reg No"])
                        cursor.execute("DELETE FROM recruitment WHERE company = ? AND reg_no = ?", (dropped_comp, dropped_reg))
                    conn.commit()
                    conn.close()
                    st.session_state.students_df, st.session_state.recruitment_df = load_data_from_db()
                    st.success("Successfully deleted chosen company records permanently.")
                    st.rerun()
            
            if not final_summary_report.empty:
                processed_csv_data_stream = final_summary_report.to_csv(index=False).encode('utf-8')
                file_naming = f"{selected_report_company.replace(' ', '_')}_Placement_Report.csv"
                st.download_button(
                    label=f"📥 Export Metrics Target Summary Report as CSV",
                    data=processed_csv_data_stream,
                    file_name=file_naming,
                    mime="text/csv"
                )
                
            st.markdown("---")
            v_col1, v_col2 = st.columns(2)
            with v_col1:
                st.subheader("📍 Pipeline Status Stratification by Academic Section")
                if not st.session_state.recruitment_df.empty:
                    pivot_raw_data = st.session_state.recruitment_df.groupby(["Section", "Status"]).size().unstack(fill_value=0)
                    for status_col in ["Shortlisted by Company", "Selected", "Rejected"]:
                        if status_col not in pivot_raw_data.columns:
                            pivot_raw_data[status_col] = 0
                    st.bar_chart(pivot_raw_data)
                else:
                    st.caption("No data available for charting.")
                
            with v_col2:
                st.subheader("🏢 Enterprise Recruitment Share Market Map")
                enterprise_volume_distribution = st.session_state.recruitment_df.groupby("Company").size().reset_index(name='Total Candidate Profiles Assigned')
                sorted_distribution = enterprise_volume_distribution.sort_values(by="Total Candidate Profiles Assigned", ascending=False)
                
                if not sorted_distribution.empty:
                    sorted_distribution = sorted_distribution.reset_index(drop=True)
                    sorted_distribution.index = sorted_distribution.index + 1
                
                st.write("💡 *To clear records of an entire enterprise pipeline at once, select row highlights -> `Delete` -> save below:*")
                edited_market_response = st.data_editor(
                    sorted_distribution,
                    use_container_width=True,
                    hide_index=False,
                    num_rows="dynamic",
                    column_config={
                        "Company": st.column_config.TextColumn("Company Entity Name", disabled=True),
                        "Total Candidate Profiles Assigned": st.column_config.NumberColumn("Total Candidates Logged", disabled=True)
                    },
                    key="market_map_state_editor"
                )
                
                commit_market_changes_btn = st.button("💾 Purge Highlighted Corporate Pipelines Permanently", type="secondary", use_container_width=True)
                if commit_market_changes_btn:
                    market_changes = st.session_state.market_map_state_editor
                    if market_changes.get("deleted_rows"):
                        conn = sqlite3.connect(DB_FILE)
                        cursor = conn.cursor()
                        for row_idx in market_changes["deleted_rows"]:
                            purged_company = sorted_distribution.iloc[row_idx - 1]["Company"]
                            cursor.execute("DELETE FROM recruitment WHERE company = ?", (purged_company,))
                        conn.commit()
                        conn.close()
                        st.session_state.students_df, st.session_state.recruitment_df = load_data_from_db()
                        st.success("Target corporate pipelines purged successfully from storage database records.")
                        st.rerun()