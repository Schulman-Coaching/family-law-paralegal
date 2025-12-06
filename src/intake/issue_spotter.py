"""Issue spotting module - identifies legal issues from client narratives."""

import re
from typing import Dict, List, Set, Tuple
from dataclasses import dataclass, field
from ..utils.config import IssueType, ISSUE_INDICATORS, EMERGENCY_TRIGGERS, UrgencyLevel

@dataclass
class SpottedIssue:
    """Represents an identified legal issue."""
    issue_type: IssueType
    confidence: float  # 0.0 to 1.0
    indicators_found: List[str]
    relevant_excerpts: List[str]

@dataclass
class IssueAnalysis:
    """Complete analysis of spotted issues."""
    primary_issue: SpottedIssue
    secondary_issues: List[SpottedIssue]
    emergency_flags: List[str]
    urgency_level: UrgencyLevel
    client_stated_issue: str
    actual_legal_issues: List[str]
    discrepancy_notes: str

class IssueSpotter:
    """Identifies legal issues from client intake narratives."""

    def __init__(self):
        self.indicators = ISSUE_INDICATORS
        self.emergency_triggers = EMERGENCY_TRIGGERS

    def analyze_narrative(self, narrative: str, client_stated_issue: str = "") -> IssueAnalysis:
        """
        Analyze a client narrative to spot legal issues.

        Args:
            narrative: The client's description of their situation
            client_stated_issue: What the client thinks their issue is

        Returns:
            IssueAnalysis with identified issues and urgency
        """
        narrative_lower = narrative.lower()

        # Check for emergency triggers first
        emergency_flags = self._check_emergency_triggers(narrative_lower)

        # Spot all issues
        spotted_issues = self._spot_issues(narrative, narrative_lower)

        # Sort by confidence
        spotted_issues.sort(key=lambda x: x.confidence, reverse=True)

        # Determine urgency
        urgency = self._determine_urgency(spotted_issues, emergency_flags)

        # Identify discrepancies between stated and actual issues
        discrepancy = self._identify_discrepancy(client_stated_issue, spotted_issues)

        primary = spotted_issues[0] if spotted_issues else None
        secondary = spotted_issues[1:] if len(spotted_issues) > 1 else []

        return IssueAnalysis(
            primary_issue=primary,
            secondary_issues=secondary,
            emergency_flags=emergency_flags,
            urgency_level=urgency,
            client_stated_issue=client_stated_issue,
            actual_legal_issues=[i.issue_type.value for i in spotted_issues],
            discrepancy_notes=discrepancy
        )

    def _check_emergency_triggers(self, narrative_lower: str) -> List[str]:
        """Check for emergency situations requiring immediate attention."""
        found = []
        for trigger in self.emergency_triggers:
            if trigger in narrative_lower:
                found.append(trigger)
        return found

    def _spot_issues(self, narrative: str, narrative_lower: str) -> List[SpottedIssue]:
        """Identify all legal issues present in the narrative."""
        spotted = []

        for issue_type, indicators in self.indicators.items():
            found_indicators = []
            excerpts = []

            for indicator in indicators:
                if indicator.lower() in narrative_lower:
                    found_indicators.append(indicator)
                    # Extract context around the indicator
                    excerpt = self._extract_context(narrative, indicator)
                    if excerpt:
                        excerpts.append(excerpt)

            if found_indicators:
                # Calculate confidence based on number of indicators
                confidence = min(len(found_indicators) / 3, 1.0)

                # Boost confidence for certain combinations
                confidence = self._adjust_confidence(issue_type, found_indicators, confidence)

                spotted.append(SpottedIssue(
                    issue_type=issue_type,
                    confidence=confidence,
                    indicators_found=found_indicators,
                    relevant_excerpts=excerpts[:3]  # Limit excerpts
                ))

        return spotted

    def _extract_context(self, narrative: str, indicator: str, context_words: int = 15) -> str:
        """Extract surrounding context for an indicator."""
        pattern = re.compile(
            rf'(?:\S+\s+){{0,{context_words}}}{re.escape(indicator)}(?:\s+\S+){{0,{context_words}}}',
            re.IGNORECASE
        )
        match = pattern.search(narrative)
        if match:
            return f"...{match.group()}..."
        return ""

    def _adjust_confidence(self, issue_type: IssueType, indicators: List[str], base_confidence: float) -> float:
        """Adjust confidence based on indicator combinations."""
        confidence = base_confidence

        # DV indicators together are highly significant
        if issue_type == IssueType.DOMESTIC_VIOLENCE:
            severe_indicators = ["hit", "abuse", "threatened", "weapon", "scared", "choked"]
            severe_count = sum(1 for i in indicators if i.lower() in severe_indicators)
            if severe_count >= 2:
                confidence = min(confidence + 0.3, 1.0)

        # Multiple custody-related terms increase confidence
        if issue_type == IssueType.CUSTODY:
            if any("sole" in i.lower() or "joint" in i.lower() for i in indicators):
                confidence = min(confidence + 0.2, 1.0)

        return confidence

    def _determine_urgency(self, issues: List[SpottedIssue], emergency_flags: List[str]) -> UrgencyLevel:
        """Determine overall urgency level."""
        # Emergency if DV/safety triggers present
        if emergency_flags:
            return UrgencyLevel.EMERGENCY

        # Check for high-urgency issue types
        high_urgency_types = {
            IssueType.DOMESTIC_VIOLENCE,
            IssueType.PROTECTIVE_ORDER
        }

        for issue in issues:
            if issue.issue_type in high_urgency_types and issue.confidence > 0.5:
                return UrgencyLevel.EMERGENCY

        # Urgent if enforcement or relocation with children
        urgent_types = {IssueType.ENFORCEMENT, IssueType.RELOCATION}
        for issue in issues:
            if issue.issue_type in urgent_types and issue.confidence > 0.6:
                return UrgencyLevel.URGENT

        # High priority for custody disputes
        if any(i.issue_type == IssueType.CUSTODY for i in issues):
            return UrgencyLevel.HIGH

        return UrgencyLevel.STANDARD

    def _identify_discrepancy(self, client_stated: str, spotted: List[SpottedIssue]) -> str:
        """Identify gaps between what client thinks and actual legal issues."""
        if not client_stated or not spotted:
            return ""

        client_lower = client_stated.lower()
        spotted_types = {i.issue_type for i in spotted}

        discrepancies = []

        # Common misunderstandings
        if "custody" in client_lower and IssueType.DOMESTIC_VIOLENCE in spotted_types:
            discrepancies.append(
                "Client focused on custody, but DV indicators present - "
                "may need protective order before custody proceedings"
            )

        if "divorce" in client_lower and IssueType.CHILD_SUPPORT not in spotted_types:
            if any(i.issue_type == IssueType.CUSTODY for i in spotted):
                discrepancies.append(
                    "Client mentioned divorce with children but didn't discuss "
                    "child support - needs financial assessment"
                )

        if "visitation" in client_lower and IssueType.CUSTODY in spotted_types:
            discrepancies.append(
                "Client framed as visitation issue but appears to be "
                "broader custody dispute requiring full custody evaluation"
            )

        # Check for unstated issues
        unstated = []
        if IssueType.PROPERTY_DIVISION in spotted_types and "property" not in client_lower and "asset" not in client_lower:
            unstated.append("property division")
        if IssueType.SPOUSAL_SUPPORT in spotted_types and "alimony" not in client_lower and "support" not in client_lower:
            unstated.append("spousal support")

        if unstated:
            discrepancies.append(f"Client did not mention: {', '.join(unstated)}")

        return " | ".join(discrepancies) if discrepancies else "No significant discrepancy detected"


def spot_issues_from_text(narrative: str, client_stated: str = "") -> IssueAnalysis:
    """Convenience function for issue spotting."""
    spotter = IssueSpotter()
    return spotter.analyze_narrative(narrative, client_stated)
