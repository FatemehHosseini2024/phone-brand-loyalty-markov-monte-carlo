"""Build the formal presentation deck for the brand-loyalty homework."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "outputs"
PPTX_PATH = BASE / "Phone_Brand_Loyalty_Markov_Monte_Carlo.pptx"

NAVY = RGBColor(0x14, 0x2B, 0x3D)
TEAL = RGBColor(0x1F, 0x7A, 0x6D)
CORAL = RGBColor(0xD9, 0x5F, 0x43)
GOLD = RGBColor(0xB8, 0x86, 0x1F)
LIGHT = RGBColor(0xF2, 0xF5, 0xF7)
DARK = RGBColor(0x22, 0x22, 0x22)
GREY = RGBColor(0x5A, 0x6B, 0x7A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = 13.333, 7.5


def slide(bg=WHITE):
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    r.fill.solid(); r.fill.fore_color.rgb = bg; r.line.fill.background()
    r.shadow.inherit = False
    return s


def box(s, x, y, w, h, fill=None, line=None):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill: r.fill.solid(); r.fill.fore_color.rgb = fill
    else: r.fill.background()
    if line: r.line.color.rgb = line; r.line.width = Pt(1)
    else: r.line.fill.background()
    r.shadow.inherit = False
    return r


def txt(s, x, y, w, h, text, size=18, bold=False, color=DARK, align=PP_ALIGN.LEFT,
        font="Calibri", italic=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln; p.alignment = align
        for run in p.runs:
            run.font.size = Pt(size); run.font.bold = bold
            run.font.color.rgb = color; run.font.name = font; run.font.italic = italic
    return tb


def bullets(s, x, y, w, h, items, size=17, color=DARK, spacing=10):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {it}"; p.space_after = Pt(spacing)
        for run in p.runs:
            run.font.size = Pt(size); run.font.color.rgb = color; run.font.name = "Calibri"
    return tb


def header(s, title, kicker="MARKOV CHAINS  ·  MONTE CARLO SIMULATION"):
    box(s, 0, 0, W, 1.05, fill=NAVY)
    txt(s, 0.6, 0.14, 12, 0.35, kicker, size=11, bold=True, color=RGBColor(0x9F, 0xC8, 0xBF))
    txt(s, 0.6, 0.42, 12.2, 0.6, title, size=27, bold=True, color=WHITE)


def footer(s, n):
    txt(s, 0.6, 7.08, 9, 0.3, "Multi-Agent Systems  —  Phone Brand Loyalty", size=10, color=GREY)
    txt(s, 12.3, 7.08, 0.5, 0.3, str(n), size=10, color=GREY, align=PP_ALIGN.RIGHT)


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def table(s, x, y, w, data, col_w, size=16, header_fill=NAVY):
    rows, cols = len(data), len(data[0])
    gt = s.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(0.45 * rows)).table
    for j, cw in enumerate(col_w): gt.columns[j].width = Inches(cw)
    for i, row in enumerate(data):
        for j, val in enumerate(row):
            c = gt.cell(i, j); c.text = str(val)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            for p in c.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER
                for run in p.runs:
                    run.font.size = Pt(size); run.font.name = "Calibri"
                    run.font.bold = (i == 0)
                    run.font.color.rgb = WHITE if i == 0 else DARK
            c.fill.solid()
            c.fill.fore_color.rgb = header_fill if i == 0 else (LIGHT if i % 2 else WHITE)
    return gt


# ---------------------------------------------------------------- 1 title
s = slide(bg=NAVY)
box(s, 0, 5.55, W, 0.06, fill=TEAL)
txt(s, 0.9, 1.5, 11.5, 0.5, "MULTI-AGENT SYSTEMS  ·  HOMEWORK", size=14, bold=True, color=RGBColor(0x9F, 0xC8, 0xBF))
txt(s, 0.9, 2.05, 11.8, 1.9, "Phone Brand Loyalty", size=48, bold=True, color=WHITE)
txt(s, 0.9, 3.05, 11.8, 0.8, "A Markov Chain Simulation with the Monte Carlo Method", size=26, color=RGBColor(0xD7, 0xE3, 0xEA))
txt(s, 0.9, 4.35, 11.8, 0.9, "Agent-based simulation in Python  ·  1,000 customers  ·  50 years  ·  1,000 Monte Carlo runs", size=16, color=RGBColor(0xAF, 0xC2, 0xCF))
txt(s, 0.9, 5.85, 11.8, 0.9, "Seyedeh Fatemeh Hosseini\nInstructor: Dr. Ebrahim Sahafizadeh", size=16, color=WHITE)
notes(s, "سلام. موضوع ارائه‌ی من شبیه‌سازی وفاداری مشتریان به برندهای موبایل است. سه برند A و B و C داریم و می‌خواهیم با زنجیره‌ی مارکوف و روش مونت‌کارلو ببینیم سهم هر برند در بازار در طول زمان چطور تغییر می‌کند و در نهایت به چه مقادیری می‌رسد. هر مشتری در مدل من یک عامل (Agent) است.")

# ---------------------------------------------------------------- 2 problem
s = slide(); header(s, "1  ·  The problem: customers switch brands")
bullets(s, 0.6, 1.5, 7.4, 4.5, [
    "Every year, each customer keeps their phone brand or switches to another one.",
    "Three brands — A, B, C — are the three states of the system.",
    "The next brand depends only on the current brand (Markov property), not on the full history.",
    "Question: how does the market share of each brand evolve over time, and where does it settle?",
], size=18)
box(s, 8.4, 1.5, 4.3, 3.4, fill=LIGHT, line=TEAL)
txt(s, 8.7, 1.7, 3.8, 0.5, "Markov property", size=17, bold=True, color=NAVY)
txt(s, 8.7, 2.25, 3.8, 2.4, "P(Xₜ₊₁ = j | Xₜ = i, Xₜ₋₁, …)\n   =  P(Xₜ₊₁ = j | Xₜ = i)\n\nThe future depends on the\npresent state only.", size=16, color=DARK)
footer(s, 2)
notes(s, "در هر سال هر مشتری یا برندش را نگه می‌دارد یا عوض می‌کند. خاصیت مارکوف یعنی برند سال بعد فقط به برند فعلی بستگی دارد، نه به تاریخچه‌ی قبل از آن. سؤال اصلی: سهم بازار هر برند در طول زمان چه تغییری می‌کند و در نهایت کجا ثابت می‌شود؟")

# ---------------------------------------------------------------- 3 transition matrix
s = slide(); header(s, "2  ·  Transition matrix P")
txt(s, 0.6, 1.3, 7, 0.4, "Row = current brand,  column = brand next year", size=15, color=GREY, italic=True)
table(s, 0.6, 1.85, 6.6, [
    ["from \\ to", "A", "B", "C"],
    ["A", "0.7", "0.2", "0.1"],
    ["B", "0.1", "0.8", "0.1"],
    ["C", "0.2", "0.2", "0.6"],
], col_w=[1.8, 1.6, 1.6, 1.6], size=18)
bullets(s, 0.6, 4.15, 6.8, 2.6, [
    "A is kept with probability 0.7; B with 0.8 (most loyal); C with 0.6 (least loyal).",
    "Each row sums to 1:   Σⱼ Pᵢⱼ = 1  for every state i.",
], size=16)
box(s, 7.7, 1.5, 5.0, 4.9, fill=LIGHT, line=TEAL)
txt(s, 8.0, 1.7, 4.4, 0.5, "Reading one row — brand A", size=17, bold=True, color=NAVY)
txt(s, 8.0, 2.3, 4.4, 3.8, "A customer in A today:\n\n•  stays in A:   70%\n•  moves to B:  20%\n•  moves to C:  10%\n\nOut of 200 customers in A,\non average 140 stay in A\neach year  (200 × 0.7 = 140).", size=16)
footer(s, 3)
notes(s, "این ماتریس انتقال است. هر سطر برند فعلی و هر ستون برند سال بعد است. مثلاً مشتری A با احتمال ۷۰ درصد می‌ماند، ۲۰ درصد به B و ۱۰ درصد به C می‌رود. وفادارترین مشتری‌ها مال B هستند با ۸۰ درصد ماندگاری و کم‌وفاترین مال C با ۶۰ درصد. مجموع هر سطر باید یک باشد چون مشتری حتماً در یکی از سه حالت قرار می‌گیرد.")

# ---------------------------------------------------------------- 4 agent model
s = slide(); header(s, "3  ·  The agent-based model")
table(s, 0.6, 1.6, 12.1, [
    ["Concept", "In this model"],
    ["Agent", "One customer"],
    ["State", "The agent's current brand:  A, B or C"],
    ["Environment", "The phone market"],
    ["Time step", "One year"],
    ["Behaviour", "Stochastic — sampled from the agent's row of P"],
    ["Interaction", "None — agents decide independently"],
], col_w=[3.0, 9.1], size=16)
txt(s, 0.6, 6.15, 12.1, 0.6, "Initial distribution (from the slides):    π₀ = ( 0.20 , 0.30 , 0.50 )      →      200 in A,  300 in B,  500 in C  (of 1,000 agents)", size=16, bold=True, color=NAVY)
footer(s, 4)
notes(s, "از دید سیستم‌های چندعاملی: هر مشتری یک عامل است، حالتش برند فعلی اوست، محیط بازار موبایل است و هر گام زمانی یک سال است. عامل‌ها با هم تعامل مستقیم ندارند و هر کدام مستقل و به‌صورت تصادفی تصمیم می‌گیرد. شروع کار از اسلایدهاست: ۲۰ درصد A، سی درصد B و ۵۰ درصد C.")

# ---------------------------------------------------------------- 5 Monte Carlo
s = slide(); header(s, "4  ·  Monte Carlo: sampling the next state")
txt(s, 0.6, 1.35, 12, 0.5, "For each agent, draw one uniform random number  r ∈ [0, 1)  and compare it with the cumulative row of P.", size=17)
box(s, 0.6, 2.1, 12.1, 2.2, fill=LIGHT, line=TEAL)
txt(s, 0.9, 2.3, 11.5, 0.5, "Example — an agent currently in A   (row: 0.7 / 0.2 / 0.1)", size=17, bold=True, color=NAVY)
txt(s, 0.9, 2.85, 11.5, 1.3, "r < 0.70            →   stays in A\n0.70 ≤ r < 0.90   →   moves to B\nr ≥ 0.90            →   moves to C\n\nExample:  r = 0.82  lies in [0.70, 0.90),  so this customer moves  A → B.", size=16)
bullets(s, 0.6, 4.65, 12.1, 2.2, [
    "One run is noisy — its result depends on the random draws.",
    "Monte Carlo: repeat the whole experiment R = 1,000 times and average:    π̄ = (1/R) · Σᵣ π⁽ʳ⁾",
    "Averaging removes the noise of any single run and gives a reliable estimate.",
], size=17)
footer(s, 5)
notes(s, "روش مونت‌کارلو این‌طور کار می‌کند: برای هر عامل یک عدد تصادفی یکنواخت بین صفر و یک تولید می‌کنیم و با احتمال‌های تجمعی سطرش مقایسه می‌کنیم. مثلاً برای مشتری A اگر عدد ۰٫۸۲ بیاید چون بین ۰٫۷ و ۰٫۹ است به B می‌رود. چون یک اجرا نویز دارد، کل آزمایش را هزار بار تکرار و میانگین می‌گیریم.")

# ---------------------------------------------------------------- 6 algorithm / setup
s = slide(); header(s, "5  ·  Simulation algorithm and setup")
bullets(s, 0.6, 1.5, 7.6, 5.2, [
    "1.  Create 1,000 agents with π₀ = (0.20, 0.30, 0.50).",
    "2.  For each year, sample a new state for every agent from P (Monte Carlo step).",
    "3.  Record the % of agents in A, B and C.",
    "4.  Repeat for 50 years.",
    "5.  Repeat the whole run 1,000 times; average the final shares.",
    "6.  Compare with the exact evolution and the theoretical steady state.",
], size=17, spacing=13)
box(s, 8.6, 1.5, 4.1, 4.6, fill=LIGHT, line=TEAL)
txt(s, 8.9, 1.7, 3.6, 0.5, "Setup", size=17, bold=True, color=NAVY)
txt(s, 8.9, 2.3, 3.6, 3.6, "Language:  Python\nLibraries:  NumPy, Pandas,\nMatplotlib\nAgents:  1,000\nYears per run:  50\nMonte Carlo runs:  1,000\nRandom seed:  42\n(reproducible results)", size=16)
footer(s, 6)
notes(s, "الگوریتم کلی: اول هزار عامل با توزیع اولیه ساخته می‌شود، بعد برای هر سال برای تک‌تک عامل‌ها حالت جدید نمونه‌گیری می‌شود و درصدها ثبت می‌شود؛ این کار ۵۰ سال ادامه پیدا می‌کند و کل شبیه‌سازی هزار بار تکرار می‌شود. seed را ۴۲ گذاشتم تا نتایج دقیقاً قابل تکرار باشند.")

# ---------------------------------------------------------------- 7 steady state
s = slide(); header(s, "6  ·  Steady state: solving  πP = π")
bullets(s, 0.6, 1.5, 7.2, 4.8, [
    "Let π = (a, b, c) with a + b + c = 1.",
    "Column A:  a = 0.7a + 0.1b + 0.2c   →   3a = b + 2c",
    "Column C:  c = 0.1a + 0.1b + 0.6c   →   4c = a + b",
    "Combining:  c = 2a/3  and  b = 5a/3",
    "Total:  a + b + c = 10a/3 = 1   →   a = 0.30",
    "The steady state does not depend on the starting shares — only on P.",
], size=17, spacing=12)
for (label, val, col, yy) in [("Brand A", "30%", TEAL, 1.6), ("Brand B", "50%", CORAL, 3.15), ("Brand C", "20%", GOLD, 4.7)]:
    box(s, 8.3, yy, 4.4, 1.3, fill=LIGHT, line=col)
    txt(s, 8.6, yy + 0.18, 2.2, 0.5, label, size=17, bold=True, color=NAVY)
    txt(s, 10.6, yy + 0.1, 1.8, 0.8, val, size=30, bold=True, color=col, align=PP_ALIGN.RIGHT)
txt(s, 8.3, 6.25, 4.4, 0.4, "Check: 0.3 + 0.5 + 0.2 = 1  ✓   (also solved numerically in the code)", size=12, color=GREY)
footer(s, 7)
notes(s, "وضعیت پایدار از حل πP=π به دست می‌آید. از ستون A رابطه‌ی 3a=b+2c و از ستون C رابطه‌ی 4c=a+b درمی‌آید؛ با ترکیبشان b پنج‌سوم a و c دوسوم a می‌شود و چون مجموع باید یک باشد a می‌شود ۰٫۳. پس وضعیت پایدار: A سی درصد، B پنجاه درصد و C بیست درصد — و این به توزیع شروع بستگی ندارد. در کد هم همین را به‌صورت عددی حل کردم و دقیقاً همین اعداد در آمد.")

# ---------------------------------------------------------------- 8 trend chart
s = slide(); header(s, "7  ·  Result: trend of each brand per year (0–50)")
s.shapes.add_picture(str(OUT / "trend_percent_by_year.png"), Inches(1.85), Inches(1.25), width=Inches(9.6))
txt(s, 0.6, 6.6, 12.1, 0.4, "Simulated % of each brand in every year — one Monte Carlo run, 1,000 agents. Dashed lines: steady state (30% / 50% / 20%).", size=13, color=GREY, align=PP_ALIGN.CENTER)
footer(s, 8)
notes(s, "این نمودار اصلی کار است: درصد هر برند در هر سال تا سال ۵۰. می‌بینید C از ۵۰ درصد شروع می‌کند و سریع افت می‌کند تا حدود ۲۰ درصد، B از ۳۰ درصد بالا می‌رود و به حدود ۵۰ درصد می‌رسد و A از ۲۰ به حدود ۳۰ درصد می‌رسد. از حدود سال دهم هر سه منحنی دور خط‌چین‌های وضعیت پایدار نوسان می‌کنند.")

# ---------------------------------------------------------------- 9 market share + stacked
s = slide(); header(s, "8  ·  Result: market composition over time")
s.shapes.add_picture(str(OUT / "stacked_area_market_share.png"), Inches(0.5), Inches(1.3), width=Inches(6.2))
s.shapes.add_picture(str(OUT / "yearly_stacked_bars.png"), Inches(6.9), Inches(1.3), width=Inches(6.0))
bullets(s, 0.6, 5.15, 12.1, 1.7, [
    "Left (exact evolution, stacked): the three shares always sum to 100% — C's initial lead is taken over by B.",
    "Right (Monte Carlo run): the exact % of each brand printed inside the bars for selected years — year 50: A 30.4%, B 51.2%, C 18.4%.",
], size=15, spacing=6)
footer(s, 9)
notes(s, "نمودار سمت چپ ترکیب کل بازار را در هر سال نشان می‌دهد؛ سه سهم همیشه جمعشان صد درصد است. نمودار سمت راست درصد دقیق هر برند را برای چند سال منتخب داخل خود میله‌ها نشان می‌دهد؛ مثلاً در سال ۵۰: A برابر ۳۰٫۴، B برابر ۵۱٫۲ و C برابر ۱۸٫۴ درصد.")

# ---------------------------------------------------------------- 10 MC convergence
s = slide(); header(s, "9  ·  Result: Monte Carlo convergence")
s.shapes.add_picture(str(OUT / "monte_carlo_convergence.png"), Inches(0.5), Inches(1.3), width=Inches(6.2))
s.shapes.add_picture(str(OUT / "monte_carlo_distribution.png"), Inches(6.9), Inches(1.55), width=Inches(6.0))
bullets(s, 0.6, 5.15, 12.1, 1.7, [
    "Left: the running mean of the final share stabilises as the number of runs grows — the Monte Carlo estimate converges.",
    "Right: distribution of final shares over 1,000 runs — centred on the steady state (black dashed line).",
], size=15, spacing=6)
footer(s, 10)
notes(s, "نمودار سمت چپ نشان می‌دهد با زیاد شدن تعداد اجراهای مونت‌کارلو، میانگین تجمعی سهم نهایی هر برند پایدار می‌شود و روی مقدار وضعیت پایدار قفل می‌کند. نمودار سمت راست توزیع سهم نهایی در هزار اجراست که دور مقدار نظری متمرکز شده است.")

# ---------------------------------------------------------------- 11 results table
s = slide(); header(s, "10  ·  Results: simulation vs. theory")
table(s, 0.6, 1.6, 12.1, [
    ["Brand", "Monte Carlo mean (%)", "Std. dev. (%)", "Steady state (%)", "Absolute error (pp)"],
    ["A", "29.99", "1.44", "30", "0.01"],
    ["B", "49.99", "1.56", "50", "0.01"],
    ["C", "20.02", "1.24", "20", "0.02"],
], col_w=[2.0, 3.2, 2.3, 2.6, 2.0], size=17)
bullets(s, 0.6, 4.1, 12.1, 2.6, [
    "After 1,000 independent runs, the simulated shares match the theoretical steady state to within 0.02 percentage points.",
    "Exact evolution πₜ₊₁ = πₜP gives the same limit: (0.30, 0.50, 0.20) at year 50.",
    "B starts second (30%) and ends first (50%); C starts first (50%) and ends last (20%).",
], size=17, spacing=10)
footer(s, 11)
notes(s, "جمع‌بندی عددی: میانگین هزار اجرای مونت‌کارلو برای A برابر ۲۹٫۹۹، برای B برابر ۴۹٫۹۹ و برای C برابر ۲۰٫۰۲ درصد شد؛ یعنی خطا نسبت به وضعیت پایدار نظری حداکثر ۰٫۰۲ واحد درصد است. شبیه‌سازی تصادفی دقیقاً همان نتیجه‌ی محاسبه‌ی ریاضی را تأیید می‌کند.")

# ---------------------------------------------------------------- 12 conclusion
s = slide(); header(s, "11  ·  Conclusion")
bullets(s, 0.6, 1.6, 12.1, 3.6, [
    "An agent-based Monte Carlo simulation of the Markov chain reproduces the theoretical steady state (30% / 50% / 20%).",
    "The starting distribution changes the path, not the destination — the limit is fixed by P alone.",
    "Monte Carlo averaging over many runs is what makes a stochastic simulation trustworthy.",
    "Implemented in Python (NumPy / Pandas / Matplotlib); all code, data and charts are in the GitHub repository below.",
], size=18, spacing=14)
box(s, 0.6, 5.35, 12.1, 1.0, fill=LIGHT, line=TEAL)
txt(s, 0.9, 5.55, 11.6, 0.7, "Code & results:  github.com/FatemehHosseini2024/phone-brand-loyalty-markov-monte-carlo", size=16, bold=True, color=NAVY)
txt(s, 0.6, 6.55, 12.1, 0.5, "Thank you — questions are welcome.", size=17, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
footer(s, 12)
notes(s, "نتیجه‌گیری: شبیه‌سازی عاملی با مونت‌کارلو دقیقاً وضعیت پایدار نظری را بازتولید کرد. توزیع شروع فقط مسیر رسیدن را عوض می‌کند نه مقصد را؛ مقصد را فقط ماتریس انتقال تعیین می‌کند. همه‌ی کدها و خروجی‌ها در ریپوی گیت‌هاب هست. ممنون از توجهتان، در خدمتم اگر سؤالی هست.")

prs.save(PPTX_PATH)
print("saved", PPTX_PATH, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))
