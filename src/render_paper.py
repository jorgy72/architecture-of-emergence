"""Render the working paper with ReportLab; presentation only, no model/analysis."""
from pathlib import Path
import html,re
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle,getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,KeepTogether
from reportlab.lib.pagesizes import letter

ROOT=Path(__file__).resolve().parents[1]
BLUE=colors.HexColor('#183d52');GRAY=colors.HexColor('#59636b')

def inline(text):
 text=html.escape(text)
 text=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',text)
 text=re.sub(r'`([^`]+)`',r'<font name="Courier">\1</font>',text)
 text=re.sub(r'\[([^\]]+)\]\((https?://[^ )]+)\)',r'<link href="\2" color="#1d6078">\1</link>',text)
 return text

def main():
 out=ROOT/'paper/architecture-of-emergence-revised.pdf'
 doc=SimpleDocTemplate(str(out),pagesize=letter,rightMargin=58,leftMargin=58,topMargin=54,bottomMargin=52,title='The Architecture of Emergence: Definitions, Context, and Testable Changes in Representation',author='Michael Jorgensen, with ChatGPT / Codex (OpenAI)',pageCompression=1)
 styles=getSampleStyleSheet()
 styles.add(ParagraphStyle(name='PaperBody',fontName='Times-Roman',fontSize=11.1,leading=15.2,spaceAfter=9,allowWidows=0,allowOrphans=0))
 styles.add(ParagraphStyle(name='PaperTitle',fontName='Times-Bold',fontSize=29,leading=33,textColor=BLUE,spaceAfter=13))
 styles.add(ParagraphStyle(name='PaperSubtitle',fontName='Helvetica',fontSize=14,leading=18,textColor=BLUE,spaceAfter=16))
 styles.add(ParagraphStyle(name='PaperSection',fontName='Helvetica-Bold',fontSize=12.4,leading=16,textColor=BLUE,spaceBefore=18,spaceAfter=9,keepWithNext=True))
 styles.add(ParagraphStyle(name='PaperSmall',fontName='Helvetica',fontSize=8.1,leading=11,spaceAfter=7,textColor=GRAY))
 styles.add(ParagraphStyle(name='PaperCell',fontName='Helvetica',fontSize=7.7,leading=10))
 story=[];lines=(ROOT/'paper/paper.md').read_text().splitlines();i=0
 while i<len(lines):
  line=lines[i].strip()
  if not line or line.startswith('<!--'):i+=1;continue
  if line.startswith('|'):
   rows=[]
   while i<len(lines) and lines[i].strip().startswith('|'):
    cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
    if not all(re.fullmatch(r'[-: ]+',c) for c in cells):rows.append([Paragraph(inline(c),styles['PaperCell']) for c in cells])
    i+=1
   width=doc.width/len(rows[0]);t=Table(rows,colWidths=[width]*len(rows[0]),repeatRows=1,hAlign='LEFT')
   t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6eff3')),('LINEBELOW',(0,0),(-1,0),.7,BLUE),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f7f8')])]))
   story.extend([t,Spacer(1,12)]);continue
  if line.startswith('!['):
   match=re.search(r'\]\(([^)]+)\)',line)
   path=(ROOT/'paper'/match.group(1)).resolve() if match else ROOT/'output/accuracy.png'
   if path.exists():
    w,h=ImageReader(str(path)).getSize();story.append(Image(str(path),width=doc.width,height=doc.width*h/w));story.append(Spacer(1,10))
   i+=1;continue
  if line.startswith('### '):story.append(Paragraph(inline(line[4:]),styles['PaperSection']));i+=1;continue
  if line.startswith('## '):story.append(Paragraph(inline(line[3:]),styles['PaperSubtitle']));i+=1;continue
  if line.startswith('# '):story.append(Paragraph(inline(line[2:]),styles['PaperTitle']));i+=1;continue
  para=[line];i+=1
  while i<len(lines) and lines[i].strip() and not lines[i].strip().startswith(('#','|','<!--','![')):
   para.append(lines[i].strip());i+=1
  text=' '.join(para)
  style=styles['PaperSmall'] if re.match(r'^\[\d+\]',text) else styles['PaperBody']
  story.append(Paragraph(inline(text),style))
 def page(canvas,document):
  canvas.saveState();w,h=letter
  if document.page>1:
   canvas.setFont('Helvetica',8);canvas.setFillColor(GRAY);canvas.drawString(58,h-30,'THE ARCHITECTURE OF EMERGENCE  /  Working paper')
  canvas.setStrokeColor(colors.HexColor('#cfd9dd'));canvas.line(58,39,w-58,39)
  canvas.setFont('Helvetica',8);canvas.setFillColor(GRAY);canvas.drawString(58,25,'Jorgensen with ChatGPT / Codex  |  8 December 2026');canvas.drawRightString(w-58,25,str(document.page));canvas.restoreState()
 doc.build(story,onFirstPage=page,onLaterPages=page)
 print(out)

if __name__=='__main__':main()
