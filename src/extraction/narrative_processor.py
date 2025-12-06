"""Narrative extraction - extracts facts from chaotic client narratives."""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from dateutil import parser as date_parser

@dataclass
class ExtractedEvent:
    """A single event extracted from narrative."""
    date: Optional[date]
    date_approximate: bool
    description: str
    category: str
    legally_relevant: bool
    relevance_reason: str
    source_text: str
    confidence: float

@dataclass
class ExtractedFact:
    """A legally relevant fact extracted from narrative."""
    fact_type: str
    value: str
    source_text: str
    confidence: float
    needs_verification: bool

@dataclass
class TimelineEntry:
    """Entry in the chronological timeline."""
    date: Optional[date]
    date_display: str
    event: str
    category: str
    significance: str

@dataclass
class ExtractionResult:
    """Complete extraction from a narrative."""
    timeline: List[TimelineEntry]
    key_facts: List[ExtractedFact]
    events: List[ExtractedEvent]
    parties_mentioned: List[str]
    locations_mentioned: List[str]
    dates_mentioned: List[Tuple[str, Optional[date]]]
    emotional_content_filtered: List[str]
    clarification_needed: List[str]
    summary: str


class NarrativeProcessor:
    """Extracts structured information from chaotic client narratives."""

    # Categories for events
    EVENT_CATEGORIES = [
        "separation", "custody", "financial", "domestic_violence",
        "court", "communication", "children", "property", "other"
    ]

    # Patterns for date extraction
    DATE_PATTERNS = [
        r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b',  # MM/DD/YYYY or MM-DD-YYYY
        r'\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4})\b',  # Month DD, YYYY
        r'\b(\d{4})\b',  # Just year
        r'\b(last (?:week|month|year))\b',
        r'\b(\d+ (?:days?|weeks?|months?|years?) ago)\b',
        r'\b(yesterday|today|this morning|last night)\b',
    ]

    # Keywords for categorization
    CATEGORY_KEYWORDS = {
        "separation": ["separated", "moved out", "left", "divorce", "split"],
        "custody": ["custody", "children", "kids", "parenting", "visitation"],
        "financial": ["money", "support", "pay", "income", "job", "work", "bank", "account"],
        "domestic_violence": ["hit", "abuse", "threatened", "scared", "hurt", "violence"],
        "court": ["court", "judge", "order", "hearing", "filed", "motion", "attorney", "lawyer"],
        "communication": ["said", "told", "text", "email", "call", "message"],
        "children": ["school", "doctor", "sick", "activities", "homework"],
        "property": ["house", "car", "property", "asset", "deed", "mortgage"]
    }

    # Emotional content patterns (to filter/note separately)
    EMOTIONAL_PATTERNS = [
        r"I can't believe",
        r"I'm so (?:angry|upset|frustrated|scared|worried)",
        r"(?:he|she|they) always",
        r"(?:he|she|they) never",
        r"it's not fair",
        r"I deserve",
        r"(?:he|she|they)'s? (?:such a |a terrible |the worst )",
        r"I hate",
        r"ruined my life",
        r"destroyed",
    ]

    def __init__(self):
        self.date_patterns = [re.compile(p, re.IGNORECASE) for p in self.DATE_PATTERNS]
        self.emotional_patterns = [re.compile(p, re.IGNORECASE) for p in self.EMOTIONAL_PATTERNS]

    def process_narrative(self, narrative: str) -> ExtractionResult:
        """
        Process a client narrative and extract structured information.

        Args:
            narrative: Raw client narrative text

        Returns:
            ExtractionResult with extracted data
        """
        # Split into sentences for processing
        sentences = self._split_sentences(narrative)

        # Extract dates mentioned
        dates_found = self._extract_dates(narrative)

        # Extract events
        events = self._extract_events(sentences, dates_found)

        # Build timeline
        timeline = self._build_timeline(events)

        # Extract key facts
        key_facts = self._extract_facts(narrative, sentences)

        # Extract entities
        parties = self._extract_parties(narrative)
        locations = self._extract_locations(narrative)

        # Identify emotional content
        emotional = self._identify_emotional_content(narrative)

        # Identify areas needing clarification
        clarifications = self._identify_clarifications(events, key_facts, dates_found)

        # Generate summary
        summary = self._generate_summary(events, key_facts)

        return ExtractionResult(
            timeline=timeline,
            key_facts=key_facts,
            events=events,
            parties_mentioned=parties,
            locations_mentioned=locations,
            dates_mentioned=dates_found,
            emotional_content_filtered=emotional,
            clarification_needed=clarifications,
            summary=summary
        )

    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]

    def _extract_dates(self, text: str) -> List[Tuple[str, Optional[date]]]:
        """Extract all date references from text."""
        dates_found = []

        for pattern in self.date_patterns:
            matches = pattern.findall(text)
            for match in matches:
                parsed_date = self._parse_date(match)
                if (match, parsed_date) not in dates_found:
                    dates_found.append((match, parsed_date))

        return dates_found

    def _parse_date(self, date_str: str) -> Optional[date]:
        """Parse a date string into a date object."""
        try:
            # Handle relative dates
            lower = date_str.lower()
            today = date.today()

            if "yesterday" in lower:
                return today - timedelta(days=1)
            elif "today" in lower or "this morning" in lower:
                return today
            elif "last night" in lower:
                return today - timedelta(days=1)
            elif "last week" in lower:
                return today - timedelta(weeks=1)
            elif "last month" in lower:
                return today - timedelta(days=30)
            elif "last year" in lower:
                return today - timedelta(days=365)
            elif "ago" in lower:
                return self._parse_relative_date(lower)
            else:
                parsed = date_parser.parse(date_str, fuzzy=True)
                return parsed.date()
        except (ValueError, TypeError):
            return None

    def _parse_relative_date(self, text: str) -> Optional[date]:
        """Parse relative date expressions like '3 months ago'."""
        from datetime import timedelta

        match = re.search(r'(\d+)\s*(days?|weeks?|months?|years?)\s*ago', text.lower())
        if not match:
            return None

        num = int(match.group(1))
        unit = match.group(2)
        today = date.today()

        if "day" in unit:
            return today - timedelta(days=num)
        elif "week" in unit:
            return today - timedelta(weeks=num)
        elif "month" in unit:
            return today - timedelta(days=num * 30)
        elif "year" in unit:
            return today - timedelta(days=num * 365)

        return None

    def _extract_events(
        self,
        sentences: List[str],
        dates_found: List[Tuple[str, Optional[date]]]
    ) -> List[ExtractedEvent]:
        """Extract events from sentences."""
        events = []

        for sentence in sentences:
            # Check if sentence contains legally relevant content
            category = self._categorize_sentence(sentence)
            is_relevant, relevance = self._assess_legal_relevance(sentence, category)

            # Try to associate a date
            event_date = None
            date_approximate = True

            for date_str, parsed_date in dates_found:
                if date_str.lower() in sentence.lower():
                    event_date = parsed_date
                    date_approximate = parsed_date is None
                    break

            # Calculate confidence based on specificity
            confidence = self._calculate_event_confidence(sentence, event_date, category)

            if is_relevant or category != "other":
                events.append(ExtractedEvent(
                    date=event_date,
                    date_approximate=date_approximate,
                    description=self._clean_sentence(sentence),
                    category=category,
                    legally_relevant=is_relevant,
                    relevance_reason=relevance,
                    source_text=sentence,
                    confidence=confidence
                ))

        return events

    def _categorize_sentence(self, sentence: str) -> str:
        """Categorize a sentence by topic."""
        sentence_lower = sentence.lower()

        for category, keywords in self.CATEGORY_KEYWORDS.items():
            if any(kw in sentence_lower for kw in keywords):
                return category

        return "other"

    def _assess_legal_relevance(self, sentence: str, category: str) -> Tuple[bool, str]:
        """Assess if a sentence is legally relevant."""
        sentence_lower = sentence.lower()

        # High relevance indicators
        if category == "domestic_violence":
            return True, "Documents potential DV - critical for protective orders and custody"

        if category == "court":
            return True, "Court-related information affects procedural strategy"

        # Check for specific legal triggers
        legal_triggers = {
            "agreement": "May indicate existing agreements affecting case",
            "signed": "May indicate executed documents",
            "witness": "Potential witness identification",
            "police": "Law enforcement involvement - potential documentation",
            "recorded": "Potential evidence",
            "admitted": "Potential admission",
            "proof": "Client identifies potential evidence",
            "never": "Client making absolute claim - verify",
            "always": "Client making absolute claim - verify",
        }

        for trigger, reason in legal_triggers.items():
            if trigger in sentence_lower:
                return True, reason

        # Financial relevance
        if category == "financial":
            if any(word in sentence_lower for word in ["hide", "hidden", "secret", "transfer"]):
                return True, "Potential asset concealment - investigate"

        return False, ""

    def _calculate_event_confidence(
        self,
        sentence: str,
        event_date: Optional[date],
        category: str
    ) -> float:
        """Calculate confidence score for an extracted event."""
        confidence = 0.5  # Base confidence

        # Date specificity increases confidence
        if event_date:
            confidence += 0.2

        # Specific details increase confidence
        specificity_indicators = [
            r'\b\d+\b',  # Numbers
            r'\$[\d,]+',  # Dollar amounts
            r'\b(?:he|she|they)\s+(?:said|told|did)\b',  # Specific actions
        ]

        for pattern in specificity_indicators:
            if re.search(pattern, sentence, re.IGNORECASE):
                confidence += 0.1

        # Named entities increase confidence
        if re.search(r'\b[A-Z][a-z]+\b', sentence):
            confidence += 0.1

        return min(confidence, 1.0)

    def _clean_sentence(self, sentence: str) -> str:
        """Clean a sentence of emotional language while preserving facts."""
        cleaned = sentence

        # Remove filler phrases
        fillers = [
            r'\byou know\b',
            r'\bI mean\b',
            r'\bbasically\b',
            r'\blike,?\s',
            r'\bum+\b',
            r'\buh+\b',
        ]

        for filler in fillers:
            cleaned = re.sub(filler, '', cleaned, flags=re.IGNORECASE)

        # Clean up whitespace
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()

        return cleaned

    def _extract_facts(self, narrative: str, sentences: List[str]) -> List[ExtractedFact]:
        """Extract specific facts from the narrative."""
        facts = []

        # Extract financial amounts
        money_pattern = r'\$[\d,]+(?:\.\d{2})?|\b\d+(?:,\d{3})*\s*(?:dollars?|k)\b'
        for match in re.finditer(money_pattern, narrative, re.IGNORECASE):
            facts.append(ExtractedFact(
                fact_type="financial_amount",
                value=match.group(),
                source_text=self._get_context(narrative, match.start(), match.end()),
                confidence=0.9,
                needs_verification=True
            ))

        # Extract ages of children
        age_pattern = r'\b(\d{1,2})\s*(?:year[s]?\s*old|y/?o)\b'
        for match in re.finditer(age_pattern, narrative, re.IGNORECASE):
            facts.append(ExtractedFact(
                fact_type="child_age",
                value=match.group(1),
                source_text=self._get_context(narrative, match.start(), match.end()),
                confidence=0.8,
                needs_verification=True
            ))

        # Extract duration of marriage/relationship
        duration_pattern = r'\b(?:married|together)\s+(?:for\s+)?(\d+)\s*years?\b'
        for match in re.finditer(duration_pattern, narrative, re.IGNORECASE):
            facts.append(ExtractedFact(
                fact_type="relationship_duration",
                value=f"{match.group(1)} years",
                source_text=self._get_context(narrative, match.start(), match.end()),
                confidence=0.8,
                needs_verification=True
            ))

        return facts

    def _get_context(self, text: str, start: int, end: int, context_chars: int = 50) -> str:
        """Get surrounding context for a match."""
        context_start = max(0, start - context_chars)
        context_end = min(len(text), end + context_chars)
        return f"...{text[context_start:context_end]}..."

    def _extract_parties(self, narrative: str) -> List[str]:
        """Extract mentioned parties/people."""
        parties = set()

        # Common relationship references
        relationships = [
            "husband", "wife", "spouse", "ex", "ex-husband", "ex-wife",
            "boyfriend", "girlfriend", "partner", "mother", "father",
            "son", "daughter", "child", "children", "kids"
        ]

        for rel in relationships:
            if rel.lower() in narrative.lower():
                parties.add(rel)

        # Look for names (capitalized words that might be names)
        name_pattern = r'\b(?:my|his|her|their)\s+([A-Z][a-z]+)\b'
        for match in re.finditer(name_pattern, narrative):
            potential_name = match.group(1)
            if potential_name.lower() not in ["i", "he", "she", "they", "the"]:
                parties.add(potential_name)

        return list(parties)

    def _extract_locations(self, narrative: str) -> List[str]:
        """Extract mentioned locations."""
        locations = set()

        # Look for state abbreviations
        states = r'\b([A-Z]{2})\b'
        for match in re.finditer(states, narrative):
            if match.group(1) in [
                "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
                "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
                "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
                "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
                "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"
            ]:
                locations.add(match.group(1))

        # Common location keywords
        location_patterns = [
            r'(?:live[sd]?\s+(?:in|at)\s+)([^,.]+)',
            r'(?:moved?\s+to\s+)([^,.]+)',
            r'(?:house\s+(?:in|at|on)\s+)([^,.]+)',
        ]

        for pattern in location_patterns:
            for match in re.finditer(pattern, narrative, re.IGNORECASE):
                locations.add(match.group(1).strip())

        return list(locations)

    def _identify_emotional_content(self, narrative: str) -> List[str]:
        """Identify emotional content that was filtered."""
        emotional_content = []

        for pattern in self.emotional_patterns:
            matches = pattern.findall(narrative)
            emotional_content.extend(matches)

        return emotional_content

    def _identify_clarifications(
        self,
        events: List[ExtractedEvent],
        facts: List[ExtractedFact],
        dates: List[Tuple[str, Optional[date]]]
    ) -> List[str]:
        """Identify areas needing clarification."""
        clarifications = []

        # Check for vague dates
        vague_dates = [d[0] for d in dates if d[1] is None]
        if vague_dates:
            clarifications.append(
                f"Need specific dates for: {', '.join(vague_dates[:3])}"
            )

        # Check for unverified facts
        unverified = [f for f in facts if f.needs_verification]
        if unverified:
            fact_types = set(f.fact_type for f in unverified)
            clarifications.append(
                f"Need verification of: {', '.join(fact_types)}"
            )

        # Check for events without dates
        undated_events = [e for e in events if e.date is None and e.legally_relevant]
        if undated_events:
            clarifications.append(
                f"{len(undated_events)} legally relevant events need dates"
            )

        # Check for contradictions (simplified)
        # In production, this would be more sophisticated
        if len(events) > 5:
            clarifications.append(
                "Complex timeline - recommend chronological review with client"
            )

        return clarifications

    def _build_timeline(self, events: List[ExtractedEvent]) -> List[TimelineEntry]:
        """Build chronological timeline from events."""
        # Sort events by date (None dates go to end)
        sorted_events = sorted(
            events,
            key=lambda e: (e.date is None, e.date or date.max)
        )

        timeline = []
        for event in sorted_events:
            if event.legally_relevant or event.confidence > 0.6:
                date_display = (
                    event.date.strftime("%B %d, %Y") if event.date
                    else "Date unknown"
                )
                if event.date_approximate and event.date:
                    date_display = f"~{date_display}"

                timeline.append(TimelineEntry(
                    date=event.date,
                    date_display=date_display,
                    event=event.description,
                    category=event.category,
                    significance=event.relevance_reason or event.category
                ))

        return timeline

    def _generate_summary(
        self,
        events: List[ExtractedEvent],
        facts: List[ExtractedFact]
    ) -> str:
        """Generate a factual summary of the narrative."""
        relevant_events = [e for e in events if e.legally_relevant]

        # Group by category
        by_category = {}
        for event in relevant_events:
            if event.category not in by_category:
                by_category[event.category] = []
            by_category[event.category].append(event)

        summary_parts = []

        # Prioritize DV if present
        if "domestic_violence" in by_category:
            summary_parts.append(
                f"DV CONCERNS: {len(by_category['domestic_violence'])} incidents noted"
            )

        # Custody matters
        if "custody" in by_category:
            summary_parts.append(
                f"Custody: {len(by_category['custody'])} relevant events"
            )

        # Financial
        financial_facts = [f for f in facts if f.fact_type == "financial_amount"]
        if financial_facts:
            summary_parts.append(
                f"Financial amounts mentioned: {len(financial_facts)}"
            )

        # Court history
        if "court" in by_category:
            summary_parts.append(
                f"Court history: {len(by_category['court'])} prior proceedings noted"
            )

        return " | ".join(summary_parts) if summary_parts else "Standard intake - no critical flags"


def process_client_narrative(narrative: str) -> ExtractionResult:
    """Convenience function for narrative processing."""
    processor = NarrativeProcessor()
    return processor.process_narrative(narrative)
