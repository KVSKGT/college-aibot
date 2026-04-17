"""Text cleaning pipeline — removes navigation noise, page numbers, and formatting artifacts
while preserving meaningful numbers like fees and years."""
import re


# Navigation / boilerplate phrases to strip
_NAV_JUNK = [
    "Click here", "click here", "Know More", "Load more", "MORE INFO",
    "Previous", "Next", "Menu", "close close",
    "Careers | Disclaimer | Privacy Policy | Sitemap | Screen Reader",
    "©1995-22 VNRVJIET",
    "Visit Enquire Apply",
    "Get Directions",
]

# Repeated navigation blocks that appear on every scraped page
_NAV_BLOCK_MARKERS = [
    "Approvals and Accreditations",
    "Governance Governing Council Principal Advisor",
    "Professional Chapter/ Societies ACM ASME CSI",
    "Campus Celebrations Annual Day Convergence",
    "Key Links Connect with us",
    "VNRVJIET Campus Departments Automobile Engineering",
    "Principal Advisor Dean - Administration Dean (Academics) Dean - IQAC",
    "Feedback facility for Students and Faculty Staff Insu",
    "Overview Academic Council & Commitee Curriculum Methodologies",
    "Yoga Day National Mathematics Day Open House Sintillashunz",
    "House Sintillashunz Sports Fest National Science Day National Teachers Day Natio",
    "Science Day National Teachers Day National Technology Day Republic Day Independa",
    "Faculty Designa Departme the Faculty Qualifi Photo",
    "O),Hyderabad—,TS,India",
    "Careers | Disclaimer | Privacy Policy | Sitemap | Screen Reader",
]


def clean_text(text: str) -> str:
    """Full cleaning pipeline for raw scraped / extracted text."""
    text = _remove_binary_artifacts(text)
    text = _remove_nav_blocks(text)
    text = _remove_nav_junk(text)
    text = _remove_standalone_page_numbers(text)
    text = _remove_tabular_noise(text)
    text = _normalize_whitespace(text)
    return text.strip()


def _remove_binary_artifacts(text: str) -> str:
    """Remove PDF binary streams that leaked into text extraction."""
    # Remove anything that looks like PDF binary content
    text = re.sub(r'PDF-1\.\d.*?(?=\n[A-Z]|\Z)', '', text, flags=re.DOTALL)
    # Remove binary-looking sequences (long runs of non-printable + control chars)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]{3,}', ' ', text)
    # Remove endobj/endstream type markers
    text = re.sub(r'\b(endobj|endstream|stream|obj)\b', '', text)
    return text


def _remove_nav_blocks(text: str) -> str:
    """Remove large repeated navigation blocks that appear on every page."""
    for marker in _NAV_BLOCK_MARKERS:
        # Find and remove blocks starting from the marker up to the next meaningful content
        pattern = re.escape(marker) + r'.*?(?=(?:\n\n|\Z))'
        text = re.sub(pattern, ' ', text, flags=re.DOTALL)
    return text


def _remove_nav_junk(text: str) -> str:
    """Remove short navigation phrases."""
    for junk in _NAV_JUNK:
        text = text.replace(junk, " ")
    return text


def _remove_standalone_page_numbers(text: str) -> str:
    """Remove standalone page numbers (e.g., lines that are just a number)
    but preserve numbers that are part of meaningful content like fees or years."""
    # Only remove numbers on their own line (not part of a sentence)
    text = re.sub(r'(?m)^\s*\d{1,3}\s*$', '', text)
    return text


def _remove_tabular_noise(text: str) -> str:
    """Remove long numeric sequences typical of garbled table data."""
    # Remove sequences of 5+ digits not preceded by ₹ or Rs or USD
    text = re.sub(r'(?<![\₹$])\b\d{6,}\b', '', text)
    # Remove repeated √ or % patterns from table artifacts
    text = re.sub(r'[√%]{2,}', '', text)
    return text


def _normalize_whitespace(text: str) -> str:
    """Collapse multiple whitespace into single spaces, normalize newlines."""
    text = re.sub(r'\r\n', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    return text
