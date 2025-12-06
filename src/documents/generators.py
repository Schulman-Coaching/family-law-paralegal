"""Document generation module - creates legal documents from intake data."""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import date, datetime
from io import BytesIO

try:
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

from ..utils.config import IssueType, REQUIRED_DOCUMENTS


@dataclass
class GeneratedDocument:
    """A generated document."""
    title: str
    document_type: str
    content: str
    file_bytes: Optional[bytes] = None
    format: str = "txt"


class IntakeSummaryGenerator:
    """Generates intake summary for attorney review."""

    def generate(
        self,
        client_name: str,
        other_party_name: str,
        issues: List[IssueType],
        urgency: str,
        triage_flags: List[str],
        narrative_summary: str,
        timeline: List[Dict],
        key_facts: List[Dict],
        children: List[Dict],
        financial_summary: Dict,
        documents_needed: List[str],
        immediate_actions: List[str],
        clarifications_needed: List[str]
    ) -> GeneratedDocument:
        """Generate comprehensive intake summary."""

        content = []

        # Header
        content.append("=" * 70)
        content.append("INTAKE SUMMARY - CONFIDENTIAL ATTORNEY WORK PRODUCT")
        content.append("=" * 70)
        content.append(f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
        content.append("")

        # Urgency Banner
        if urgency in ["EMERGENCY", "URGENT"]:
            content.append("*" * 70)
            content.append(f"*** {urgency} - IMMEDIATE ATTORNEY ATTENTION REQUIRED ***")
            content.append("*" * 70)
            content.append("")

        # Parties
        content.append("-" * 40)
        content.append("PARTIES")
        content.append("-" * 40)
        content.append(f"Client: {client_name}")
        content.append(f"Opposing Party: {other_party_name}")
        content.append("")

        # Issues Identified
        content.append("-" * 40)
        content.append("LEGAL ISSUES IDENTIFIED")
        content.append("-" * 40)
        for i, issue in enumerate(issues, 1):
            issue_name = issue.value if hasattr(issue, 'value') else str(issue)
            content.append(f"{i}. {issue_name.replace('_', ' ').title()}")
        content.append("")

        # Urgency Assessment
        content.append("-" * 40)
        content.append("TRIAGE ASSESSMENT")
        content.append("-" * 40)
        content.append(f"Urgency Level: {urgency}")
        if triage_flags:
            content.append("")
            content.append("Flags Raised:")
            for flag in triage_flags:
                content.append(f"  ⚠ {flag}")
        content.append("")

        # Immediate Actions Required
        if immediate_actions:
            content.append("-" * 40)
            content.append("IMMEDIATE ACTIONS REQUIRED")
            content.append("-" * 40)
            for action in immediate_actions:
                content.append(f"  □ {action}")
            content.append("")

        # Situation Summary
        content.append("-" * 40)
        content.append("SITUATION SUMMARY")
        content.append("-" * 40)
        content.append(narrative_summary)
        content.append("")

        # Children
        if children:
            content.append("-" * 40)
            content.append("CHILDREN")
            content.append("-" * 40)
            for child in children:
                name = child.get('name', 'Unknown')
                dob = child.get('date_of_birth', 'Unknown')
                lives_with = child.get('lives_with', 'Unknown')
                content.append(f"  • {name} (DOB: {dob}) - Lives with: {lives_with}")
                if child.get('special_needs'):
                    content.append(f"    Special needs: {child['special_needs']}")
            content.append("")

        # Key Facts
        if key_facts:
            content.append("-" * 40)
            content.append("KEY FACTS EXTRACTED")
            content.append("-" * 40)
            for fact in key_facts:
                fact_type = fact.get('fact_type', 'Unknown').replace('_', ' ').title()
                value = fact.get('value', '')
                verification = " [NEEDS VERIFICATION]" if fact.get('needs_verification') else ""
                content.append(f"  • {fact_type}: {value}{verification}")
            content.append("")

        # Timeline
        if timeline:
            content.append("-" * 40)
            content.append("CHRONOLOGY OF EVENTS")
            content.append("-" * 40)
            for entry in timeline:
                date_str = entry.get('date_display', 'Unknown date')
                event = entry.get('event', '')
                significance = entry.get('significance', '')
                content.append(f"  [{date_str}]")
                content.append(f"    {event}")
                if significance:
                    content.append(f"    Significance: {significance}")
                content.append("")

        # Financial Summary
        if financial_summary:
            content.append("-" * 40)
            content.append("FINANCIAL OVERVIEW")
            content.append("-" * 40)
            for key, value in financial_summary.items():
                label = key.replace('_', ' ').title()
                if isinstance(value, (int, float)):
                    content.append(f"  {label}: ${value:,.2f}")
                else:
                    content.append(f"  {label}: {value}")
            content.append("")

        # Clarifications Needed
        if clarifications_needed:
            content.append("-" * 40)
            content.append("CLARIFICATIONS NEEDED FROM CLIENT")
            content.append("-" * 40)
            for clarification in clarifications_needed:
                content.append(f"  ? {clarification}")
            content.append("")

        # Documents Needed
        content.append("-" * 40)
        content.append("DOCUMENTS TO REQUEST")
        content.append("-" * 40)
        for doc in documents_needed:
            content.append(f"  □ {doc}")
        content.append("")

        # Footer
        content.append("=" * 70)
        content.append("END OF INTAKE SUMMARY")
        content.append("=" * 70)

        full_content = "\n".join(content)

        return GeneratedDocument(
            title=f"Intake Summary - {client_name}",
            document_type="intake_summary",
            content=full_content,
            format="txt"
        )


class ChronologyGenerator:
    """Generates detailed chronology document."""

    def generate(
        self,
        client_name: str,
        case_caption: str,
        timeline: List[Dict],
        events: List[Dict]
    ) -> GeneratedDocument:
        """Generate chronology of events document."""

        content = []

        content.append("CHRONOLOGY OF EVENTS")
        content.append("=" * 50)
        content.append("")
        content.append(f"Client: {client_name}")
        content.append(f"Case: {case_caption}")
        content.append(f"Prepared: {datetime.now().strftime('%B %d, %Y')}")
        content.append("")
        content.append("-" * 50)
        content.append("")

        # Group events by category
        categories = {}
        for entry in timeline:
            cat = entry.get('category', 'other')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(entry)

        # Print chronologically first
        content.append("CHRONOLOGICAL TIMELINE")
        content.append("-" * 30)
        content.append("")

        sorted_timeline = sorted(
            timeline,
            key=lambda x: (x.get('date') is None, x.get('date') or date.max)
        )

        for entry in sorted_timeline:
            date_str = entry.get('date_display', 'Date Unknown')
            event = entry.get('event', '')
            category = entry.get('category', '').upper()

            content.append(f"[{date_str}] ({category})")
            content.append(f"  {event}")
            content.append("")

        # Then by category
        content.append("")
        content.append("EVENTS BY CATEGORY")
        content.append("-" * 30)

        category_order = [
            'domestic_violence', 'court', 'custody', 'financial',
            'separation', 'property', 'communication', 'other'
        ]

        for cat in category_order:
            if cat in categories:
                content.append("")
                content.append(f"{cat.replace('_', ' ').upper()}")
                content.append("~" * 20)
                for entry in categories[cat]:
                    date_str = entry.get('date_display', 'Unknown')
                    event = entry.get('event', '')
                    content.append(f"  • [{date_str}] {event}")

        content.append("")
        content.append("-" * 50)
        content.append("Note: Dates marked with ~ are approximate")

        return GeneratedDocument(
            title=f"Chronology - {client_name}",
            document_type="chronology",
            content="\n".join(content),
            format="txt"
        )


class DocumentRequestListGenerator:
    """Generates document request list for client."""

    def generate(
        self,
        client_name: str,
        issues: List[IssueType],
        existing_documents: List[str] = None
    ) -> GeneratedDocument:
        """Generate document request list."""

        content = []

        content.append("DOCUMENT REQUEST LIST")
        content.append("=" * 50)
        content.append("")
        content.append(f"Client: {client_name}")
        content.append(f"Date: {datetime.now().strftime('%B %d, %Y')}")
        content.append("")
        content.append("Please gather the following documents as soon as possible.")
        content.append("Check each item as you locate it.")
        content.append("")
        content.append("-" * 50)
        content.append("")

        # Collect all required documents
        all_docs = set()
        for issue in issues:
            if issue in REQUIRED_DOCUMENTS:
                all_docs.update(REQUIRED_DOCUMENTS[issue])

        # Remove any already provided
        if existing_documents:
            all_docs -= set(existing_documents)

        # Categorize documents
        categories = {
            "Financial Documents": [],
            "Court Documents": [],
            "Children's Records": [],
            "Property Documents": [],
            "Communication Records": [],
            "Evidence": [],
            "Other": []
        }

        for doc in sorted(all_docs):
            doc_lower = doc.lower()
            if any(word in doc_lower for word in ['tax', 'pay', 'income', 'bank', 'financial', 'expense', 'debt', 'account']):
                categories["Financial Documents"].append(doc)
            elif any(word in doc_lower for word in ['court', 'order', 'custody', 'parenting']):
                categories["Court Documents"].append(doc)
            elif any(word in doc_lower for word in ['school', 'medical', 'child', 'birth']):
                categories["Children's Records"].append(doc)
            elif any(word in doc_lower for word in ['property', 'deed', 'title', 'mortgage', 'vehicle']):
                categories["Property Documents"].append(doc)
            elif any(word in doc_lower for word in ['communication', 'message', 'email', 'text']):
                categories["Communication Records"].append(doc)
            elif any(word in doc_lower for word in ['photo', 'police', 'report', 'witness']):
                categories["Evidence"].append(doc)
            else:
                categories["Other"].append(doc)

        # Output by category
        for category, docs in categories.items():
            if docs:
                content.append(f"{category.upper()}")
                content.append("-" * 25)
                for doc in docs:
                    content.append(f"  □ {doc}")
                content.append("")

        # Tips section
        content.append("")
        content.append("=" * 50)
        content.append("TIPS FOR GATHERING DOCUMENTS")
        content.append("=" * 50)
        content.append("""
• Make copies of everything - never provide originals unless requested
• If you can't find a document, note where it might be located
• Bank statements can often be downloaded from online banking
• Tax returns can be requested from the IRS (Form 4506-T)
• Medical records require a signed release form
• Keep all documents in a safe location the other party cannot access
• If a document is with the other party, let us know
""")

        return GeneratedDocument(
            title=f"Document Request - {client_name}",
            document_type="document_request",
            content="\n".join(content),
            format="txt"
        )


class NetWorthStatementDraftGenerator:
    """Generates draft statement of net worth."""

    def generate(
        self,
        client_info: Dict,
        financial_info: Dict,
        children: List[Dict]
    ) -> GeneratedDocument:
        """Generate draft statement of net worth."""

        content = []

        content.append("STATEMENT OF NET WORTH - DRAFT")
        content.append("=" * 60)
        content.append("")
        content.append("*** THIS IS A DRAFT FOR ATTORNEY REVIEW ***")
        content.append("*** CLIENT MUST VERIFY ALL INFORMATION ***")
        content.append("")
        content.append(f"Date Prepared: {datetime.now().strftime('%B %d, %Y')}")
        content.append("")

        # Party Information
        content.append("-" * 40)
        content.append("PARTY INFORMATION")
        content.append("-" * 40)
        content.append(f"Name: {client_info.get('name', '[REQUIRED]')}")
        content.append(f"Address: {client_info.get('address', '[REQUIRED]')}")
        content.append(f"Date of Birth: {client_info.get('dob', '[REQUIRED]')}")
        content.append(f"Employer: {client_info.get('employer', '[REQUIRED]')}")
        content.append("")

        # Income
        content.append("-" * 40)
        content.append("INCOME")
        content.append("-" * 40)
        income = financial_info.get('income', 0)
        content.append(f"Annual Gross Income: ${income:,.2f}" if income else "Annual Gross Income: $[REQUIRED]")
        content.append(f"Monthly Gross Income: ${income/12:,.2f}" if income else "Monthly Gross Income: $[REQUIRED]")
        content.append("")
        content.append("Income Sources:")
        content.append("  □ Employment wages: $________")
        content.append("  □ Self-employment: $________")
        content.append("  □ Rental income: $________")
        content.append("  □ Investment income: $________")
        content.append("  □ Other: $________")
        content.append("")

        # Expenses
        content.append("-" * 40)
        content.append("MONTHLY EXPENSES")
        content.append("-" * 40)
        expenses = financial_info.get('monthly_expenses', 0)
        content.append(f"Total Monthly Expenses: ${expenses:,.2f}" if expenses else "Total Monthly Expenses: $[TO BE COMPLETED]")
        content.append("")
        content.append("Expense Categories (monthly):")
        expense_categories = [
            "Housing (mortgage/rent)", "Utilities", "Food/groceries",
            "Transportation", "Insurance", "Medical", "Childcare",
            "Children's expenses", "Clothing", "Personal care",
            "Entertainment", "Debt payments", "Other"
        ]
        for cat in expense_categories:
            content.append(f"  □ {cat}: $________")
        content.append("")

        # Assets
        content.append("-" * 40)
        content.append("ASSETS")
        content.append("-" * 40)

        content.append("Real Property:")
        real_estate = financial_info.get('real_estate', [])
        if real_estate:
            for prop in real_estate:
                content.append(f"  • {prop.get('address', '[ADDRESS]')}")
                content.append(f"    Value: ${prop.get('value', '[VALUE]'):,}")
                content.append(f"    Mortgage Balance: ${prop.get('mortgage', '[BALANCE]'):,}")
        else:
            content.append("  [TO BE COMPLETED]")
        content.append("")

        content.append("Bank Accounts:")
        bank = financial_info.get('bank_accounts_approx', 0)
        content.append(f"  Approximate Total: ${bank:,.2f}" if bank else "  [TO BE COMPLETED]")
        content.append("  Individual accounts to be itemized")
        content.append("")

        content.append("Retirement Accounts:")
        retirement = financial_info.get('retirement_accounts_approx', 0)
        content.append(f"  Approximate Total: ${retirement:,.2f}" if retirement else "  [TO BE COMPLETED]")
        content.append("  Individual accounts to be itemized")
        content.append("")

        content.append("Vehicles:")
        vehicles = financial_info.get('vehicles', [])
        if vehicles:
            for v in vehicles:
                content.append(f"  • {v.get('description', '[VEHICLE]')}: ${v.get('value', 0):,}")
        else:
            content.append("  [TO BE COMPLETED]")
        content.append("")

        # Liabilities
        content.append("-" * 40)
        content.append("LIABILITIES")
        content.append("-" * 40)
        debts = financial_info.get('debts_approx', 0)
        content.append(f"Total Approximate Debts: ${debts:,.2f}" if debts else "Total Debts: [TO BE COMPLETED]")
        content.append("")
        content.append("Itemized Debts:")
        content.append("  □ Mortgage: $________")
        content.append("  □ Auto loans: $________")
        content.append("  □ Credit cards: $________")
        content.append("  □ Student loans: $________")
        content.append("  □ Personal loans: $________")
        content.append("  □ Other: $________")
        content.append("")

        # Children Section
        if children:
            content.append("-" * 40)
            content.append("CHILDREN")
            content.append("-" * 40)
            for child in children:
                content.append(f"  Name: {child.get('name', '[NAME]')}")
                content.append(f"  Date of Birth: {child.get('date_of_birth', '[DOB]')}")
                content.append(f"  Resides with: {child.get('lives_with', '[RESIDENCE]')}")
                content.append("")

        # Certification placeholder
        content.append("")
        content.append("-" * 40)
        content.append("CERTIFICATION")
        content.append("-" * 40)
        content.append("")
        content.append("I certify that the foregoing statements are true and correct.")
        content.append("")
        content.append("_________________________________    _______________")
        content.append("Signature                            Date")
        content.append("")
        content.append("")
        content.append("*** DRAFT - REQUIRES ATTORNEY REVIEW AND CLIENT VERIFICATION ***")

        return GeneratedDocument(
            title=f"Statement of Net Worth Draft - {client_info.get('name', 'Client')}",
            document_type="net_worth_draft",
            content="\n".join(content),
            format="txt"
        )


class IntakeQuestionnaireGenerator:
    """Generates blank intake questionnaire."""

    def generate(self, issues: List[IssueType] = None) -> GeneratedDocument:
        """Generate intake questionnaire."""

        content = []

        content.append("FAMILY LAW INTAKE QUESTIONNAIRE")
        content.append("=" * 60)
        content.append("")
        content.append("Please complete this questionnaire as thoroughly as possible.")
        content.append("All information is confidential and protected by attorney-client privilege.")
        content.append("")
        content.append(f"Date: {datetime.now().strftime('%B %d, %Y')}")
        content.append("")

        # Section 1: Personal Information
        content.append("-" * 50)
        content.append("SECTION 1: YOUR INFORMATION")
        content.append("-" * 50)
        personal_fields = [
            "Full Legal Name", "Date of Birth", "Social Security Number (last 4)",
            "Current Address", "City, State, ZIP", "Home Phone", "Cell Phone",
            "Email Address", "Employer Name", "Employer Address",
            "Job Title", "Annual Gross Income"
        ]
        for field in personal_fields:
            content.append(f"{field}: _________________________________")
        content.append("")

        # Section 2: Other Party
        content.append("-" * 50)
        content.append("SECTION 2: OTHER PARTY INFORMATION")
        content.append("-" * 50)
        other_fields = [
            "Full Legal Name", "Date of Birth (if known)", "Current Address (if known)",
            "Employer (if known)", "Attorney Name (if any)", "Attorney Phone"
        ]
        for field in other_fields:
            content.append(f"{field}: _________________________________")
        content.append("")

        # Section 3: Marriage Information
        content.append("-" * 50)
        content.append("SECTION 3: MARRIAGE INFORMATION")
        content.append("-" * 50)
        content.append("Date of Marriage: _________________________________")
        content.append("Place of Marriage (City, State): _________________________________")
        content.append("Date of Separation: _________________________________")
        content.append("Have either of you been married before? □ Yes □ No")
        content.append("If yes, explain: _________________________________")
        content.append("")

        # Section 4: Children
        content.append("-" * 50)
        content.append("SECTION 4: CHILDREN")
        content.append("-" * 50)
        content.append("Do you have children with the other party? □ Yes □ No")
        content.append("")
        content.append("If yes, list each child:")
        for i in range(1, 5):
            content.append(f"Child {i}:")
            content.append(f"  Name: _________________________________")
            content.append(f"  Date of Birth: _____________  Age: _____")
            content.append(f"  Currently lives with: _________________________________")
            content.append(f"  School: _________________________________")
            content.append(f"  Special needs/medical issues: _________________________________")
            content.append("")
        content.append("Current custody arrangement (formal or informal):")
        content.append("_________________________________________________")
        content.append("_________________________________________________")
        content.append("")

        # Section 5: Safety
        content.append("-" * 50)
        content.append("SECTION 5: SAFETY CONCERNS (IMPORTANT)")
        content.append("-" * 50)
        content.append("Do you have any safety concerns? □ Yes □ No")
        content.append("If yes, explain: _________________________________")
        content.append("_________________________________________________")
        content.append("")
        content.append("Has there been any domestic violence? □ Yes □ No")
        content.append("If yes, describe (include dates if possible):")
        content.append("_________________________________________________")
        content.append("_________________________________________________")
        content.append("_________________________________________________")
        content.append("")
        content.append("Have police ever been called? □ Yes □ No")
        content.append("Are there any protective orders? □ Yes □ No")
        content.append("")

        # Section 6: Financial
        content.append("-" * 50)
        content.append("SECTION 6: FINANCIAL INFORMATION")
        content.append("-" * 50)
        content.append("Your annual income: $_________________")
        content.append("Other party's annual income (estimate): $_________________")
        content.append("")
        content.append("Real estate owned (address, approximate value, mortgage balance):")
        content.append("_________________________________________________")
        content.append("_________________________________________________")
        content.append("")
        content.append("Approximate total value of:")
        content.append("  Bank accounts: $_________________")
        content.append("  Retirement accounts: $_________________")
        content.append("  Investment accounts: $_________________")
        content.append("  Vehicles: $_________________")
        content.append("")
        content.append("Approximate total debt: $_________________")
        content.append("")

        # Section 7: Narrative
        content.append("-" * 50)
        content.append("SECTION 7: YOUR SITUATION")
        content.append("-" * 50)
        content.append("Please describe your situation and what brings you here today:")
        for _ in range(10):
            content.append("_________________________________________________")
        content.append("")
        content.append("What outcome are you hoping to achieve?")
        for _ in range(5):
            content.append("_________________________________________________")
        content.append("")
        content.append("What is your most urgent concern right now?")
        for _ in range(3):
            content.append("_________________________________________________")
        content.append("")

        # Section 8: Court History
        content.append("-" * 50)
        content.append("SECTION 8: COURT HISTORY")
        content.append("-" * 50)
        content.append("Have you had any prior court cases with this person? □ Yes □ No")
        content.append("If yes, describe (include court, case number if known):")
        content.append("_________________________________________________")
        content.append("_________________________________________________")
        content.append("")
        content.append("Do you have any upcoming court dates? □ Yes □ No")
        content.append("If yes, when and where: _________________________________")
        content.append("")

        # Signature
        content.append("-" * 50)
        content.append("CERTIFICATION")
        content.append("-" * 50)
        content.append("")
        content.append("I certify that the information provided is true and complete")
        content.append("to the best of my knowledge.")
        content.append("")
        content.append("_________________________________    _______________")
        content.append("Signature                            Date")

        return GeneratedDocument(
            title="Family Law Intake Questionnaire",
            document_type="intake_questionnaire",
            content="\n".join(content),
            format="txt"
        )


def generate_all_documents(
    client_name: str,
    other_party_name: str,
    issues: List[IssueType],
    urgency: str,
    triage_flags: List[str],
    narrative_summary: str,
    timeline: List[Dict],
    key_facts: List[Dict],
    children: List[Dict],
    financial_info: Dict,
    client_info: Dict,
    immediate_actions: List[str],
    clarifications_needed: List[str]
) -> List[GeneratedDocument]:
    """Generate all relevant documents for a case."""

    documents = []

    # Always generate intake summary
    summary_gen = IntakeSummaryGenerator()
    documents_needed = []
    for issue in issues:
        if issue in REQUIRED_DOCUMENTS:
            documents_needed.extend(REQUIRED_DOCUMENTS[issue])
    documents_needed = list(set(documents_needed))

    documents.append(summary_gen.generate(
        client_name=client_name,
        other_party_name=other_party_name,
        issues=issues,
        urgency=urgency,
        triage_flags=triage_flags,
        narrative_summary=narrative_summary,
        timeline=timeline,
        key_facts=key_facts,
        children=children,
        financial_summary=financial_info,
        documents_needed=documents_needed,
        immediate_actions=immediate_actions,
        clarifications_needed=clarifications_needed
    ))

    # Generate chronology
    chrono_gen = ChronologyGenerator()
    documents.append(chrono_gen.generate(
        client_name=client_name,
        case_caption=f"{client_name} v. {other_party_name}",
        timeline=timeline,
        events=[]
    ))

    # Generate document request list
    doc_req_gen = DocumentRequestListGenerator()
    documents.append(doc_req_gen.generate(
        client_name=client_name,
        issues=issues
    ))

    # Generate net worth draft if financial issues present
    financial_issues = {
        IssueType.DIVORCE, IssueType.PROPERTY_DIVISION,
        IssueType.CHILD_SUPPORT, IssueType.SPOUSAL_SUPPORT
    }
    if any(issue in financial_issues for issue in issues):
        nw_gen = NetWorthStatementDraftGenerator()
        documents.append(nw_gen.generate(
            client_info=client_info,
            financial_info=financial_info,
            children=children
        ))

    return documents
