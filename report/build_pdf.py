"""Create the report PDF from the editable DOCX and refresh its static TOC."""
from io import BytesIO
from pathlib import Path
import json
import re

from docx import Document as WordDocument
from docx.text.paragraph import Paragraph as WordParagraph
from docx.table import Table as WordTable
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak, Image,
    Table, LongTable, TableStyle, KeepTogether
)
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DOCX = ROOT / "report" / "CampusFind_Project_Report.docx"
FINAL_DOCX = ROOT / "report" / "CampusFind_Project_Report_Final.docx"
PDF = ROOT / "report" / "CampusFind_Project_Report.pdf"
MAP = ROOT / "report" / "toc_page_map.json"
OUTLINE = ROOT / "report" / "outline.json"
TOC_NAMES = {
    "TOC_CERT":"CERTIFICATE","TOC_DECL":"DECLARATION","TOC_ACK":"ACKNOWLEDGEMENT","TOC_ABS":"ABSTRACT",
    "TOC_1":"CHAPTER 1: INTRODUCTION","TOC_2":"CHAPTER 2: OBJECTIVES AND SCOPE",
    "TOC_3":"CHAPTER 3: REQUIREMENTS","TOC_4":"CHAPTER 4: TECHNOLOGIES USED",
    "TOC_5":"CHAPTER 5: SYSTEM DESIGN AND ARCHITECTURE","TOC_6":"CHAPTER 6: IMPLEMENTATION",
    "TOC_7":"CHAPTER 7: SCREENSHOTS AND RESULTS","TOC_8":"CHAPTER 8: TESTING",
    "TOC_9":"CHAPTER 9: CONCLUSION AND FUTURE SCOPE","TOC_10":"CHAPTER 10: REFERENCES"}
PAGE_MAP = json.loads(MAP.read_text(encoding="utf-8")) if MAP.exists() else {}

def register_fonts():
    reg = Path(r"C:\Windows\Fonts\times.ttf")
    bold = Path(r"C:\Windows\Fonts\timesbd.ttf")
    italic = Path(r"C:\Windows\Fonts\timesi.ttf")
    bolditalic = Path(r"C:\Windows\Fonts\timesbi.ttf")
    if reg.exists() and bold.exists():
        pdfmetrics.registerFont(TTFont("TimesNR", str(reg)))
        pdfmetrics.registerFont(TTFont("TimesNR-Bold", str(bold)))
        if italic.exists(): pdfmetrics.registerFont(TTFont("TimesNR-Italic", str(italic)))
        if bolditalic.exists(): pdfmetrics.registerFont(TTFont("TimesNR-BoldItalic", str(bolditalic)))
        pdfmetrics.registerFontFamily("TimesNR", normal="TimesNR", bold="TimesNR-Bold",
                                      italic="TimesNR-Italic" if italic.exists() else "TimesNR",
                                      boldItalic="TimesNR-BoldItalic" if bolditalic.exists() else "TimesNR-Bold")
        return "TimesNR", "TimesNR-Bold"
    return "Times-Roman", "Times-Bold"

FONT, FONT_BOLD = register_fonts()
PAGE_W, PAGE_H = A4
LEFT, RIGHT, TOP, BOTTOM = 1.15*inch, .9*inch, .82*inch, .82*inch
CONTENT_W = PAGE_W-LEFT-RIGHT

def build_styles():
    base = getSampleStyleSheet()
    styles = {
        "Normal": ParagraphStyle("NormalCF", parent=base["BodyText"], fontName=FONT,
            fontSize=11.5, leading=16.2, textColor=colors.HexColor("#192128"),
            spaceAfter=6, alignment=TA_JUSTIFY, allowWidows=0, allowOrphans=0),
        "Title": ParagraphStyle("TitleCF", fontName=FONT_BOLD, fontSize=26, leading=31,
            alignment=TA_CENTER, textColor=colors.black, spaceBefore=20, spaceAfter=8),
        "Heading 1": ParagraphStyle("H1CF", fontName=FONT_BOLD, fontSize=16, leading=20,
            textColor=colors.black, spaceBefore=10, spaceAfter=8, keepWithNext=True),
        "Heading 2": ParagraphStyle("H2CF", fontName=FONT_BOLD, fontSize=13, leading=17,
            textColor=colors.black, spaceBefore=8, spaceAfter=5, keepWithNext=True),
        "Caption": ParagraphStyle("CaptionCF", fontName="TimesNR-Italic" if FONT=="TimesNR" else FONT,
            fontSize=9.5, leading=12, alignment=TA_CENTER, textColor=colors.HexColor("#465058"),
            spaceBefore=2, spaceAfter=9),
        "List Bullet": ParagraphStyle("BulletCF", fontName=FONT, fontSize=11.5, leading=15.5,
            leftIndent=18, firstLineIndent=-10, bulletIndent=3, spaceAfter=3, textColor=colors.HexColor("#192128")),
        "Cell": ParagraphStyle("CellCF", fontName=FONT, fontSize=8.8, leading=11.5,
            textColor=colors.HexColor("#192128"), spaceAfter=0),
        "CellSmall": ParagraphStyle("CellSmallCF", fontName=FONT, fontSize=7.3, leading=9.3,
            textColor=colors.HexColor("#192128"), spaceAfter=0),
        "CellHeader": ParagraphStyle("CellHeaderCF", fontName=FONT_BOLD, fontSize=8.7, leading=11,
            textColor=colors.white, spaceAfter=0),
        "TOC1": ParagraphStyle("TOC1CF", fontName=FONT, fontSize=10.3, leading=14.2,
            leftIndent=0, firstLineIndent=0, rightIndent=20, spaceBefore=1, spaceAfter=1),
        "TOC2": ParagraphStyle("TOC2CF", fontName=FONT, fontSize=9.6, leading=12.5,
            leftIndent=16, firstLineIndent=0, rightIndent=20, spaceBefore=0, spaceAfter=0),
    }
    return styles

STYLES = build_styles()

class CampusDoc(BaseDocTemplate):
    def __init__(self, path, toc):
        super().__init__(str(path), pagesize=A4, leftMargin=LEFT, rightMargin=RIGHT,
                         topMargin=TOP, bottomMargin=BOTTOM, title="CampusFind Full Stack Project Report")
        frame = Frame(LEFT, BOTTOM, CONTENT_W, PAGE_H-TOP-BOTTOM, id="body", leftPadding=0,
                      rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates(PageTemplate(id="campus", frames=frame, onPage=self.page_decoration))
        self.heading_pages = {}
        self._heading_counter = 0

    def page_decoration(self, canvas, doc):
        canvas.saveState()
        if doc.page > 1:
            canvas.setFont(FONT, 7.8); canvas.setFillColor(colors.HexColor("#5A646C"))
            canvas.drawRightString(PAGE_W-RIGHT, PAGE_H-.43*inch, "CAMPUSFIND  |  FULL STACK PROJECT REPORT")
            canvas.drawCentredString(PAGE_W/2, .43*inch,
                f"Sai University  ·  Academic Session 2026–2027  ·  Page {doc.page}")
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if not isinstance(flowable, Paragraph): return
        style_name=flowable.style.name
        level=0 if style_name in ("H1CF","temp_Heading1") else 1 if style_name in ("H2CF","temp_Heading2") else None
        if level is None: return
        text = flowable.getPlainText().strip()
        if not text or text == "TABLE OF CONTENTS": return
        self._heading_counter += 1
        key = f"cfheading{self._heading_counter}"
        self.canv.bookmarkPage(key)
        try: self.canv.addOutlineEntry(text, key, level=level, closed=False)
        except Exception: pass
        self.notify("TOCEntry", (level, text, self.page, key))
        self.heading_pages[text] = self.page

def paragraph_markup(p):
    # Keep Word run emphasis and explicit font sizes while escaping source text.
    chunks=[]
    for run in p.runs:
        raw=run.text.replace("\t","    ")
        if not raw: continue
        txt=escape(raw).replace("\n","<br/>")
        if "◉" in txt: txt=txt.replace("◉","")
        if run.bold: txt=f"<b>{txt}</b>"
        if run.italic: txt=f"<i>{txt}</i>"
        if run.font.color and run.font.color.rgb:
            rgb=str(run.font.color.rgb)
            txt=f'<font color="#{rgb}">{txt}</font>'
        if run.font.size:
            txt=f'<font size="{run.font.size.pt:.1f}">{txt}</font>'
        chunks.append(txt)
    return "".join(chunks) or escape(p.text or "")

def image_flowables(p, word):
    result=[]
    for blip in p._p.xpath(".//a:blip"):
        rid=blip.get(qn("r:embed"))
        part=word.part.related_parts.get(rid)
        if part:
            img=Image(BytesIO(part.blob), width=6.15*inch, height=3.45*inch, kind="proportional")
            img.hAlign="CENTER"; img._alt=blip.getparent().getparent().get("descr","CampusFind diagram")
            result.append(img)
    return result

def word_paragraph_to_flowables(p, word):
    # Word page-break paragraphs are preserved as real PDF page breaks.
    brs=p._p.xpath(".//w:br")
    if any(br.get(qn("w:type"))=="page" for br in brs):
        return [PageBreak()]
    name=p.style.name if p.style else "Normal"
    text=paragraph_markup(p)
    result=[]
    if text.strip():
        style=STYLES.get(name, STYLES["Normal"])
        alignment=p.alignment
        if name=="Normal" and ("https://" in p.text or "http://" in p.text):
            alignment=0
        aligns={0:TA_LEFT,1:TA_CENTER,2:TA_RIGHT,3:TA_JUSTIFY}
        before=p.paragraph_format.space_before.pt if p.paragraph_format.space_before else 0
        after=p.paragraph_format.space_after.pt if p.paragraph_format.space_after else 0
        explicit_sizes=[r.font.size.pt for r in p.runs if r.font.size]
        largest=max(explicit_sizes or [style.fontSize])
        leading=max(style.leading,largest*1.25)
        kwargs={"spaceBefore":before,"spaceAfter":after,"leading":leading}
        if alignment in aligns: kwargs["alignment"]=aligns[alignment]
        style=ParagraphStyle("temp_"+name.replace(" ",""),parent=style,**kwargs)
        if name=="List Bullet":
            result.append(Paragraph(f'<bullet>&bull;</bullet>{text}',style))
        else:
            result.append(Paragraph(text,style))
    result.extend(image_flowables(p,word))
    return result

def table_widths(table):
    vals=[]
    for cell in table.rows[0].cells:
        try: vals.append(float(cell.width)/914400.0)
        except Exception: vals.append(1)
    total=sum(vals)
    if total <= 0: return [CONTENT_W/len(vals)]*len(vals)
    scale=CONTENT_W/total
    return [v*scale for v in vals]

def table_flowable(table):
    raw=[[cell.text for cell in row.cells] for row in table.rows]
    # Replace the editable DOCX page markers with actual page numbers from the prior build.
    if raw and raw[0] and raw[0][0].strip()=="Chapter / Section":
        for row in raw[1:]:
            key=row[1].strip()
            title=TOC_NAMES.get(key)
            row[1]=str(PAGE_MAP.get(title,"")) if title else ""
    size=STYLES["CellSmall"] if len(raw[0])>=5 else STYLES["Cell"]
    data=[]
    for ri,row in enumerate(raw):
        cellstyle=STYLES["CellHeader"] if ri==0 else size
        data.append([Paragraph(escape(text).replace("\n","<br/>"),cellstyle) for text in row])
    widths=table_widths(table)
    t=LongTable(data,colWidths=widths,repeatRows=1,hAlign="CENTER")
    commands=[("GRID",(0,0),(-1,-1),.45,colors.HexColor("#D9D9D9")),
              ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#174962")),
              ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
              ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
              ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]
    for ri in range(1,len(data)):
        if ri%2==0: commands.append(("BACKGROUND",(0,ri),(-1,ri),colors.HexColor("#F2F7F9")))
    t.setStyle(TableStyle(commands))
    return t

def document_story(word):
    story=[]
    body=word._element.body
    for child in body.iterchildren():
        if child.tag.endswith("}p"):
            p=WordParagraph(child,word)
            story.extend(word_paragraph_to_flowables(p,word))
        elif child.tag.endswith("}tbl"):
            t=WordTable(child,word); converted=table_flowable(t)
            story.append(converted); story.append(Spacer(1,8))
    return story

def update_docx_toc(page_map):
    name_to_key={
        "TOC_CERT":"CERTIFICATE","TOC_DECL":"DECLARATION","TOC_ACK":"ACKNOWLEDGEMENT","TOC_ABS":"ABSTRACT",
        "TOC_1":"CHAPTER 1: INTRODUCTION","TOC_2":"CHAPTER 2: OBJECTIVES AND SCOPE",
        "TOC_3":"CHAPTER 3: REQUIREMENTS","TOC_4":"CHAPTER 4: TECHNOLOGIES USED",
        "TOC_5":"CHAPTER 5: SYSTEM DESIGN AND ARCHITECTURE","TOC_6":"CHAPTER 6: IMPLEMENTATION",
        "TOC_7":"CHAPTER 7: SCREENSHOTS AND RESULTS","TOC_8":"CHAPTER 8: TESTING",
        "TOC_9":"CHAPTER 9: CONCLUSION AND FUTURE SCOPE","TOC_10":"CHAPTER 10: REFERENCES"}
    doc=WordDocument(str(DOCX))
    for table in doc.tables:
        for row in table.rows:
            if len(row.cells)<2: continue
            token=row.cells[1].text.strip()
            if token in name_to_key:
                page=page_map.get(name_to_key[token],"")
                row.cells[1].text=str(page)
    doc.save(str(FINAL_DOCX))

word=WordDocument(str(DOCX))
story=document_story(word)
pdfdoc=CampusDoc(PDF,None)
pdfdoc.build(story)
page_map=pdfdoc.heading_pages
OUTLINE.write_text(json.dumps(page_map,ensure_ascii=False,indent=2),encoding="utf-8")
MAP.write_text(json.dumps(page_map,ensure_ascii=False,indent=2),encoding="utf-8")
update_docx_toc(page_map)
print("PDF:",PDF)
print("Pages:",pdfdoc.page)
print("TOC pages:",{k:v for k,v in page_map.items() if k in ("CERTIFICATE","DECLARATION","ACKNOWLEDGEMENT","ABSTRACT") or k.startswith("CHAPTER ")})
