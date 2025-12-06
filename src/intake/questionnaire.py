"""Dynamic intake questionnaire system."""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from ..utils.config import IssueType, INTAKE_SECTIONS, REQUIRED_DOCUMENTS

class QuestionType(Enum):
    TEXT = "text"
    TEXTAREA = "textarea"
    DATE = "date"
    NUMBER = "number"
    CURRENCY = "currency"
    SELECT = "select"
    MULTISELECT = "multiselect"
    YESNO = "yes_no"
    CHILDREN_LIST = "children_list"
    ASSET_LIST = "asset_list"

@dataclass
class Question:
    """Represents a single intake question."""
    id: str
    text: str
    question_type: QuestionType
    required: bool = True
    options: List[str] = field(default_factory=list)
    help_text: str = ""
    follow_up_trigger: Optional[str] = None
    follow_up_questions: List['Question'] = field(default_factory=list)
    validation_hint: str = ""

@dataclass
class Child:
    """Child information structure."""
    name: str
    date_of_birth: date
    lives_with: str
    school: str
    special_needs: str
    medical_issues: str

@dataclass
class IntakeResponse:
    """Complete intake questionnaire response."""
    # Personal Information
    client_name: str = ""
    client_dob: Optional[date] = None
    client_address: str = ""
    client_phone: str = ""
    client_email: str = ""
    client_employer: str = ""
    client_income: float = 0.0

    # Other Party Information
    other_party_name: str = ""
    other_party_dob: Optional[date] = None
    other_party_address: str = ""
    other_party_employer: str = ""
    other_party_attorney: str = ""

    # Marriage Information
    marriage_date: Optional[date] = None
    marriage_location: str = ""
    separation_date: Optional[date] = None
    prior_marriages: bool = False
    prior_marriage_details: str = ""

    # Children
    has_children: bool = False
    children: List[Child] = field(default_factory=list)
    current_custody_arrangement: str = ""
    custody_order_exists: bool = False

    # Financial
    real_estate: List[Dict[str, Any]] = field(default_factory=list)
    vehicles: List[Dict[str, Any]] = field(default_factory=list)
    bank_accounts_approx: float = 0.0
    retirement_accounts_approx: float = 0.0
    debts_approx: float = 0.0
    monthly_expenses: float = 0.0

    # Case History
    prior_court_cases: bool = False
    prior_case_details: str = ""
    existing_court_orders: List[str] = field(default_factory=list)
    pending_court_dates: List[date] = field(default_factory=list)

    # Narrative
    situation_description: str = ""
    desired_outcome: str = ""
    immediate_concerns: str = ""

    # Safety
    safety_concerns: bool = False
    safety_details: str = ""
    dv_history: bool = False
    dv_details: str = ""


class IntakeQuestionnaire:
    """Dynamic intake questionnaire builder and processor."""

    def __init__(self):
        self.base_questions = self._build_base_questions()
        self.issue_specific_questions = self._build_issue_specific_questions()

    def _build_base_questions(self) -> List[Question]:
        """Build the standard intake questions."""
        questions = []

        # Opening narrative - most important
        questions.append(Question(
            id="situation_description",
            text="Please describe your situation in your own words. What brings you here today?",
            question_type=QuestionType.TEXTAREA,
            required=True,
            help_text="Take your time. Include as much detail as you feel comfortable sharing."
        ))

        questions.append(Question(
            id="client_stated_issue",
            text="What do you think is the main legal issue you need help with?",
            question_type=QuestionType.SELECT,
            options=[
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
            help_text="Select the option that best describes your situation"
        ))

        questions.append(Question(
            id="desired_outcome",
            text="What outcome are you hoping to achieve?",
            question_type=QuestionType.TEXTAREA,
            help_text="What would an ideal resolution look like for you?"
        ))

        # Safety screening - CRITICAL
        questions.append(Question(
            id="safety_concerns",
            text="Do you have any immediate safety concerns for yourself or your children?",
            question_type=QuestionType.YESNO,
            required=True,
            follow_up_trigger="yes",
            follow_up_questions=[
                Question(
                    id="safety_details",
                    text="Please describe your safety concerns. Are you in a safe location right now?",
                    question_type=QuestionType.TEXTAREA,
                    required=True
                ),
                Question(
                    id="police_involved",
                    text="Have the police been involved?",
                    question_type=QuestionType.YESNO
                ),
                Question(
                    id="need_immediate_protection",
                    text="Do you need immediate protection (restraining order/order of protection)?",
                    question_type=QuestionType.YESNO
                )
            ]
        ))

        questions.append(Question(
            id="dv_history",
            text="Has there been any history of domestic violence, abuse, or threats in this relationship?",
            question_type=QuestionType.YESNO,
            follow_up_trigger="yes",
            follow_up_questions=[
                Question(
                    id="dv_details",
                    text="Please describe what has occurred. Include dates if you can remember them.",
                    question_type=QuestionType.TEXTAREA
                ),
                Question(
                    id="dv_documented",
                    text="Is any of this documented? (Police reports, medical records, photos, etc.)",
                    question_type=QuestionType.YESNO
                )
            ]
        ))

        # Personal Information
        questions.extend([
            Question(id="client_name", text="Your full legal name", question_type=QuestionType.TEXT, required=True),
            Question(id="client_dob", text="Your date of birth", question_type=QuestionType.DATE, required=True),
            Question(id="client_address", text="Your current address", question_type=QuestionType.TEXTAREA),
            Question(id="client_phone", text="Best phone number to reach you", question_type=QuestionType.TEXT, required=True),
            Question(id="client_email", text="Email address", question_type=QuestionType.TEXT),
            Question(id="client_employer", text="Current employer (or 'Unemployed' / 'Self-employed')", question_type=QuestionType.TEXT),
            Question(id="client_income", text="Approximate annual income", question_type=QuestionType.CURRENCY),
        ])

        # Other Party
        questions.extend([
            Question(id="other_party_name", text="Other party's full legal name", question_type=QuestionType.TEXT, required=True),
            Question(id="other_party_dob", text="Other party's date of birth (if known)", question_type=QuestionType.DATE, required=False),
            Question(id="other_party_address", text="Other party's current address (if known)", question_type=QuestionType.TEXTAREA, required=False),
            Question(id="other_party_attorney", text="Does the other party have an attorney? If yes, provide name if known.", question_type=QuestionType.TEXT, required=False),
        ])

        # Marriage
        questions.extend([
            Question(
                id="is_married",
                text="Are you currently married to the other party?",
                question_type=QuestionType.YESNO,
                follow_up_trigger="yes",
                follow_up_questions=[
                    Question(id="marriage_date", text="Date of marriage", question_type=QuestionType.DATE),
                    Question(id="marriage_location", text="Where were you married? (City, State)", question_type=QuestionType.TEXT),
                    Question(id="separation_date", text="Date of separation (if separated)", question_type=QuestionType.DATE, required=False),
                ]
            ),
        ])

        # Children
        questions.append(Question(
            id="has_children",
            text="Do you have any children with the other party?",
            question_type=QuestionType.YESNO,
            follow_up_trigger="yes",
            follow_up_questions=[
                Question(
                    id="children",
                    text="Please provide information for each child",
                    question_type=QuestionType.CHILDREN_LIST
                ),
                Question(
                    id="current_custody_arrangement",
                    text="Describe the current living/custody arrangement for the children",
                    question_type=QuestionType.TEXTAREA,
                    help_text="Where do they live? How is time divided? Is this arrangement formal (court-ordered) or informal?"
                ),
                Question(
                    id="custody_order_exists",
                    text="Is there an existing court order regarding custody or parenting time?",
                    question_type=QuestionType.YESNO
                )
            ]
        ))

        # Court History
        questions.extend([
            Question(
                id="prior_court_cases",
                text="Have you had any prior court cases with this person?",
                question_type=QuestionType.YESNO,
                follow_up_trigger="yes",
                follow_up_questions=[
                    Question(
                        id="prior_case_details",
                        text="Please describe any prior court cases (court, case number if known, outcome)",
                        question_type=QuestionType.TEXTAREA
                    ),
                    Question(
                        id="existing_court_orders",
                        text="List any existing court orders currently in effect",
                        question_type=QuestionType.TEXTAREA
                    )
                ]
            ),
            Question(
                id="pending_court_dates",
                text="Do you have any upcoming court dates? If yes, when?",
                question_type=QuestionType.TEXTAREA,
                required=False
            )
        ])

        # Immediate concerns
        questions.append(Question(
            id="immediate_concerns",
            text="What is your most immediate concern or the most urgent issue you need addressed?",
            question_type=QuestionType.TEXTAREA,
            help_text="What keeps you up at night? What needs to happen first?"
        ))

        return questions

    def _build_issue_specific_questions(self) -> Dict[IssueType, List[Question]]:
        """Build questions specific to each issue type."""
        specific = {}

        # Custody-specific
        specific[IssueType.CUSTODY] = [
            Question(
                id="custody_type_sought",
                text="What type of custody arrangement are you seeking?",
                question_type=QuestionType.SELECT,
                options=["Sole custody", "Joint custody", "Primary physical custody", "Not sure"]
            ),
            Question(
                id="parenting_concerns",
                text="Do you have any concerns about the other parent's parenting?",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="child_preferences",
                text="Have the children expressed preferences about where they want to live? (if age appropriate)",
                question_type=QuestionType.TEXTAREA,
                required=False
            ),
        ]

        # Financial-specific
        specific[IssueType.CHILD_SUPPORT] = [
            Question(
                id="current_support",
                text="Is there currently a child support order in place?",
                question_type=QuestionType.YESNO
            ),
            Question(
                id="current_support_amount",
                text="If yes, what is the current monthly support amount?",
                question_type=QuestionType.CURRENCY,
                required=False
            ),
            Question(
                id="other_parent_income",
                text="What is the other parent's approximate annual income?",
                question_type=QuestionType.CURRENCY
            ),
            Question(
                id="childcare_costs",
                text="Monthly childcare/daycare costs",
                question_type=QuestionType.CURRENCY
            ),
            Question(
                id="health_insurance",
                text="Who currently provides health insurance for the children?",
                question_type=QuestionType.TEXT
            ),
        ]

        specific[IssueType.SPOUSAL_SUPPORT] = [
            Question(
                id="income_disparity",
                text="Describe the income difference between you and your spouse",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="standard_of_living",
                text="Describe your standard of living during the marriage",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="education_career",
                text="Did you sacrifice education or career opportunities during the marriage?",
                question_type=QuestionType.TEXTAREA,
                required=False
            ),
        ]

        # DV-specific
        specific[IssueType.DOMESTIC_VIOLENCE] = [
            Question(
                id="most_recent_incident",
                text="When was the most recent incident?",
                question_type=QuestionType.DATE
            ),
            Question(
                id="incident_description",
                text="Describe what happened during the most recent incident",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="pattern_of_abuse",
                text="Has this been a pattern? Describe the history.",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="weapons",
                text="Are there weapons in the home or has a weapon been used or threatened?",
                question_type=QuestionType.YESNO
            ),
            Question(
                id="children_witnessed",
                text="Have the children witnessed any incidents?",
                question_type=QuestionType.YESNO
            ),
            Question(
                id="safe_location",
                text="Do you have a safe place to stay?",
                question_type=QuestionType.YESNO
            ),
        ]

        # Property-specific
        specific[IssueType.PROPERTY_DIVISION] = [
            Question(
                id="marital_home",
                text="Do you own a home together? Approximate value and mortgage balance?",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="retirement_accounts",
                text="List all retirement accounts (401k, IRA, pension) with approximate values",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="business_ownership",
                text="Does either party own a business?",
                question_type=QuestionType.TEXTAREA,
                required=False
            ),
            Question(
                id="significant_debts",
                text="List any significant debts (mortgage, car loans, credit cards, student loans)",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="prenup",
                text="Is there a prenuptial or postnuptial agreement?",
                question_type=QuestionType.YESNO
            ),
        ]

        # Relocation
        specific[IssueType.RELOCATION] = [
            Question(
                id="proposed_location",
                text="Where are you proposing to relocate?",
                question_type=QuestionType.TEXT
            ),
            Question(
                id="relocation_reason",
                text="What is the reason for the proposed relocation?",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="proposed_schedule",
                text="What parenting schedule are you proposing after relocation?",
                question_type=QuestionType.TEXTAREA
            ),
            Question(
                id="other_parent_position",
                text="Does the other parent consent to the relocation?",
                question_type=QuestionType.SELECT,
                options=["Yes", "No", "Unknown", "Haven't discussed yet"]
            ),
        ]

        return specific

    def get_questions_for_issues(self, issues: List[IssueType]) -> List[Question]:
        """Get all relevant questions for identified issues."""
        questions = self.base_questions.copy()

        for issue in issues:
            if issue in self.issue_specific_questions:
                questions.extend(self.issue_specific_questions[issue])

        return questions

    def get_required_documents(self, issues: List[IssueType]) -> List[str]:
        """Get list of required documents based on issues."""
        documents = set()

        for issue in issues:
            if issue in REQUIRED_DOCUMENTS:
                documents.update(REQUIRED_DOCUMENTS[issue])

        return sorted(list(documents))
