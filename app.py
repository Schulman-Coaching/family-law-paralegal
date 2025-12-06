"""
Family Law Paralegal AI - Streamlit Application

A comprehensive intake and triage system for family law cases.
Performs the cognitive work of a paralegal specializing in family law emotional triage.
"""

import streamlit as st
from datetime import date, datetime
from typing import List, Dict, Optional
import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.config import IssueType, UrgencyLevel, REQUIRED_DOCUMENTS
from src.intake.issue_spotter import IssueSpotter, IssueAnalysis
from src.intake.questionnaire import IntakeQuestionnaire, IntakeResponse, Child
from src.triage.urgency_assessor import UrgencyAssessor, TriageResult
from src.extraction.narrative_processor import NarrativeProcessor, ExtractionResult
from src.documents.generators import (
    generate_all_documents,
    IntakeSummaryGenerator,
    ChronologyGenerator,
    DocumentRequestListGenerator,
    NetWorthStatementDraftGenerator,
    IntakeQuestionnaireGenerator
)

# Page configuration
st.set_page_config(
    page_title="Family Law Paralegal AI",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .emergency-banner {
        background-color: #ff4444;
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        text-align: center;
        font-weight: bold;
    }
    .urgent-banner {
        background-color: #ff8800;
        color: white;
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    .issue-tag {
        display: inline-block;
        padding: 5px 10px;
        margin: 2px;
        border-radius: 15px;
        background-color: #e0e0e0;
        font-size: 0.9em;
    }
    .flag-item {
        padding: 10px;
        margin: 5px 0;
        border-left: 4px solid #ff4444;
        background-color: #fff0f0;
    }
    .timeline-entry {
        padding: 10px;
        margin: 5px 0;
        border-left: 3px solid #2196F3;
        background-color: #f5f5f5;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if 'step' not in st.session_state:
        st.session_state.step = 1
    if 'intake_data' not in st.session_state:
        st.session_state.intake_data = {}
    if 'issue_analysis' not in st.session_state:
        st.session_state.issue_analysis = None
    if 'triage_result' not in st.session_state:
        st.session_state.triage_result = None
    if 'extraction_result' not in st.session_state:
        st.session_state.extraction_result = None
    if 'documents' not in st.session_state:
        st.session_state.documents = []


def render_sidebar():
    """Render the sidebar navigation."""
    with st.sidebar:
        st.title("⚖️ Family Law Paralegal")
        st.markdown("---")

        # Progress indicator
        st.subheader("Progress")
        steps = [
            "1. Initial Narrative",
            "2. Issue Spotting",
            "3. Safety Screening",
            "4. Client Information",
            "5. Triage Assessment",
            "6. Document Generation"
        ]

        for i, step_name in enumerate(steps, 1):
            if i < st.session_state.step:
                st.markdown(f"✅ {step_name}")
            elif i == st.session_state.step:
                st.markdown(f"🔄 **{step_name}**")
            else:
                st.markdown(f"⬜ {step_name}")

        st.markdown("---")

        # Quick actions
        st.subheader("Quick Actions")
        if st.button("🔄 Start New Intake"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

        if st.button("📋 Generate Blank Questionnaire"):
            gen = IntakeQuestionnaireGenerator()
            doc = gen.generate()
            st.download_button(
                "📥 Download Questionnaire",
                doc.content,
                file_name="intake_questionnaire.txt",
                mime="text/plain"
            )

        st.markdown("---")
        st.caption("Emergency Resources")
        st.markdown("""
        **National DV Hotline:**
        1-800-799-7233

        **Child Abuse Hotline:**
        1-800-422-4453
        """)


def step1_narrative():
    """Step 1: Collect initial narrative."""
    st.header("Step 1: Tell Us About Your Situation")

    st.markdown("""
    Please describe your situation in your own words. Take your time and include
    as much detail as you feel comfortable sharing. This helps us understand how
    we can best help you.
    """)

    # Main narrative
    narrative = st.text_area(
        "What brings you here today?",
        height=200,
        placeholder="Describe your situation...",
        key="narrative_input"
    )

    # What client thinks the issue is
    st.markdown("---")
    stated_issue = st.selectbox(
        "What do you think is the main legal issue?",
        options=[
            "-- Select one --",
            "Divorce",
            "Child Custody",
            "Child Support",
            "Visitation/Parenting Time",
            "Spousal Support/Alimony",
            "Property Division",
            "Domestic Violence/Protection Order",
            "Modification of Existing Order",
            "Enforcement of Court Order",
            "Paternity",
            "Other/Not Sure"
        ],
        key="stated_issue_input"
    )

    desired_outcome = st.text_area(
        "What outcome are you hoping to achieve?",
        height=100,
        placeholder="What would an ideal resolution look like?",
        key="desired_outcome_input"
    )

    col1, col2 = st.columns([1, 1])
    with col2:
        if st.button("Continue →", type="primary"):
            if narrative and len(narrative) > 20:
                st.session_state.intake_data['narrative'] = narrative
                st.session_state.intake_data['stated_issue'] = stated_issue
                st.session_state.intake_data['desired_outcome'] = desired_outcome
                st.session_state.step = 2
                st.rerun()
            else:
                st.error("Please provide more detail about your situation.")


def step2_issue_spotting():
    """Step 2: Issue spotting and analysis."""
    st.header("Step 2: Issue Analysis")

    narrative = st.session_state.intake_data.get('narrative', '')
    stated_issue = st.session_state.intake_data.get('stated_issue', '')

    # Perform issue spotting
    spotter = IssueSpotter()
    analysis = spotter.analyze_narrative(narrative, stated_issue)
    st.session_state.issue_analysis = analysis

    # Display emergency alert if needed
    if analysis.emergency_flags:
        st.markdown("""
        <div class="emergency-banner">
            ⚠️ POTENTIAL SAFETY CONCERN DETECTED ⚠️<br>
            Please answer the safety questions on the next screen carefully.
        </div>
        """, unsafe_allow_html=True)

    # Display urgency
    urgency_colors = {
        UrgencyLevel.EMERGENCY: "🔴",
        UrgencyLevel.URGENT: "🟠",
        UrgencyLevel.HIGH: "🟡",
        UrgencyLevel.STANDARD: "🟢",
        UrgencyLevel.LOW: "⚪"
    }

    st.subheader("Initial Assessment")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Issues Identified:**")
        if analysis.primary_issue:
            issue_name = analysis.primary_issue.issue_type.value.replace('_', ' ').title()
            confidence = analysis.primary_issue.confidence * 100
            st.markdown(f"**Primary:** {issue_name} ({confidence:.0f}% confidence)")

        if analysis.secondary_issues:
            st.markdown("**Secondary:**")
            for issue in analysis.secondary_issues[:3]:
                issue_name = issue.issue_type.value.replace('_', ' ').title()
                st.markdown(f"- {issue_name}")

    with col2:
        st.markdown("**Urgency Level:**")
        urgency_icon = urgency_colors.get(analysis.urgency_level, "⚪")
        st.markdown(f"{urgency_icon} **{analysis.urgency_level.value.upper()}**")

        if analysis.discrepancy_notes and analysis.discrepancy_notes != "No significant discrepancy detected":
            st.warning(f"**Note:** {analysis.discrepancy_notes}")

    # Show what client stated vs what we found
    if stated_issue and stated_issue != "-- Select one --":
        st.markdown("---")
        st.subheader("Stated vs. Identified Issues")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**You said:** {stated_issue}")
        with col2:
            st.markdown(f"**We identified:** {', '.join(analysis.actual_legal_issues)}")

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← Back"):
            st.session_state.step = 1
            st.rerun()
    with col2:
        if st.button("Continue →", type="primary"):
            st.session_state.step = 3
            st.rerun()


def step3_safety_screening():
    """Step 3: Safety screening."""
    st.header("Step 3: Safety Screening")

    st.markdown("""
    Your safety is our priority. Please answer these questions honestly - your responses
    are confidential and help us determine if you need immediate assistance.
    """)

    # Safety concerns
    safety_concerns = st.radio(
        "Do you have any immediate safety concerns for yourself or your children?",
        options=["No", "Yes"],
        key="safety_concerns",
        horizontal=True
    )

    safety_details = ""
    if safety_concerns == "Yes":
        st.error("We're sorry you're experiencing safety concerns. Please tell us more so we can help.")
        safety_details = st.text_area(
            "Please describe your safety concerns:",
            height=150,
            key="safety_details"
        )

        safe_now = st.radio(
            "Are you in a safe location right now?",
            options=["Yes", "No", "Not sure"],
            key="safe_now",
            horizontal=True
        )

        if safe_now in ["No", "Not sure"]:
            st.error("""
            **If you are in immediate danger, please call 911.**

            **National Domestic Violence Hotline: 1-800-799-7233**

            You can continue with this intake, but please prioritize your safety.
            """)

    # DV History
    st.markdown("---")
    dv_history = st.radio(
        "Has there been any history of domestic violence, abuse, or threats in this relationship?",
        options=["No", "Yes"],
        key="dv_history",
        horizontal=True
    )

    dv_details = ""
    if dv_history == "Yes":
        dv_details = st.text_area(
            "Please describe what has occurred (include dates if you can remember):",
            height=150,
            key="dv_details"
        )

        dv_documented = st.radio(
            "Is any of this documented? (Police reports, medical records, photos, etc.)",
            options=["No", "Yes", "Some of it"],
            key="dv_documented",
            horizontal=True
        )

    # Store in session
    st.session_state.intake_data['safety_concerns'] = safety_concerns == "Yes"
    st.session_state.intake_data['safety_details'] = safety_details
    st.session_state.intake_data['dv_history'] = dv_history == "Yes"
    st.session_state.intake_data['dv_details'] = dv_details

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← Back"):
            st.session_state.step = 2
            st.rerun()
    with col2:
        if st.button("Continue →", type="primary"):
            st.session_state.step = 4
            st.rerun()


def step4_client_info():
    """Step 4: Collect client information."""
    st.header("Step 4: Client Information")

    tab1, tab2, tab3, tab4 = st.tabs([
        "Your Information",
        "Other Party",
        "Children",
        "Financial Overview"
    ])

    with tab1:
        st.subheader("Your Information")
        col1, col2 = st.columns(2)
        with col1:
            client_name = st.text_input("Full Legal Name*", key="client_name")
            client_dob = st.date_input(
                "Date of Birth*",
                min_value=date(1920, 1, 1),
                max_value=date.today(),
                key="client_dob"
            )
            client_phone = st.text_input("Phone Number*", key="client_phone")
        with col2:
            client_email = st.text_input("Email Address", key="client_email")
            client_employer = st.text_input("Employer", key="client_employer")
            client_income = st.number_input(
                "Annual Income ($)",
                min_value=0,
                step=1000,
                key="client_income"
            )

        client_address = st.text_area("Current Address", height=80, key="client_address")

    with tab2:
        st.subheader("Other Party Information")
        col1, col2 = st.columns(2)
        with col1:
            other_name = st.text_input("Other Party's Full Legal Name*", key="other_name")
            other_dob = st.date_input(
                "Date of Birth (if known)",
                value=None,
                min_value=date(1920, 1, 1),
                max_value=date.today(),
                key="other_dob"
            )
        with col2:
            other_employer = st.text_input("Employer (if known)", key="other_employer")
            other_attorney = st.text_input("Attorney (if known)", key="other_attorney")

        other_address = st.text_area("Address (if known)", height=80, key="other_address")

        st.markdown("---")
        st.subheader("Relationship Information")
        col1, col2 = st.columns(2)
        with col1:
            is_married = st.radio("Are you married?", ["Yes", "No"], horizontal=True, key="is_married")
            if is_married == "Yes":
                marriage_date = st.date_input("Date of Marriage", key="marriage_date")
                separation_date = st.date_input(
                    "Date of Separation (if applicable)",
                    value=None,
                    key="separation_date"
                )

    with tab3:
        st.subheader("Children")
        has_children = st.radio(
            "Do you have children with the other party?",
            ["No", "Yes"],
            horizontal=True,
            key="has_children"
        )

        children = []
        if has_children == "Yes":
            num_children = st.number_input(
                "Number of children",
                min_value=1,
                max_value=10,
                value=1,
                key="num_children"
            )

            for i in range(int(num_children)):
                st.markdown(f"**Child {i+1}**")
                col1, col2 = st.columns(2)
                with col1:
                    child_name = st.text_input(f"Name", key=f"child_name_{i}")
                    child_dob = st.date_input(
                        f"Date of Birth",
                        min_value=date(2000, 1, 1),
                        max_value=date.today(),
                        key=f"child_dob_{i}"
                    )
                with col2:
                    child_lives = st.selectbox(
                        f"Currently lives with",
                        ["Me", "Other parent", "Shared/Both", "Other"],
                        key=f"child_lives_{i}"
                    )
                    child_school = st.text_input(f"School", key=f"child_school_{i}")

                child_special = st.text_input(
                    f"Special needs or medical issues",
                    key=f"child_special_{i}"
                )

                children.append({
                    'name': child_name,
                    'date_of_birth': str(child_dob),
                    'lives_with': child_lives,
                    'school': child_school,
                    'special_needs': child_special
                })
                st.markdown("---")

            custody_arrangement = st.text_area(
                "Describe the current custody/parenting arrangement:",
                height=100,
                key="custody_arrangement"
            )

    with tab4:
        st.subheader("Financial Overview")
        st.markdown("*Approximate values are fine - we'll gather exact figures later.*")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Assets**")
            bank_accounts = st.number_input(
                "Bank Accounts (total approx.)",
                min_value=0,
                step=1000,
                key="bank_accounts"
            )
            retirement = st.number_input(
                "Retirement Accounts (total approx.)",
                min_value=0,
                step=1000,
                key="retirement"
            )

        with col2:
            st.markdown("**Liabilities**")
            debts = st.number_input(
                "Total Debts (approx.)",
                min_value=0,
                step=1000,
                key="debts"
            )
            monthly_expenses = st.number_input(
                "Monthly Expenses",
                min_value=0,
                step=100,
                key="monthly_expenses"
            )

        owns_home = st.radio("Do you own a home?", ["No", "Yes"], horizontal=True, key="owns_home")
        if owns_home == "Yes":
            col1, col2 = st.columns(2)
            with col1:
                home_value = st.number_input("Approximate Home Value", min_value=0, step=10000, key="home_value")
            with col2:
                mortgage = st.number_input("Mortgage Balance", min_value=0, step=10000, key="mortgage")

    # Store all data
    st.session_state.intake_data['client_info'] = {
        'name': client_name,
        'dob': str(client_dob) if 'client_dob' in dir() else None,
        'phone': client_phone,
        'email': client_email,
        'employer': client_employer,
        'income': client_income,
        'address': client_address
    }

    st.session_state.intake_data['other_party'] = {
        'name': other_name if 'other_name' in dir() else '',
        'employer': other_employer if 'other_employer' in dir() else '',
        'attorney': other_attorney if 'other_attorney' in dir() else ''
    }

    st.session_state.intake_data['children'] = children
    st.session_state.intake_data['has_children'] = has_children == "Yes"

    st.session_state.intake_data['financial'] = {
        'income': client_income,
        'bank_accounts_approx': bank_accounts if 'bank_accounts' in dir() else 0,
        'retirement_accounts_approx': retirement if 'retirement' in dir() else 0,
        'debts_approx': debts if 'debts' in dir() else 0,
        'monthly_expenses': monthly_expenses if 'monthly_expenses' in dir() else 0
    }

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← Back"):
            st.session_state.step = 3
            st.rerun()
    with col2:
        if st.button("Continue to Assessment →", type="primary"):
            st.session_state.step = 5
            st.rerun()


def step5_triage():
    """Step 5: Triage assessment."""
    st.header("Step 5: Case Assessment")

    # Get all collected data
    data = st.session_state.intake_data
    analysis = st.session_state.issue_analysis

    # Perform triage
    assessor = UrgencyAssessor()
    issues = [analysis.primary_issue.issue_type] if analysis.primary_issue else []
    issues.extend([i.issue_type for i in analysis.secondary_issues])

    triage = assessor.assess(
        narrative=data.get('narrative', ''),
        issues=issues,
        safety_concerns=data.get('safety_concerns', False),
        safety_details=data.get('safety_details', ''),
        dv_history=data.get('dv_history', False),
        dv_details=data.get('dv_details', ''),
        children_involved=data.get('has_children', False)
    )
    st.session_state.triage_result = triage

    # Process narrative
    processor = NarrativeProcessor()
    extraction = processor.process_narrative(data.get('narrative', ''))
    st.session_state.extraction_result = extraction

    # Display urgency banner
    if triage.overall_urgency == UrgencyLevel.EMERGENCY:
        st.markdown("""
        <div class="emergency-banner">
            🚨 EMERGENCY - IMMEDIATE ATTORNEY ATTENTION REQUIRED 🚨
        </div>
        """, unsafe_allow_html=True)
    elif triage.overall_urgency == UrgencyLevel.URGENT:
        st.markdown("""
        <div class="urgent-banner">
            ⚠️ URGENT - Priority handling required within 24-48 hours
        </div>
        """, unsafe_allow_html=True)

    # Summary cards
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Urgency Level",
            triage.overall_urgency.value.upper()
        )

    with col2:
        st.metric(
            "Issues Identified",
            len(issues)
        )

    with col3:
        st.metric(
            "Timeline",
            triage.recommended_timeline.split(" - ")[0]
        )

    # Flags
    if triage.flags:
        st.subheader("⚠️ Triage Flags")
        for flag in triage.flags:
            severity_icon = "🔴" if flag.severity == UrgencyLevel.EMERGENCY else "🟠" if flag.severity == UrgencyLevel.URGENT else "🟡"
            st.markdown(f"""
            <div class="flag-item">
                <strong>{severity_icon} {flag.category}</strong><br>
                {flag.description}<br>
                <em>Action: {flag.action_required}</em>
            </div>
            """, unsafe_allow_html=True)

    # Immediate Actions
    if triage.immediate_actions:
        st.subheader("📋 Immediate Actions Required")
        for action in triage.immediate_actions:
            st.markdown(f"- {action}")

    # Special flags
    col1, col2 = st.columns(2)
    with col1:
        if triage.tro_candidate:
            st.warning("🛡️ **TRO Candidate** - Evaluate for temporary restraining order")
        if triage.safety_plan_needed:
            st.info("📋 **Safety Plan Recommended**")

    with col2:
        if triage.emergency_order_candidate:
            st.error("🚨 **Emergency Order Candidate** - Immediate action may be needed")
        if triage.attorney_escalation_needed:
            st.error(f"⚡ **Escalation Required:** {triage.escalation_reason}")

    # Timeline from narrative
    if extraction.timeline:
        st.subheader("📅 Extracted Timeline")
        for entry in extraction.timeline[:10]:  # Limit display
            st.markdown(f"""
            <div class="timeline-entry">
                <strong>{entry.date_display}</strong> ({entry.category})<br>
                {entry.event}
            </div>
            """, unsafe_allow_html=True)

    # Clarifications needed
    if extraction.clarification_needed:
        st.subheader("❓ Clarifications Needed")
        for clarification in extraction.clarification_needed:
            st.markdown(f"- {clarification}")

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("← Back"):
            st.session_state.step = 4
            st.rerun()
    with col2:
        if st.button("Generate Documents →", type="primary"):
            st.session_state.step = 6
            st.rerun()


def step6_documents():
    """Step 6: Document generation."""
    st.header("Step 6: Generated Documents")

    data = st.session_state.intake_data
    analysis = st.session_state.issue_analysis
    triage = st.session_state.triage_result
    extraction = st.session_state.extraction_result

    # Get issues
    issues = [analysis.primary_issue.issue_type] if analysis.primary_issue else []
    issues.extend([i.issue_type for i in analysis.secondary_issues])

    # Generate documents
    with st.spinner("Generating documents..."):
        documents = generate_all_documents(
            client_name=data.get('client_info', {}).get('name', 'Client'),
            other_party_name=data.get('other_party', {}).get('name', 'Other Party'),
            issues=issues,
            urgency=triage.overall_urgency.value.upper(),
            triage_flags=[f.description for f in triage.flags],
            narrative_summary=extraction.summary,
            timeline=[{
                'date_display': e.date_display,
                'event': e.event,
                'category': e.category,
                'significance': e.significance
            } for e in extraction.timeline],
            key_facts=[{
                'fact_type': f.fact_type,
                'value': f.value,
                'needs_verification': f.needs_verification
            } for f in extraction.key_facts],
            children=data.get('children', []),
            financial_info=data.get('financial', {}),
            client_info=data.get('client_info', {}),
            immediate_actions=triage.immediate_actions,
            clarifications_needed=extraction.clarification_needed
        )

    st.session_state.documents = documents

    st.success(f"✅ Generated {len(documents)} documents")

    # Display and download each document
    for doc in documents:
        with st.expander(f"📄 {doc.title}", expanded=False):
            st.text_area(
                "Content",
                doc.content,
                height=400,
                key=f"doc_{doc.document_type}"
            )
            st.download_button(
                f"📥 Download {doc.title}",
                doc.content,
                file_name=f"{doc.document_type}_{datetime.now().strftime('%Y%m%d')}.txt",
                mime="text/plain",
                key=f"download_{doc.document_type}"
            )

    # Download all button
    st.markdown("---")
    all_content = "\n\n" + "="*70 + "\n\n".join([
        f"{'='*70}\n{doc.title}\n{'='*70}\n\n{doc.content}"
        for doc in documents
    ])

    st.download_button(
        "📥 Download All Documents",
        all_content,
        file_name=f"complete_intake_package_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
        mime="text/plain",
        type="primary"
    )

    # Summary section
    st.markdown("---")
    st.subheader("Next Steps")

    client_name = data.get('client_info', {}).get('name', 'Client')

    if triage.overall_urgency == UrgencyLevel.EMERGENCY:
        st.error(f"""
        **EMERGENCY CASE - {client_name}**

        1. ⚡ Alert supervising attorney IMMEDIATELY
        2. 🛡️ If TRO needed, prepare petition today
        3. 📞 Schedule emergency consultation
        4. 📋 Ensure client has safety resources
        """)
    elif triage.overall_urgency == UrgencyLevel.URGENT:
        st.warning(f"""
        **URGENT CASE - {client_name}**

        1. 📅 Schedule attorney consultation within 24-48 hours
        2. 📋 Review intake summary with attorney
        3. 📑 Begin gathering required documents
        4. 📝 Follow up on clarification items
        """)
    else:
        st.info(f"""
        **CASE - {client_name}**

        1. 📅 Schedule initial consultation
        2. 📑 Send document request list to client
        3. 📋 Review intake summary with attorney
        4. 📝 Follow up on any clarification items
        """)

    if st.button("🔄 Start New Intake"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


def main():
    """Main application entry point."""
    init_session_state()
    render_sidebar()

    # Route to current step
    if st.session_state.step == 1:
        step1_narrative()
    elif st.session_state.step == 2:
        step2_issue_spotting()
    elif st.session_state.step == 3:
        step3_safety_screening()
    elif st.session_state.step == 4:
        step4_client_info()
    elif st.session_state.step == 5:
        step5_triage()
    elif st.session_state.step == 6:
        step6_documents()


if __name__ == "__main__":
    main()
