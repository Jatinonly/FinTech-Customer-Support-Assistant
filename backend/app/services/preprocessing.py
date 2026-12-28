import re
import unicodedata

def clean_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    value = re.sub(r"(?<![A-Za-z0-9])(?:I|■|�)(?=\s*\d)", "₹", value)
    value = re.sub(r"[\t ]+", " ", value)
    return "\n".join(line.strip() for line in value.splitlines() if line.strip())

SECTION = re.compile(r"^Section\s+(\d+(?:\.\d+)*)\s*[:–-]\s*(.+)$", re.I)
SUBSECTION = re.compile(r"^(\d+\.\d+(?:\.\d+)*)\s+([A-Z].+)$")
FAQ = re.compile(r"^Q(\d{3})\s*:\s*(.*)", re.I)
CLAUSE = re.compile(r"\b(?:Clause\s+)?([A-Z]{2,8}-(?:POL|REG|SOP|RULE)-\d{3})\b")

def header(line: str) -> str | None:
    m = SECTION.match(line) or SUBSECTION.match(line)
    if not m:
        return None
    return f"Section {m[1]}: {m[2].strip()}"

def is_toc(line: str) -> bool:
    return line.lower() == "table of contents" or bool(re.match(r"^[•\s]*\[Section\s+.*\]\(#section-", line, re.I))

def normalize_for_match(text: str) -> str:
    return re.sub(r"\s+", " ", clean_text(text)).strip().casefold()

