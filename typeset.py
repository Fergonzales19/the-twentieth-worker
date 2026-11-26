"""One-column, editable working-paper layout. All dimensions are in points unless noted."""

import csv
import re
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Inches, Pt, RGBColor


FONT = "Times New Roman"
TEXT_WIDTH = 6.5  # US Letter with 1-inch side margins


def _element(parent, name, **attributes):
    child = OxmlElement(name)
    for key, value in attributes.items():
        child.set(qn("w:" + key), str(value))
    parent.append(child)
    return child


def _text(paragraph, value):
    """Allow optional inline emphasis while keeping ordinary text literal."""
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", str(value)):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            paragraph.add_run(part[1:-1]).italic = True
        else:
            paragraph.add_run(part)
    return paragraph


def _hyperlink(paragraph, label, url):
    rel = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rel)
    run = _element(link, "w:r")
    props = _element(run, "w:rPr")
    _element(props, "w:color", val="303030")
    _element(props, "w:u", val="single")
    _element(run, "w:t").text = label
    paragraph._p.append(link)


class Manuscript:
    def __init__(self, results_dir):
        self.results_dir = Path(results_dir)
        self.document = Document()
        self._page_pending = False
        self._indent = False
        sec = self.document.sections[0]
        sec.page_width, sec.page_height = Inches(8.5), Inches(11)
        sec.top_margin, sec.bottom_margin = Inches(0.94), Inches(0.95)
        sec.left_margin = sec.right_margin = Inches(1)
        sec.footer_distance = Inches(0.46)
        sec.header_distance = Inches(0.4)
        styles = self.document.styles
        normal = styles["Normal"]
        normal.font.name, normal.font.size = FONT, Pt(12)
        normal.font.color.rgb = RGBColor.from_string("111111")
        self._font(normal)
        normal.paragraph_format.line_spacing = 1.23
        normal.paragraph_format.space_before = Pt(0)
        normal.paragraph_format.space_after = Pt(4)
        normal.paragraph_format.widow_control = True

        def style(name, size, *, before=0, after=0, bold=False, italic=False,
                  align=WD_ALIGN_PARAGRAPH.LEFT, leading=1.15,
                  keep=False, together=False, base="Normal"):
            s = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            s.base_style = styles[base]
            s.font.name, s.font.size = FONT, Pt(size)
            self._font(s)
            s.font.bold, s.font.italic = bold, italic
            s.font.color.rgb = RGBColor.from_string("111111")
            p = s.paragraph_format
            p.alignment = align
            p.space_before, p.space_after = Pt(before), Pt(after)
            p.line_spacing = leading
            p.keep_with_next, p.keep_together = keep, together
            p.widow_control = True
            return s

        center = WD_ALIGN_PARAGRAPH.CENTER
        style("Article Title", 25, before=5, after=4, bold=True, align=center, keep=True)
        style("Article Subtitle", 17, after=15, align=center, keep=True)
        style("Author Line", 13, after=4, align=center, keep=True)
        style("Date Line", 11.5, after=17, align=center, keep=True)
        style("Abstract Label", 12, after=5, bold=True, align=center, keep=True)
        abstract = style("Abstract Text", 11.5, after=7, leading=1.2)
        abstract.paragraph_format.left_indent = abstract.paragraph_format.right_indent = Inches(0.25)
        meta = style("Paper Metadata", 10.5, after=3, leading=1.1)
        meta.paragraph_format.left_indent = meta.paragraph_format.right_indent = Inches(0.25)
        for i, sz, before in [(1, 16, 14), (2, 13, 10)]:
            h = style(f"Article H{i}", sz, before=before, after=5, bold=True, keep=True, together=True)
            _element(h._element.get_or_add_pPr(), "w:outlineLvl", val=i - 1)
        style("Article Text", 12, after=4, leading=1.24, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        style("Displayed Equation", 12, before=4, after=7, align=center, together=True)
        style("Exhibit Caption", 11.5, before=8, after=5, bold=True, keep=True, together=True)
        style("Exhibit Artwork", 8, after=2, align=center, leading=1.0, keep=True, together=True)
        style("Exhibit Note", 10, before=4, after=8, leading=1.12)
        style("Data Heading", 9.5, bold=True, leading=1.02, together=True)
        style("Data Entry", 10, leading=1.04, together=True)
        ref = style("Reference Entry", 10.8, after=6, leading=1.13)
        ref.paragraph_format.left_indent = Inches(0.24)
        ref.paragraph_format.first_line_indent = Inches(-0.24)

        footer = sec.footer.paragraphs[0]
        footer.alignment = center
        footer.paragraph_format.space_after = Pt(0)
        footer.paragraph_format.line_spacing = 1
        field = _element(footer._p, "w:fldSimple", instr="PAGE")
        run = _element(field, "w:r")
        prop = _element(run, "w:rPr")
        _element(prop, "w:rFonts", ascii=FONT, hAnsi=FONT)
        _element(prop, "w:sz", val="21")
        _element(run, "w:t").text = "1"

    @staticmethod
    def _font(style):
        fonts = style._element.get_or_add_rPr().rFonts
        for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
            fonts.set(qn("w:" + attr), FONT)

    def _p(self, style, text=None):
        p = self.document.add_paragraph(style=style)
        if self._page_pending:
            p.paragraph_format.page_break_before = True
            self._page_pending = False
        return _text(p, text) if text is not None else p

    def rows(self, name):
        f = self.results_dir / name
        if not f.suffix:
            f = f.with_suffix(".csv")
        with f.open(encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))

    def title(self, title, subtitle, author, date):
        self.document.core_properties.title = title + (": " + subtitle if subtitle else "")
        self.document.core_properties.author = author
        self._p("Article Title", title)
        if subtitle:
            self._p("Article Subtitle", subtitle)
        self._p("Author Line", author)
        if date:
            self._p("Date Line", date)

    def abstract(self, text, keywords=None, jel=None):
        self._p("Abstract Label", "Abstract")
        self._p("Abstract Text", text)
        for name, val in [("Keywords", keywords), ("JEL classification", jel)]:
            if val:
                if isinstance(val, (tuple, list)):
                    val = ", ".join(val)
                par = self._p("Paper Metadata")
                par.add_run(name + ". ").italic = True
                par.add_run(val)

    def h1(self, text):
        self._indent = False
        return self._p("Article H1", text)

    def h2(self, text):
        self._indent = False
        return self._p("Article H2", text)

    def para(self, text):
        p = self._p("Article Text", text)
        if self._indent:
            p.paragraph_format.first_line_indent = Inches(0.21)
        self._indent = True
        return p

    def equation(self, text):
        return self._p("Displayed Equation", text)

    def page(self):
        self._page_pending = True
        self._indent = False

    def _note(self, note):
        if not note:
            return
        p = self._p("Exhibit Note")
        stripped = re.sub(r"^(?:Notes?|Source)[:. ]+","",str(note), flags=re.I)
        label = "Source. " if re.match(r"^Source[:. ]+", str(note), re.I) else "Notes. "
        p.add_run(label).italic = True
        _text(p, stripped)

    def figure(self, title, path, note=""):
        self._p("Exhibit Caption", title)
        p = self._p("Exhibit Artwork")
        shape = p.add_run().add_picture(str(path), width=Inches(TEXT_WIDTH))
        shape._inline.docPr.set("descr", title)
        p.paragraph_format.keep_with_next = bool(note)
        self._note(note)
        self._indent = False

    def table(self, title, headers, rows, widths, note=""):
        self._p("Exhibit Caption", title)
        n = len(headers)
        table = self.document.add_table(rows=0, cols=n)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        if widths is None:
            widths = [1] * n
        if len(widths) != n or min(widths) <= 0:
            raise ValueError(f"Invalid widths for {title}")
        col_widths = [Inches(TEXT_WIDTH * x / sum(widths)) for x in widths]
        for col, width in zip(table.columns, col_widths):
            col.width = width
        props = table._tbl.tblPr
        borders = _element(props, "w:tblBorders")
        for edge in ("top", "bottom", "left", "right", "insideH", "insideV"):
            if edge in ("top", "bottom"):
                _element(borders, "w:" + edge, val="single", sz="7", color="303030", space="0")
            else:
                _element(borders, "w:" + edge, val="nil")
        margins = _element(props, "w:tblCellMar")
        for edge, amount in (("top", 53), ("bottom", 51), ("left", 55), ("right", 55)):
            _element(margins, "w:" + edge, w=amount, type="dxa")

        body = list(rows)
        if any(len(row) != n for row in body):
            raise ValueError(f"Inconsistent row length in {title}")
        # Align numeric columns by their right edge while prose columns remain flush left.
        for_index = lambda i: [str(row[i]).strip() for row in body if str(row[i]).strip()]
        def numeric_column(i):
            values = for_index(i)
            return i > 0 and bool(values) and sum(bool(re.match(r"^[+\-−–—\d.(\[]", v)) for v in values) > len(values) / 2
        numeric = [numeric_column(i) for i in range(n)]
        for i, row in enumerate([headers] + body):
            cells = table.add_row().cells
            rowprops = table.rows[i]._tr.get_or_add_trPr()
            _element(rowprops, "w:cantSplit")
            if i == 0:
                _element(rowprops, "w:tblHeader", val="true")
            for j, (cell, val) in enumerate(zip(cells, row)):
                cell.width = col_widths[j]
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p = cell.paragraphs[0]
                p.style = self.document.styles["Data Heading" if i == 0 else "Data Entry"]
                if i == 0:
                    cellborders = _element(cell._tc.get_or_add_tcPr(), "w:tcBorders")
                    _element(cellborders, "w:bottom", val="single", sz="4", color="555555")
                    p.paragraph_format.keep_with_next = True
                if i == len(body) and note:
                    p.paragraph_format.keep_with_next = True
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if numeric[j] else WD_ALIGN_PARAGRAPH.LEFT
                _text(p, str(val).replace("|", "\n") if i == 0 else val)
        self._note(note)
        self._indent = False

    def reference(self, text, url=None):
        p = self._p("Reference Entry", text)
        if url:
            p.add_run("  ")
            if "doi.org/" in url:
                label = "doi:" + url.split("doi.org/", 1)[1]
            else:
                label = "Source"
            _hyperlink(p, label, url)
        return p

    def save(self, path):
        self.document.save(str(path))
