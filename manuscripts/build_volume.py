"""Build the indexed volume from the individual PDFs. Requires pypdf 6.21 and ReportLab 4.4."""
import csv
import io
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, NameObject
from pypdf.annotations import Link
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
COL = HexColor("#185763")
DARK = HexColor("#172F43")
MUTED = HexColor("#506678")
RULE = HexColor("#CFDDDF")


def index(rows):
    width, height = A4
    stream = io.BytesIO()
    c = canvas.Canvas(stream, pagesize=A4, invariant=True)
    links = []
    for page in range(4):
        c.setFillColor(COL)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(46, height - 48, "SciLean    /    GRAPH THEORY AND COMBINATORICS")
        c.drawRightString(width - 46, height - 48, f"CONTENTS     {page + 1}  /  4")
        c.setFillColor(DARK)
        c.setFont("Times-Bold", 25)
        c.drawString(46, height - 88, "Supplementary Manuscripts")
        c.setFont("Helvetica", 10)
        c.setFillColor(MUTED)
        c.drawString(46, height - 110, "Select a title to open the paper. Page numbers refer to this volume.")
        c.setFont("Helvetica-Bold", 8.5)
        for x, caption in ((46, "ID"), (94, "TITLE")):
            c.drawString(x, height - 145, caption)
        c.drawRightString(width - 46, height - 145, "PAGES")
        c.setStrokeColor(COL)
        c.line(46, height - 153, width - 46, height - 153)
        for j, row in enumerate(rows[page * 22:(page + 1) * 22]):
            y = height - 171 - 28 * j
            c.setFillColor(COL)
            c.setFont("Helvetica-Bold", 9)
            c.drawString(46, y, row["ID"])
            c.setFillColor(DARK)
            c.setFont("Times-Roman", 10.5)
            lines = [""]
            for word in row["Title"].split():
                trial = (lines[-1] + " " + word).strip()
                if c.stringWidth(trial, "Times-Roman", 10.5) > width - 201:
                    lines.append(word)
                else:
                    lines[-1] = trial
            assert len(lines) <= 2
            for k, line in enumerate(lines):
                c.drawString(94, y + 5 * (len(lines) - 1) - 11*k, line)
            start, end = int(row["First page"]), int(row["Last page"])
            c.setFont("Helvetica", 9)
            c.setFillColor(MUTED)
            c.drawRightString(width - 46, y, str(start) if start == end else f"{start}–{end}")
            c.setStrokeColor(RULE)
            c.setLineWidth(0.4)
            c.line(46, y - 11, width - 46, y - 11)
            links.append((page, (45, y - 10, width - 45, y + 15), start - 1))
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 9)
        c.drawString(46, 37, f"{len(rows)} mathematical manuscripts")
        c.drawRightString(width - 46, 37, str(page + 1))
        c.showPage()
    c.save()
    stream.seek(0)
    return PdfReader(stream), links


def main():
    with (HERE / "Contents.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    contents, links = index(rows)
    w = PdfWriter()
    w.add_metadata({"/Title": "Supplementary Manuscripts", "/Author": "",
                    "/Subject": "Graph theory and combinatorics"})
    for page in contents.pages:
        w.add_page(page)
    w.add_outline_item("Contents", 0)
    total_links = 0
    for row in rows:
        doc = PdfReader(HERE / row["PDF"])
        offset = len(w.pages)
        assert offset + 1 == int(row["First page"])
        assert len(doc.pages) + offset == int(row["Last page"])
        destinations = doc.named_destinations
        for page in doc.pages:
            w.add_page(page)
        w.add_outline_item(row["ID"] + "   " + row["Title"], offset)
        # Each LaTeX paper reuses local names. Resolve these within that paper
        # before adding any links to the volume.
        for i in range(len(doc.pages)):
            page = w.pages[offset+i]
            for ref in page.get("/Annots", []):
                obj = ref.get_object()
                action = obj.get("/A")
                if action is None:
                    continue
                action = action.get_object()
                if action.get("/S") != "/GoTo":
                    continue
                label = action["/D"]
                if isinstance(label, str):
                    dest = destinations[label]
                    target = doc.get_destination_page_number(dest)
                    assert 0 <= target < len(doc.pages)
                    action[NameObject("/D")] = ArrayObject(
                        [w.pages[offset+target].indirect_reference] + list(dest.dest_array)[1:])
                    total_links += 1
    for page, rect, dest in links:
        w.add_annotation(page, Link(rect=rect, target_page_index=dest))
    w.compress_identical_objects(remove_identicals=True, remove_orphans=True)
    path = HERE / "Supplementary-Manuscripts.pdf"
    w.write(path)
    print(len(rows), "papers,", len(w.pages), "pages,", total_links, "local links")


if __name__ == "__main__":
    main()
