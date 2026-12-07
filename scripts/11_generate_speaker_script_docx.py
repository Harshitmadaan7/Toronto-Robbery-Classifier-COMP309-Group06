# -*- coding: utf-8 -*-
"""
SECTION 10C: GENERATE PRESENTATION SPEAKER SCRIPT (.docx)

Creates a clean, slide-by-slide speaker script in:
deliverables/COMP309_Group06_Presentation_Script.docx
organized strictly by Slide 1–12 with no member assignments.
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "deliverables")
os.makedirs(OUT_DIR, exist_ok=True)
DOCX_PATH = os.path.join(OUT_DIR, "COMP309_Group06_Presentation_Script.docx")

NAVY_HEX = "0F172A"
BLUE_HEX = "1D4ED8"
CALLOUT_HEX = "F8FAFC"
BORDER_HEX = "CBD5E1"
GREEN_HEX = "F0FDF4"

NAVY_RGB = RGBColor(15, 23, 42)
BLUE_RGB = RGBColor(29, 78, 216)
SLATE_RGB = RGBColor(71, 85, 105)
DARK_RGB = RGBColor(15, 23, 42)
GREEN_RGB = RGBColor(21, 128, 61)

SLIDES = [
    (
        "Slide 1 — Title Slide (~10 sec)",
        "Hi everyone, we are Group 06. For our COMP309 project, we built a robbery offence classifier and live prediction web app using Toronto Police Service Open Data."
    ),
    (
        "Slide 2 — Project Goal & Headline Results (~25 sec)",
        "We analyzed 32,797 unique robbery incidents across 9 consolidated crime types. Our model helps police plan targeted patrols and lets the public check local robbery risks by time and location. Instead of giving just one rigid label, our app shows the Top-3 most likely offences, achieving 0.80 ROC-AUC and 80.5% Top-3 accuracy on unseen test data."
    ),
    (
        "Slide 3 — Understanding & Cleaning the Data (~25 sec)",
        "The raw dataset has 41,542 rows, which we deduplicated to 32,797 unique police events. Missing data was very small—only 104 cells and zero date errors—and we repaired 897 events with (0, 0) coordinates using the city median while keeping a flag for unlisted areas. Importantly, Toronto Police snaps locations to street intersections and removes weapon and suspect details for privacy."
    ),
    (
        "Slide 4 — When Do Robberies Happen? (~25 sec)",
        "Yearly robberies peaked in 2017 at 3,214, dropped during COVID in 2021 to 1,802, and rebounded to 2,518 in 2024. Weekly activity peaks on Fridays and Saturdays, and hourly incidents surge in the afternoon before peaking between 8 PM and 9 PM."
    ),
    (
        "Slide 5 — Where Do Robberies Happen? (~20 sec)",
        "Spatially, just the top 10 neighbourhoods account for 22% of all specified robberies, led by Moss Park with 1,167 cases and Downtown Yonge East with 1,013. Division D51 records the highest volume at 3,505 occurrences."
    ),
    (
        "Slide 6 — Balancing Offence Classes (Professor Feedback) (~30 sec)",
        "Following professor feedback to check offence counts and balance them: Robbery - Mugging was highest at 8,356 cases (25.5%), while Steal Firearm had only 2—a 4,178-to-1 imbalance. We merged the 5 rare classes under 500 cases into Other to form 9 clear classes, split 80/20 first, and applied SMOTE only on the training set so every class had 6,685 examples while keeping the 6,560 test cases untouched."
    ),
    (
        "Slide 7 — Selecting Fair, Meaningful Predictors (~25 sec)",
        "We kept 23 leak-free features covering time of occurrence, premises, venue type, neighbourhood, police division, and coordinates. We strictly dropped police offence codes because they directly leak the target answer, along with IDs and post-report timestamps. Bank and commercial venues, coordinates, and occurrence time ranked as the strongest predictors."
    ),
    (
        "Slide 8 — Comparing Models & Choosing the Winner (~25 sec)",
        "We trained Logistic Regression, Decision Trees, Random Forest, Extra Trees, and HistGradientBoosting with and without balancing. Unbalanced Logistic Regression scored 0% on Purse Snatch by ignoring small classes. Balancing restored minority recall, tuning improved every balanced model, and HistGradientBoosting with SMOTE and tuning won with 0.399 Macro F1 and 0.803 ROC-AUC."
    ),
    (
        "Slide 9 — Where the Model Excels vs. Overlaps (~25 sec)",
        "Looking at the confusion matrix and ROC curves, venue-distinct crimes separate very cleanly: Financial Institute reaches 92% recall (0.99 AUC) and Business reaches 87% recall (0.95 AUC). Meanwhile, street crimes like Purse Snatch and Swarming frequently overlap with Mugging."
    ),
    (
        "Slide 10 — Challenges & Why Top-1 Accuracy Is 43% (~35 sec)",
        "Why is Top-1 accuracy 43% while Top-3 is 80.5%? Five data facts explain it: first, TPS Open Data omits weapon type, suspect count, and stolen-item details. Second, 51% of robberies happen Outdoors where 6 classes share identical streets—our Commercial slice hits 55.3% accuracy versus 37.8% Outdoors. Third, 2,648 events originally had multiple offence tags. Fourth, across 9 classes, random chance is 11% and majority guess is 25.5%, so 43% is nearly 4 times random. Fifth, SMOTE trades raw Mugging accuracy for fair rare-class recall."
    ),
    (
        "Slide 11 — Live Web App & API Deployment (~25 sec)",
        "We serialized the tuned model with pickle and deployed it through a Flask REST API and interactive web dashboard. Users enter occurrence time and place, or load unseen test rows, and get Top-3 offence probabilities plus copyable JSON for Postman. Batch testing 200 unseen cases confirmed 43.5% Top-1 and 80.5% Top-3 accuracy."
    ),
    (
        "Slide 12 — Live Demo Transition (~10 sec)",
        "Now let's switch to our live Flask web app and Postman to demo an unseen bank or business case, an overlapping street case, and a custom prediction."
    ),
]


def set_cell_shading(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=90, bottom=90, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_slide_card(doc, heading, script_text, bg_hex=CALLOUT_HEX, accent_hex=BLUE_HEX, title_rgb=NAVY_RGB):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    row = tbl.rows[0]
    row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    cell = tbl.cell(0, 0)
    cell.width = Inches(6.8)
    set_cell_shading(cell, bg_hex)
    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)

    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="20" w:space="0" w:color="{accent_hex}"/>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'</w:tcBorders>'
    ))

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_after = Pt(4)
    r0 = p0.add_run(heading)
    r0.font.name = "Calibri"
    r0.font.size = Pt(11.5)
    r0.font.bold = True
    r0.font.color.rgb = title_rgb

    p1 = cell.add_paragraph()
    p1.paragraph_format.space_after = Pt(0)
    p1.paragraph_format.line_spacing = 1.18
    r1 = p1.add_run(script_text)
    r1.font.name = "Calibri"
    r1.font.size = Pt(10.5)
    r1.font.color.rgb = DARK_RGB

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def build_script_doc():
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(0.75)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(2)
    rt = p_title.add_run("COMP309 Group 06 — Presentation Speaker Script")
    rt.font.name = "Calibri"
    rt.font.size = Pt(20)
    rt.font.bold = True
    rt.font.color.rgb = NAVY_RGB

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(12)
    rs = p_sub.add_run(
        "Toronto Robbery Offence Prediction & Risk Web App · ~5 Minutes Total (Slides 1–12) + Live Demo"
    )
    rs.font.name = "Calibri"
    rs.font.size = Pt(11)
    rs.font.color.rgb = SLATE_RGB

    for heading, script_text in SLIDES:
        add_slide_card(doc, heading, script_text)

    # Live Demo Cue
    demo_steps = (
        "1. Open http://127.0.0.1:5000 -> select 'Robbery - Financial Institute' (or 'Robbery - Business') -> click 'Load & Predict' to show a high-confidence Exact Match.\n"
        "2. Click 'Load Random Unseen Test Case' -> point out the Top-3 Likelihood cards and Actual Offence comparison.\n"
        "3. Click 'Copy JSON' -> paste into Postman (POST http://127.0.0.1:5000/predict) -> click Send to show live JSON API output."
    )
    add_slide_card(
        doc,
        "Live Demo Cue (~60–90 sec after Slide 12)",
        demo_steps,
        bg_hex=GREEN_HEX,
        accent_hex="15803D",
        title_rgb=GREEN_RGB,
    )

    doc.save(DOCX_PATH)
    print(f"Speaker script saved successfully: {DOCX_PATH}")


if __name__ == "__main__":
    build_script_doc()
