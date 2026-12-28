from dataclasses import dataclass
from pathlib import Path
import logging
import re
import pymupdf
from .preprocessing import clean_text, header, is_toc, FAQ, CLAUSE

logger = logging.getLogger(__name__)

@dataclass
class Record:
    text: str
    source: str
    page: int
    end_page: int
    category: str
    section: str
    kind: str
    clause: str = ""
    faq_id: str = ""
    effective_date: str = ""
    document_code: str = ""
    table_group: str = ""

def load_document(path: Path, category: str) -> list[Record]:
    records = []
    section = "Document overview"
    faq_id = ""
    previous_headers = None
    previous_table_page = 0
    previous_table_section = ""
    with pymupdf.open(path) as doc:
        first = doc[0].get_text()
        effective = re.search(r"Effective Date:\s*([^\n]+)", first)
        code = re.search(r"Document Code:\s*([^\n]+)", first)
        meta = dict(source=path.name, category=category,
                    effective_date=effective.group(1).strip() if effective else "",
                    document_code=code.group(1).strip() if code else "")
        for page in doc:
            pnum = page.number + 1
            tables = page.find_tables().tables
            items = [(float(t.bbox[1]), float(t.bbox[0]), "table", t) for t in tables]
            for line in page.get_text("dict", sort=True).get("blocks", []):
                if line.get("type") != 0:
                    continue
                for item in line.get("lines", []):
                    rect = pymupdf.Rect(item["bbox"])
                    # skip text lines already covered by a table
                    if any((rect & pymupdf.Rect(t.bbox)).get_area() >= rect.get_area() * 0.6
                           for t in tables if rect.get_area() > 0):
                        continue
                    text = clean_text("".join(s["text"] for s in item.get("spans", [])))
                    if text:
                        items.append((rect.y0, rect.x0, "text", text))
            items.sort(key=lambda x: (round(x[0], 1), x[1]))
            buffer = []
            table_number = 0
            def flush():
                if buffer:
                    text = clean_text("\n".join(buffer))
                    matches = CLAUSE.findall(text)
                    records.append(Record(text=text, page=pnum, end_page=pnum, section=section,
                        kind="faq" if faq_id else "policy", faq_id=faq_id,
                        clause="; ".join(dict.fromkeys(matches)), **meta))
                    buffer.clear()
            for _, _, kind, value in items:
                if kind == "text":
                    if is_toc(value) or value.startswith(("Document Code:", "Effective Date:", "Issuing Authority:", "Classification:")):
                        continue
                    h = header(value)
                    faq_match = FAQ.match(value)
                    if h:
                        flush()
                        section, faq_id = h, ""
                    elif faq_match:
                        flush()
                        faq_id = "Q" + faq_match.group(1)
                        buffer.append(value)
                    else:
                        buffer.append(value)
                    continue
                flush()
                table_number += 1
                rows = [[clean_text(str(c or "")) for c in row] for row in value.extract()]
                if not rows:
                    continue
                first_row = rows[0]
                # reuse headers when a table continues on the next page
                data_code = bool(re.match(r"^[A-Z]+-[A-Z]+-\d+", first_row[0]))
                continuation = (data_code and previous_headers and len(previous_headers) == len(first_row)
                                and pnum - previous_table_page <= 1 and section == previous_table_section)
                if continuation:
                    labels, body = previous_headers, rows
                else:
                    labels, body = first_row, rows[1:]
                previous_headers, previous_table_page, previous_table_section = labels, pnum, section
                group = f"{path.name}:p{pnum}:t{table_number}"
                if not body and data_code and not continuation:
                    records.append(Record(text=" | ".join(first_row), page=pnum, end_page=pnum,
                        section=section, kind="table_fragment", table_group=group, **meta))
                for row in body:
                    if not any(row):
                        continue
                    row_text = " | ".join(f"{label or 'Column '+str(i+1)}: {cell}" for i,(label, cell) in enumerate(zip(labels,row)))
                    records.append(Record(text=row_text, page=pnum, end_page=pnum, section=section,
                        kind="table", table_group=group, clause="; ".join(CLAUSE.findall(row_text)), **meta))
            flush()
    # join faq fragments across adjacent pages in the same section
    result = []
    for rec in records:
        if (result and rec.kind == "faq" and rec.faq_id and result[-1].faq_id == rec.faq_id and
                result[-1].source == rec.source and result[-1].section == rec.section and
                rec.page <= result[-1].end_page + 1):
            prev = result[-1]
            prev.text += "\n" + rec.text
            prev.end_page = rec.end_page
            prev.clause = "; ".join(dict.fromkeys(filter(None, [prev.clause, rec.clause])))
        else:
            result.append(rec)
    logger.info("Extracted %s records from %s (%s pages)", len(result), path.name, len(doc) if not doc.is_closed else pnum)
    return result

