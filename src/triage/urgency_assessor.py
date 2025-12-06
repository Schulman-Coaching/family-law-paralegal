"""Urgency assessment and triage module."""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
from ..utils.config import IssueType, UrgencyLevel, EMERGENCY_TRIGGERS

@dataclass
class TriageFlag:
    """A specific flag raised during triage."""
    category: str
    description: str
    severity: UrgencyLevel
    action_required: str
    time_sensitive: bool = False
    deadline: Optional[date] = None

@dataclass
class TriageResult:
    """Complete triage assessment result."""
    overall_urgency: UrgencyLevel
    flags: List[TriageFlag]
    immediate_actions: List[str]
    attorney_escalation_needed: bool
    escalation_reason: str
    recommended_timeline: str
    safety_plan_needed: bool
    tro_candidate: bool
    emergency_order_candidate: bool

class UrgencyAssessor:
    """Assesses case urgency and determines triage priority."""

    # Time-sensitive triggers
    TRO_TRIGGERS = [
        "threatened", "hit", "abuse", "weapon", "stalking",
        "scared for my life", "hurt me", "hurt the children",
        "took the kids", "won't let me see", "hiding children"
    ]

    EMERGENCY_ORDER_TRIGGERS = [
        "child in danger", "neglect", "drugs around children",
        "left alone", "won't return children", "fled with children",
        "sexual abuse", "endangerment"
    ]

    def __init__(self):
        self.flags: List[TriageFlag] = []

    def assess(
        self,
        narrative: str,
        issues: List[IssueType],
        safety_concerns: bool = False,
        safety_details: str = "",
        dv_history: bool = False,
        dv_details: str = "",
        pending_court_dates: List[date] = None,
        children_involved: bool = False
    ) -> TriageResult:
        """
        Perform comprehensive urgency assessment.

        Args:
            narrative: Client's situation description
            issues: Identified legal issues
            safety_concerns: Whether safety concerns were indicated
            safety_details: Details of safety concerns
            dv_history: Whether there's DV history
            dv_details: Details of DV history
            pending_court_dates: Any upcoming court dates
            children_involved: Whether children are involved

        Returns:
            TriageResult with complete assessment
        """
        self.flags = []
        narrative_lower = narrative.lower()

        # Check for TRO situations
        tro_candidate = self._check_tro_triggers(narrative_lower, dv_history, dv_details)

        # Check for emergency order situations
        emergency_order = self._check_emergency_triggers(narrative_lower, children_involved)

        # Check safety concerns
        if safety_concerns:
            self._assess_safety(safety_details)

        # Check DV history
        if dv_history:
            self._assess_dv(dv_details)

        # Check pending deadlines
        if pending_court_dates:
            self._check_deadlines(pending_court_dates)

        # Issue-specific urgency
        self._assess_issue_urgency(issues, children_involved)

        # Determine overall urgency
        overall = self._calculate_overall_urgency()

        # Determine if attorney escalation needed
        escalation_needed, escalation_reason = self._determine_escalation()

        # Generate immediate actions
        immediate_actions = self._generate_immediate_actions(
            tro_candidate, emergency_order, overall
        )

        # Generate timeline recommendation
        timeline = self._recommend_timeline(overall)

        return TriageResult(
            overall_urgency=overall,
            flags=self.flags,
            immediate_actions=immediate_actions,
            attorney_escalation_needed=escalation_needed,
            escalation_reason=escalation_reason,
            recommended_timeline=timeline,
            safety_plan_needed=safety_concerns or dv_history,
            tro_candidate=tro_candidate,
            emergency_order_candidate=emergency_order
        )

    def _check_tro_triggers(self, narrative: str, dv_history: bool, dv_details: str) -> bool:
        """Check if situation warrants TRO consideration."""
        text_to_check = f"{narrative} {dv_details}".lower()

        triggers_found = []
        for trigger in self.TRO_TRIGGERS:
            if trigger in text_to_check:
                triggers_found.append(trigger)

        if triggers_found or dv_history:
            self.flags.append(TriageFlag(
                category="SAFETY",
                description=f"Potential TRO situation. Triggers: {', '.join(triggers_found) if triggers_found else 'DV history indicated'}",
                severity=UrgencyLevel.EMERGENCY,
                action_required="Immediate attorney consultation for TRO evaluation",
                time_sensitive=True
            ))
            return True

        return False

    def _check_emergency_triggers(self, narrative: str, children_involved: bool) -> bool:
        """Check for emergency order situations."""
        if not children_involved:
            return False

        triggers_found = []
        for trigger in self.EMERGENCY_ORDER_TRIGGERS:
            if trigger in narrative:
                triggers_found.append(trigger)

        if triggers_found:
            self.flags.append(TriageFlag(
                category="CHILD SAFETY",
                description=f"Emergency custody/protection may be needed. Triggers: {', '.join(triggers_found)}",
                severity=UrgencyLevel.EMERGENCY,
                action_required="IMMEDIATE attorney escalation - potential emergency custody motion",
                time_sensitive=True
            ))
            return True

        return False

    def _assess_safety(self, safety_details: str) -> None:
        """Assess safety concerns."""
        details_lower = safety_details.lower()

        severity = UrgencyLevel.HIGH

        # Check for immediate danger indicators
        immediate_danger = [
            "right now", "today", "tonight", "not safe",
            "can't go home", "afraid", "will hurt"
        ]

        if any(ind in details_lower for ind in immediate_danger):
            severity = UrgencyLevel.EMERGENCY
            self.flags.append(TriageFlag(
                category="IMMEDIATE SAFETY",
                description="Client indicates immediate safety concern",
                severity=severity,
                action_required="Verify client safety. Provide DV hotline resources. Consider same-day TRO.",
                time_sensitive=True
            ))
        else:
            self.flags.append(TriageFlag(
                category="SAFETY CONCERN",
                description="Client has safety concerns",
                severity=severity,
                action_required="Develop safety plan. Discuss protective order options.",
                time_sensitive=True
            ))

    def _assess_dv(self, dv_details: str) -> None:
        """Assess domestic violence history."""
        details_lower = dv_details.lower()

        # Severity indicators
        severe_indicators = [
            "hospital", "broken", "choked", "strangled",
            "weapon", "gun", "knife", "threatened to kill"
        ]

        severity = UrgencyLevel.URGENT

        if any(ind in details_lower for ind in severe_indicators):
            severity = UrgencyLevel.EMERGENCY
            self.flags.append(TriageFlag(
                category="SEVERE DV",
                description="Indicators of severe domestic violence",
                severity=severity,
                action_required="Priority TRO filing. Document all evidence. Consider criminal referral.",
                time_sensitive=True
            ))
        else:
            self.flags.append(TriageFlag(
                category="DV HISTORY",
                description="History of domestic violence reported",
                severity=severity,
                action_required="Document history. Evaluate protective order. Assess impact on custody.",
                time_sensitive=True
            ))

    def _check_deadlines(self, court_dates: List[date]) -> None:
        """Check for approaching court deadlines."""
        today = date.today()

        for court_date in court_dates:
            days_until = (court_date - today).days

            if days_until < 0:
                continue  # Past date

            if days_until <= 3:
                self.flags.append(TriageFlag(
                    category="IMMINENT DEADLINE",
                    description=f"Court date in {days_until} days ({court_date})",
                    severity=UrgencyLevel.EMERGENCY,
                    action_required="Immediate preparation required",
                    time_sensitive=True,
                    deadline=court_date
                ))
            elif days_until <= 7:
                self.flags.append(TriageFlag(
                    category="APPROACHING DEADLINE",
                    description=f"Court date in {days_until} days ({court_date})",
                    severity=UrgencyLevel.URGENT,
                    action_required="Prioritize case preparation",
                    time_sensitive=True,
                    deadline=court_date
                ))
            elif days_until <= 14:
                self.flags.append(TriageFlag(
                    category="UPCOMING COURT DATE",
                    description=f"Court date in {days_until} days ({court_date})",
                    severity=UrgencyLevel.HIGH,
                    action_required="Schedule preparation sessions",
                    time_sensitive=True,
                    deadline=court_date
                ))

    def _assess_issue_urgency(self, issues: List[IssueType], children_involved: bool) -> None:
        """Assess urgency based on issue types."""
        for issue in issues:
            if issue == IssueType.DOMESTIC_VIOLENCE:
                # Already handled in DV assessment
                pass
            elif issue == IssueType.PROTECTIVE_ORDER:
                self.flags.append(TriageFlag(
                    category="PROTECTIVE ORDER",
                    description="Client seeking protection order",
                    severity=UrgencyLevel.EMERGENCY,
                    action_required="Same-day or next-day TRO filing evaluation",
                    time_sensitive=True
                ))
            elif issue == IssueType.ENFORCEMENT:
                self.flags.append(TriageFlag(
                    category="ENFORCEMENT",
                    description="Court order being violated",
                    severity=UrgencyLevel.URGENT,
                    action_required="Document violations. Prepare contempt motion.",
                    time_sensitive=True
                ))
            elif issue == IssueType.RELOCATION and children_involved:
                self.flags.append(TriageFlag(
                    category="RELOCATION",
                    description="Relocation issue with children",
                    severity=UrgencyLevel.HIGH,
                    action_required="Assess timeline. May need emergency motion if imminent.",
                    time_sensitive=True
                ))
            elif issue == IssueType.CUSTODY:
                self.flags.append(TriageFlag(
                    category="CUSTODY",
                    description="Custody dispute",
                    severity=UrgencyLevel.HIGH,
                    action_required="Full custody evaluation needed",
                    time_sensitive=False
                ))

    def _calculate_overall_urgency(self) -> UrgencyLevel:
        """Calculate overall urgency from all flags."""
        if not self.flags:
            return UrgencyLevel.STANDARD

        # Return highest urgency among all flags
        urgency_order = [
            UrgencyLevel.EMERGENCY,
            UrgencyLevel.URGENT,
            UrgencyLevel.HIGH,
            UrgencyLevel.STANDARD,
            UrgencyLevel.LOW
        ]

        for level in urgency_order:
            if any(flag.severity == level for flag in self.flags):
                return level

        return UrgencyLevel.STANDARD

    def _determine_escalation(self) -> Tuple[bool, str]:
        """Determine if immediate attorney escalation is needed."""
        emergency_flags = [f for f in self.flags if f.severity == UrgencyLevel.EMERGENCY]

        if emergency_flags:
            reasons = [f.description for f in emergency_flags]
            return True, f"IMMEDIATE ESCALATION: {'; '.join(reasons)}"

        urgent_flags = [f for f in self.flags if f.severity == UrgencyLevel.URGENT]
        if len(urgent_flags) >= 2:
            return True, "Multiple urgent issues require attorney attention"

        return False, ""

    def _generate_immediate_actions(
        self,
        tro_candidate: bool,
        emergency_order: bool,
        urgency: UrgencyLevel
    ) -> List[str]:
        """Generate list of immediate actions needed."""
        actions = []

        if urgency == UrgencyLevel.EMERGENCY:
            actions.append("⚠️ ALERT ATTORNEY IMMEDIATELY")

        if tro_candidate:
            actions.extend([
                "Gather evidence of abuse/threats (photos, messages, police reports)",
                "Document most recent incident with specific dates and details",
                "Prepare TRO petition for attorney review",
                "Provide client with DV hotline: 1-800-799-7233"
            ])

        if emergency_order:
            actions.extend([
                "Document child safety concerns with specifics",
                "Identify current location of children",
                "Prepare emergency motion papers",
                "Consider CPS notification if appropriate"
            ])

        if urgency in [UrgencyLevel.EMERGENCY, UrgencyLevel.URGENT]:
            actions.append("Complete intake summary ASAP")
            actions.append("Schedule attorney consultation within 24 hours")

        if not actions:
            actions.extend([
                "Complete full intake questionnaire",
                "Gather required documents",
                "Schedule standard consultation"
            ])

        return actions

    def _recommend_timeline(self, urgency: UrgencyLevel) -> str:
        """Recommend processing timeline based on urgency."""
        timelines = {
            UrgencyLevel.EMERGENCY: "SAME DAY - Attorney must review immediately",
            UrgencyLevel.URGENT: "Within 24-48 hours",
            UrgencyLevel.HIGH: "Within 3-5 business days",
            UrgencyLevel.STANDARD: "Standard processing (1-2 weeks)",
            UrgencyLevel.LOW: "Non-urgent - schedule at convenience"
        }
        return timelines.get(urgency, "Standard processing")


def perform_triage(
    narrative: str,
    issues: List[IssueType],
    **kwargs
) -> TriageResult:
    """Convenience function for triage assessment."""
    assessor = UrgencyAssessor()
    return assessor.assess(narrative, issues, **kwargs)
