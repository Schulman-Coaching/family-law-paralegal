"""Configuration and constants for family law paralegal system."""

from enum import Enum
from typing import Dict, List

class IssueType(Enum):
    CUSTODY = "custody"
    VISITATION = "visitation"
    RELOCATION = "relocation"
    CHILD_SUPPORT = "child_support"
    SPOUSAL_SUPPORT = "spousal_support"
    DOMESTIC_VIOLENCE = "domestic_violence"
    DIVORCE = "divorce"
    PROPERTY_DIVISION = "property_division"
    PATERNITY = "paternity"
    MODIFICATION = "modification"
    ENFORCEMENT = "enforcement"
    PROTECTIVE_ORDER = "protective_order"

class UrgencyLevel(Enum):
    EMERGENCY = "emergency"  # Same day - TRO, child safety, DV
    URGENT = "urgent"        # Within 48 hours
    HIGH = "high"            # Within 1 week
    STANDARD = "standard"    # Normal processing
    LOW = "low"              # Informational/planning

# Keywords and patterns for issue spotting
ISSUE_INDICATORS: Dict[IssueType, List[str]] = {
    IssueType.CUSTODY: [
        "custody", "who gets the kids", "where will children live",
        "primary residence", "legal custody", "physical custody",
        "decision making", "parental rights", "sole custody", "joint custody"
    ],
    IssueType.VISITATION: [
        "visitation", "parenting time", "schedule", "weekends",
        "holidays", "summer", "access", "see my kids", "visits"
    ],
    IssueType.RELOCATION: [
        "move", "relocate", "moving away", "out of state",
        "different city", "taking the kids", "job transfer"
    ],
    IssueType.CHILD_SUPPORT: [
        "child support", "pay for kids", "financial support",
        "medical expenses", "daycare", "extracurricular", "college"
    ],
    IssueType.SPOUSAL_SUPPORT: [
        "alimony", "spousal support", "maintenance", "spousal maintenance",
        "support payments", "lifestyle", "income disparity"
    ],
    IssueType.DOMESTIC_VIOLENCE: [
        "hit", "abuse", "violent", "threatened", "scared", "hurt",
        "assault", "DV", "restraining order", "protection", "stalking",
        "harassment", "controlling", "intimidation", "weapon", "choked"
    ],
    IssueType.DIVORCE: [
        "divorce", "separation", "end marriage", "dissolve",
        "irreconcilable", "split up", "filing for divorce"
    ],
    IssueType.PROPERTY_DIVISION: [
        "house", "property", "assets", "bank accounts", "retirement",
        "401k", "pension", "business", "debt", "mortgage", "equitable distribution"
    ],
    IssueType.PATERNITY: [
        "paternity", "father", "biological", "DNA", "not the father",
        "establish paternity", "acknowledge"
    ],
    IssueType.MODIFICATION: [
        "change", "modify", "modification", "circumstances changed",
        "lost job", "new job", "income change", "moved"
    ],
    IssueType.ENFORCEMENT: [
        "not paying", "violating", "won't follow", "contempt",
        "ignoring order", "not complying", "enforcement"
    ],
    IssueType.PROTECTIVE_ORDER: [
        "order of protection", "TRO", "temporary restraining",
        "stay away", "no contact", "protective order"
    ]
}

# Emergency triggers - immediate attorney escalation
EMERGENCY_TRIGGERS = [
    "hit", "abuse", "threatened to kill", "weapon", "gun",
    "child in danger", "kidnap", "took the kids", "won't return",
    "emergency", "hospital", "police", "arrested", "fled",
    "hiding", "suicide", "self-harm", "drugs around children",
    "sexual abuse", "molest", "hurt the children", "choked",
    "strangled", "bruises", "broken", "fear for my life"
]

# Required documents by issue type
REQUIRED_DOCUMENTS: Dict[IssueType, List[str]] = {
    IssueType.CUSTODY: [
        "Birth certificates for all children",
        "Current custody order (if any)",
        "School records",
        "Medical records for children",
        "Parenting plan (if any)",
        "Communication logs with other parent"
    ],
    IssueType.VISITATION: [
        "Current parenting schedule",
        "Court orders regarding visitation",
        "Calendar of missed/denied visits",
        "Communication records"
    ],
    IssueType.RELOCATION: [
        "Current custody order",
        "Proposed new address",
        "Employment offer/documentation",
        "Children's school information",
        "Proposed new parenting schedule"
    ],
    IssueType.CHILD_SUPPORT: [
        "Last 3 years tax returns (both parties)",
        "Last 3 months pay stubs (both parties)",
        "Current support order (if any)",
        "Childcare expenses documentation",
        "Health insurance information",
        "Extraordinary expenses documentation"
    ],
    IssueType.SPOUSAL_SUPPORT: [
        "Marriage certificate",
        "Last 3 years tax returns (both parties)",
        "Last 3 months pay stubs (both parties)",
        "Monthly expense breakdown",
        "Asset documentation"
    ],
    IssueType.DOMESTIC_VIOLENCE: [
        "Police reports",
        "Medical records",
        "Photos of injuries",
        "Threatening messages/communications",
        "Witness contact information",
        "Prior protective orders"
    ],
    IssueType.DIVORCE: [
        "Marriage certificate",
        "Prenuptial agreement (if any)",
        "Real estate deeds",
        "Vehicle titles",
        "Bank statements (all accounts)",
        "Retirement account statements",
        "Credit card statements",
        "Mortgage documents",
        "Business ownership documents"
    ],
    IssueType.PROPERTY_DIVISION: [
        "Complete asset list",
        "Real estate appraisals",
        "Business valuations",
        "Retirement account statements",
        "Debt documentation",
        "Prenuptial agreement (if any)"
    ],
    IssueType.PATERNITY: [
        "Child's birth certificate",
        "Prior DNA test results (if any)",
        "Acknowledgment of paternity (if any)",
        "Communication regarding paternity"
    ],
    IssueType.MODIFICATION: [
        "Current court order",
        "Documentation of changed circumstances",
        "Updated financial information",
        "Supporting evidence for change"
    ],
    IssueType.ENFORCEMENT: [
        "Court order being violated",
        "Documentation of violations",
        "Communication attempts",
        "Financial records (if support related)"
    ],
    IssueType.PROTECTIVE_ORDER: [
        "Incident documentation",
        "Police reports",
        "Medical records",
        "Threatening communications",
        "Witness information",
        "Photos/evidence"
    ]
}

# Intake questions by category
INTAKE_SECTIONS = {
    "personal_info": [
        "Full legal name",
        "Date of birth",
        "Current address",
        "Phone number",
        "Email address",
        "Employment status and employer",
        "Annual income"
    ],
    "spouse_info": [
        "Spouse/other party's full legal name",
        "Date of birth (if known)",
        "Current address (if known)",
        "Employment (if known)",
        "Attorney (if known)"
    ],
    "marriage_info": [
        "Date of marriage",
        "Place of marriage",
        "Date of separation",
        "Length of marriage",
        "Prior marriages for either party"
    ],
    "children_info": [
        "Names and dates of birth of all children",
        "Current living arrangements",
        "School information",
        "Special needs or medical issues",
        "Current custody arrangement (formal or informal)"
    ],
    "financial_info": [
        "Combined household income",
        "Real estate owned",
        "Vehicles owned",
        "Bank accounts (approximate balances)",
        "Retirement accounts",
        "Outstanding debts",
        "Monthly expenses"
    ],
    "case_history": [
        "Prior court cases between parties",
        "Existing court orders",
        "Prior attorneys involved",
        "Pending court dates"
    ]
}
