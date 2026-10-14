#!/usr/bin/env python3
"""Build the independent portfolio evaluation PDF from published source results.

Requires reportlab, matplotlib. Use: python3 scripts/generate_pdf.py
"""
import csv
from pathlib import Path
from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                               PageBreak, Image, KeepTogether)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/'figures'
FIG.mkdir(exist_ok=True)
DATA=list(csv.DictReader((ROOT/'results/summary.csv').open(newline='')))
INDEX={(r['condition'],r['arm']):int(r['knowledge_pass']) for r in DATA}
assert len(DATA)==12
INK='#142B42'
TEAL='#137F85'
MID='#7093A0'
CORAL='#DAA144'
LIGHT='#F1F7F7'
FAINT='#E5EBF0'
TEXT='#273B4D'
labels=['Bare','Dump','Selected','Oracle']
values=[INDEX[('e4b-ctx2k',a)]/30*100 for a in ('bare','dump','selected','oracle')]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
fig,ax=plt.subplots(figsize=(10.5,4.1),dpi=180)
bars=ax.barh(labels[::-1],values[::-1],height=.62,color=['#A7BAC4','#137F85','#C7A059','#DCE5EA'][::-1])
for bar,v in zip(bars,values[::-1]):
    ax.text(min(v+1.2,94),bar.get_y()+bar.get_height()/2,f'{v:.1f}%',va='center',ha='left',weight='bold',color=INK)
ax.set_xlim(0,100); ax.xaxis.set_major_locator(MultipleLocator(20)); ax.grid(axis='x',alpha=.17)
ax.set_axisbelow(True)
for sp in ax.spines.values():sp.set_visible(False)
ax.set_xlabel('Knowledge-task pass rate (30 tasks)',fontsize=9,color=TEXT)
ax.tick_params(axis='y',length=0,pad=8);ax.tick_params(axis='x',length=0,colors=TEXT)
fig.patch.set_facecolor('white');ax.set_facecolor('white')
fig.subplots_adjust(left=.17,right=.95,top=.96,bottom=.16)
fig.savefig(FIG/'primary_lift.png',dpi=180,facecolor='white')
plt.close(fig)

import numpy as np
experiments=['E4B | 2k','E4B | 12k','26B | 8k']
conditions=['e4b-ctx2k','e4b-ctx12k','26b-ctx8k']
arms=['bare','dump','selected','oracle']
bar_colors=['#A7BAC4','#C7A059','#137F85','#55798B']
x=np.arange(3); w=.19
fig,ax=plt.subplots(figsize=(10.5,3.85),dpi=180)
for n,arm in enumerate(arms):
    v=[INDEX[(cond,arm)]/30*100 for cond in conditions]
    ax.bar(x+(n-1.5)*w,v,width=w,color=bar_colors[n],label=labels[n])
ax.set_xticks(x,experiments);ax.set_ylim(0,105);ax.yaxis.set_major_locator(MultipleLocator(20))
ax.grid(axis='y',alpha=.16);ax.set_axisbelow(True)
for sp in ax.spines.values():sp.set_visible(False)
ax.tick_params(axis='x',length=0,pad=10);ax.tick_params(axis='y',length=0)
ax.set_ylabel('Knowledge-task pass rate (%)',fontsize=10,color=TEXT)
ax.legend(ncol=4,loc='upper center',bbox_to_anchor=(.5,1.11),frameon=False,fontsize=9)
fig.subplots_adjust(top=.79,bottom=.17,left=.1,right=.96)
fig.savefig(FIG/'all_conditions.png',dpi=180,facecolor='white');plt.close(fig)

FONTDIR=Path('/usr/share/fonts/TTF/inter')
pdfmetrics.registerFont(TTFont('Inter',(FONTDIR/'Inter-Regular.ttf').as_posix()))
pdfmetrics.registerFont(TTFont('Inter-Bold',(FONTDIR/'Inter-Bold.ttf').as_posix()))
pdfmetrics.registerFont(TTFont('Inter-Medium',(FONTDIR/'Inter-Medium.ttf').as_posix()))
pdfmetrics.registerFont(TTFont('Inter-SemiBold',(FONTDIR/'Inter-SemiBold.ttf').as_posix()))
pdfmetrics.registerFontFamily('Inter',normal='Inter',bold='Inter-Bold')

name=ROOT/'Context_Lift_v0_Evaluation_Case_Study.pdf'
doc=SimpleDocTemplate(str(name),pagesize=letter,leftMargin=46,rightMargin=46,
                      topMargin=58,bottomMargin=52,title='Context Lift v0 | Independent Model Evaluation',
                      author='Corey Jacobs, research direction; Fable (Claude), implementation',
                      subject='Controlled local LLM benchmark: frontier-authored reusable Cards and small-model coding lift')
W=letter[0]-92
styles={}
styles['eyebrow']=ParagraphStyle('eyebrow',fontName='Inter-SemiBold',fontSize=8,leading=11,textColor=colors.HexColor(TEAL),spaceAfter=7)
styles['h1']=ParagraphStyle('h1',fontName='Inter-Bold',fontSize=26,leading=31,textColor=colors.HexColor(INK),spaceAfter=7)
styles['deck']=ParagraphStyle('deck',fontName='Inter-Medium',fontSize=11.5,leading=16,textColor=colors.HexColor(TEXT),spaceAfter=13)
styles['h2']=ParagraphStyle('h2',fontName='Inter-Bold',fontSize=14,leading=18,textColor=colors.HexColor(INK),spaceBefore=9,spaceAfter=8)
styles['h3']=ParagraphStyle('h3',fontName='Inter-SemiBold',fontSize=10,leading=14,textColor=colors.HexColor(TEAL),spaceBefore=5,spaceAfter=4)
styles['body']=ParagraphStyle('body',fontName='Inter',fontSize=9,leading=13.5,textColor=colors.HexColor(TEXT),spaceAfter=7)
styles['small']=ParagraphStyle('small',fontName='Inter',fontSize=7.5,leading=11,textColor=colors.HexColor(TEXT),spaceAfter=5)
styles['caption']=ParagraphStyle('caption',fontName='Inter',fontSize=7,leading=10,textColor=colors.HexColor('#5B6E7C'),spaceAfter=8)
styles['table']=ParagraphStyle('table',fontName='Inter',fontSize=8,leading=11,textColor=colors.HexColor(TEXT))
styles['tablehead']=ParagraphStyle('tablehead',fontName='Inter-SemiBold',fontSize=7.8,leading=11,textColor=colors.white)
styles['kpi_label']=ParagraphStyle('kpi_label',fontName='Inter-Medium',fontSize=8,leading=11,textColor=colors.HexColor(TEXT),alignment=TA_CENTER)
styles['kpi_value']=ParagraphStyle('kpi_value',fontName='Inter-Bold',fontSize=18,leading=23,textColor=colors.HexColor(INK),alignment=TA_CENTER)
styles['link']=ParagraphStyle('link',fontName='Inter-SemiBold',fontSize=8.3,leading=13,textColor=colors.HexColor(TEAL),spaceAfter=7)
P=lambda s,sty='body':Paragraph(s,styles[sty])
def span_cell(text):
    return [P(text,'kpi_value'),P('Observed result','kpi_label')]
def kpi(value,label):
    return [P(value,'kpi_value'),P(label,'kpi_label')]
def block(content,bg=LIGHT,outline=None,pad=11):
    t=Table([[content]],colWidths=[W],hAlign='LEFT')
    ts=[('BACKGROUND',(0,0),(-1,-1),colors.HexColor(bg)),('LEFTPADDING',(0,0),(-1,-1),pad),
        ('RIGHTPADDING',(0,0),(-1,-1),pad),('TOPPADDING',(0,0),(-1,-1),pad),
        ('BOTTOMPADDING',(0,0),(-1,-1),pad)]
    if outline:ts.append(('LINEBELOW',(0,0),(-1,-1),1,colors.HexColor(outline)))
    t.setStyle(TableStyle(ts))
    return t
def common_page(canvas,doc):
    canvas.saveState()
    ww,hh=letter
    canvas.setFillColor(colors.HexColor(INK))
    canvas.rect(0,hh-11,ww,11,fill=1,stroke=0)
    canvas.setFillColor(colors.HexColor(TEAL))
    canvas.rect(0,hh-11,130,11,fill=1,stroke=0)
    canvas.setStrokeColor(colors.HexColor(FAINT));canvas.setLineWidth(.7)
    canvas.line(46,39,ww-46,39)
    canvas.setFont('Inter-Medium',7.2);canvas.setFillColor(colors.HexColor('#597180'))
    canvas.drawString(46,26,'CONTEXT LIFT v0   |   VERIFIED RESEARCH CASE STUDY')
    canvas.drawRightString(ww-46,26,f'{doc.page} / 3')
    canvas.restoreState()
story=[]

# PAGE 1
story.extend([
P('EVIDENCE-BASED MODEL EVALUATION  /  OCTOBER 2026','eyebrow'),
P('Context Lift v0','h1'),
P('Frontier-authored knowledge Cards lift coding correctness for local, small-context language models.','deck'),
P('<b>Research direction:</b> Corey Jacobs &nbsp;&nbsp;|&nbsp;&nbsp; <b>Experimental author and executor:</b> Fable (Claude), AI collaborator','small'),
Spacer(1,7),
])
kpis=Table([[kpi('+53.3 pp','Selected vs. bare, 2k window'), kpi('19 / 30','Selected-context task successes'),kpi('420','Recorded model attempts')]],
           colWidths=[W/3]*3,hAlign='LEFT')
kpis.setStyle(TableStyle([
('BACKGROUND',(0,0),(-1,-1),colors.HexColor(LIGHT)),
('LINEAFTER',(0,0),(1,0),1,colors.white),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10),
('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)
]))
story.extend([kpis,Spacer(1,13),P('Primary controlled result','h2'),
 Image(str(FIG/'primary_lift.png'),width=W,height=W*4.1/10.5),
 P('Gemma 4 E4B at 2,048-token context; 30 knowledge-dependent Python tasks per condition. Bars show pass rates from real local model executions.','caption'),
 block(P('<b>Finding.</b> Task-selected Cards raised functional correctness from <b>10.0%</b> to <b>63.3%</b> (+53.3 percentage points; 6.33x baseline). Selected context exceeded an equally constrained truncated documentation dump by <b>46.7 percentage points</b>.','body')),
 Spacer(1,9),
 P('What this measures','h3'),
 P('A frontier model wrote reusable technical Cards. Smaller models performed the coding. The experiment tests whether delivering those Cards within a tight token budget improves the models&#39; implementation of unfamiliar rules. It does <b>not</b> measure training, generalized intelligence, safety robustness or monetary cost reduction.','body'),
 PageBreak()])
# PAGE 2
story.extend([P('METHOD AND CONTRASTS','eyebrow'),P('A controlled four-arm evaluation','h1'),
 P('Thirty tasks required unfamiliar domain-specific programming rules; five controls required no Card. Ten rule Cards and ten distractor Cards were authored for the task bank. Each experimental arm used the same task identities and executable tests.','body')])
arm_data=[
[P('Condition','tablehead'),P('Task information available to the coding model','tablehead')],
[P('<b>Bare</b>','table'),P('Only task interface and output requirements','table')],
[P('<b>Dump</b>','table'),P('Full deck, truncated when necessary to the context budget','table')],
[P('<b>Selected</b>','table'),P('Task-ranked Cards, packed to about 700 estimated tokens','table')],
[P('<b>Oracle</b>','table'),P('The directly relevant rule Card supplied as a reference condition','table')],
]
tt=Table(arm_data,colWidths=[100,W-100],hAlign='LEFT',repeatRows=1)
tt.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(INK)),
('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F4F7F9')]),
('VALIGN',(0,0),(-1,-1),'TOP'),
('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9)]))
story.extend([tt,Spacer(1,12),P('Three actual model sweeps','h2')])
td=[
[P('Local model / context','tablehead'),P('Bare','tablehead'),P('Dump','tablehead'),P('Selected','tablehead'),P('Oracle','tablehead')],
[P('E4B / 2,048','table'),P('3/30','table'),P('5/30','table'),P('<b>19/30</b>','table'),P('23/30','table')],
[P('E4B / 12,288','table'),P('2/30','table'),P('21/30','table'),P('<b>21/30</b>','table'),P('24/30','table')],
[P('26B A4B / 8,192','table'),P('3/30','table'),P('24/30','table'),P('<b>26/30</b>','table'),P('26/30','table')]
]
t=Table(td,colWidths=[W*.32,W*.16,W*.16,W*.19,W*.17],hAlign='LEFT')
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(INK)),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F4F7F9')]),
('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10),('LEFTPADDING',(0,0),(-1,-1),8)]))
story.extend([t,Spacer(1,12),
P('Counts are knowledge-task successes out of 30. Across three sweeps and four arms, 420 model-generated attempts were recorded. Five coding controls were also executed per arm.','caption'),
block(P('<b>Important negative result.</b> When the whole deck fit in context, dumping all Cards tied selected retrieval for E4B (21/30 versus 21/30). The larger model&#39;s 26/30 versus 24/30 difference fell below the experiment&#39;s stated secondary threshold. Selection mattered most when context was scarce.','small')),
Spacer(1,10),
P('Execution and grading','h3'),
P('Local Gemma 4 E4B and 26B A4B via LM Studio; temperature zero; one semantic attempt per task and arm. Executable Python assertions assigned PASS, FAIL or ERROR. Responses, run receipts and grading evidence were preserved in the originating workspace.','body'),
PageBreak()])
# PAGE 3
story.extend([P('FAILURE ANALYSIS AND PROVENANCE','eyebrow'),P('What the Cards enabled','h1'),
P('The largest gains were on specifications that ordinary Python familiarity could not recover. With selected Cards, the small E4B model implemented documented rules instead of inventing them.','body')])
gain=[
[P('Knowledge category','tablehead'),P('Bare','tablehead'),P('Selected','tablehead')],
[P('Identifier syntax, slug constraints, aliases','table'),P('0/3','table'),P('<b>3/3</b>','table')],
[P('Trust labels and sort precedence','table'),P('0/3','table'),P('<b>2/3</b>','table')],
[P('Token budgets and packing rules','table'),P('0/3','table'),P('<b>2/3</b>','table')],
[P('Validation defaults and tags','table'),P('0/3','table'),P('<b>2/3</b>','table')],
[P('Receipt status and identifiers','table'),P('0/3','table'),P('<b>2/3</b>','table')],
[P('Runtime compatibility rules','table'),P('1/3','table'),P('<b>3/3</b>','table')],
]
t=Table(gain,colWidths=[W*.7,W*.15,W*.15],hAlign='LEFT')
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(INK)),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F4F7F9')]),
('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('VALIGN',(0,0),(-1,-1),'TOP'),
('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),6)]))
story.extend([t,Spacer(1,8),P('<b>Concrete trace:</b> In a trust-ranking task, the bare model invented unrelated categories and numeric parsing. Given the trust-policy Card, it implemented the correct precedence and passed the same test. The selected retriever delivered the reference Card for 27 of 30 knowledge tasks.','small'),
P('What did not work','h3'),
P('Exact context-packet formatting remained 0/3 for E4B, even with its reference Card. Added context also caused one general palindrome-control regression. Retrieval missed three relevant Cards; an offline search fix later reached 30/30 Card inclusion, but was <b>not</b> scored as a new model experiment.','small'),
P('Verification performed before publication','h3'),
P('<b>43/43</b> prepared source-release files matched their SHA-256 manifest entries; <b>12/12</b> original per-arm integrity receipts reported PASS; and <b>420/420</b> recorded outcomes reconciled to the published result summaries. A public Python script independently recomputes these totals from record-level metadata.','small'),
P('Claim boundaries','h3'),
P('One authored synthetic task bank; single attempts per arm; no confidence intervals or external replication. Temperature-zero runs varied across model reloads. A 26B oracle rerun followed memory pressure. Original raw responses and test harness remain in the private source archive; the 420 programs were <b>not</b> freshly rerun for this publication. No measured safety or dollar-cost claim is made.','small'),
Spacer(1,5),
block(P('<b>Research significance.</b> Frontier-authored reusable Cards can materially improve functional coding accuracy for a constrained local model, particularly when an entire knowledge base cannot fit in context. The next research step is unseen tasks, repeated trials and the amortized cost per correct implementation.','small')),
Spacer(1,10),
P('Public evidence and contact','h3'),
P('<link href="https://github.com/cwwjacobs/llm-context-lift-eval" color="#137F85"><b>github.com/cwwjacobs/llm-context-lift-eval</b></link>','link'),
P('Directed by Corey Jacobs. Fable (Claude) authored the Cards and performed experimental implementation and execution under direction. The study&#39;s raw evidence remains available for authorized review; the public companion contains the audit and result-level metadata.','caption')])
doc.build(story,onFirstPage=common_page,onLaterPages=common_page)
print('Created',name,'bytes',name.stat().st_size)
