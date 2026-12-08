# -*- coding: utf-8 -*-
"""
SECTION 10B: GENERATE FORMATTED MICROSOFT WORD REPORT (.docx)

Builds a comprehensive, formatted academic/technical report in:
deliverables/COMP309_Group06_Toronto_Robbery_Report.docx
covering all COMP309 required sections, embedded high-res charts,
styled tables, assumptions & constraints, challenges, and accuracy analysis.
"""

import os
import csv
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
TBL_DIR = os.path.join(BASE_DIR, "outputs", "tables")
OUT_DIR = os.path.join(BASE_DIR, "deliverables")
os.makedirs(OUT_DIR, exist_ok=True)

DOCX_PATH = os.path.join(OUT_DIR, "COMP309_Group06_Toronto_Robbery_Report.docx")

NAVY_HEX = "0F172A"
BLUE_HEX = "1D4ED8"
ALT_ROW_HEX = "F1F5F9"
CALLOUT_HEX = "EFF6FF"
WARN_HEX = "FFFBEB"
GREEN_HEX = "F0FDF4"
BORDER_HEX = "CBD5E1"

NAVY_RGB = RGBColor(15, 23, 42)
BLUE_RGB = RGBColor(29, 78, 216)
SLATE_RGB = RGBColor(71, 85, 105)
DARK_RGB = RGBColor(15, 23, 42)
WHITE_RGB = RGBColor(255, 255, 255)
GREEN_RGB = RGBColor(21, 128, 61)
AMBER_RGB = RGBColor(180, 83, 9)


def set_cell_shading(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_bottom_border(paragraph, color_hex=BLUE_HEX, sz="12"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color_hex}"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = NAVY_RGB
    add_bottom_border(p, BLUE_HEX, "10")
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(12.5)
    run.font.bold = True
    run.font.color.rgb = BLUE_RGB
    return p


def add_body(doc, text, bold_prefix=None, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.font.name = "Calibri"
        r0.font.size = Pt(10.5)
        r0.font.bold = True
        r0.font.color.rgb = DARK_RGB
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = DARK_RGB
    return p


def add_bullet(doc, lead, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.12
    if lead:
        r0 = p.add_run(f"{lead}: ")
        r0.font.name = "Calibri"
        r0.font.size = Pt(10.5)
        r0.font.bold = True
        r0.font.color.rgb = DARK_RGB
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = DARK_RGB
    return p


def add_callout(doc, title, bullets, bg_hex=CALLOUT_HEX, title_rgb=BLUE_RGB):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.7)
    set_cell_shading(cell, bg_hex)
    set_cell_margins(cell, top=120, bottom=120, left=160, right=160)

    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{BLUE_HEX if bg_hex == CALLOUT_HEX else "B45309" if bg_hex == WARN_HEX else "15803D"}"/>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_after = Pt(4)
    r0 = p0.add_run(title)
    r0.font.name = "Calibri"
    r0.font.size = Pt(11)
    r0.font.bold = True
    r0.font.color.rgb = title_rgb

    for item in bullets:
        p = cell.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        if isinstance(item, tuple):
            r1 = p.add_run(f"• {item[0]}: ")
            r1.font.name = "Calibri"
            r1.font.size = Pt(10)
            r1.font.bold = True
            r1.font.color.rgb = DARK_RGB
            r2 = p.add_run(item[1])
            r2.font.name = "Calibri"
            r2.font.size = Pt(10)
            r2.font.color.rgb = DARK_RGB
        else:
            r1 = p.add_run(f"• {item}")
            r1.font.name = "Calibri"
            r1.font.size = Pt(10)
            r1.font.color.rgb = DARK_RGB

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def add_styled_table(doc, headers, rows, col_widths=None, highlight_first=False):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

    # Header
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for idx, h in enumerate(headers):
        cell = hdr_row.cells[idx]
        if col_widths:
            cell.width = Inches(col_widths[idx])
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = WHITE_RGB

    for r_idx, row_vals in enumerate(rows, start=1):
        row = tbl.rows[r_idx]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = GREEN_HEX if (highlight_first and r_idx == 1) else (ALT_ROW_HEX if r_idx % 2 == 0 else None)
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            if col_widths:
                cell.width = Inches(col_widths[c_idx])
            if bg:
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(9.2)
            r.font.bold = (highlight_first and r_idx == 1) or (c_idx == 0)
            r.font.color.rgb = GREEN_RGB if (highlight_first and r_idx == 1 and c_idx == 0) else DARK_RGB

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)
    return tbl


def add_figure(doc, filename, caption, width_in=6.3):
    path = os.path.join(FIG_DIR, filename)
    with Image.open(path) as im:
        iw, ih = im.size
    height_in = width_in * (ih / iw)
    if height_in > 4.4:
        height_in = 4.4
        width_in = height_in * (iw / ih)

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(path, width=Inches(width_in), height=Inches(height_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    rc = p_cap.add_run(caption)
    rc.font.name = "Calibri"
    rc.font.size = Pt(9.2)
    rc.font.italic = True
    rc.font.color.rgb = SLATE_RGB


def load_csv_rows(filename):
    with open(os.path.join(TBL_DIR, filename), "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        return header, list(reader)


def build_report():
    doc = Document()

    # Page margins
    for sec in doc.sections:
        sec.top_margin = Inches(0.8)
        sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)
        sec.different_first_page_header_footer = True

        hdr = sec.header.paragraphs[0]
        hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hdr.add_run("COMP309 Group 06 · Toronto Robbery Offence Classifier Report")
        hr.font.name = "Calibri"
        hr.font.size = Pt(8.5)
        hr.font.color.rgb = SLATE_RGB

        ftr = sec.footer.paragraphs[0]
        ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fr = ftr.add_run("Toronto Police Service Open Data · Supervised Classification & Flask API")
        fr.font.name = "Calibri"
        fr.font.size = Pt(8.5)
        fr.font.color.rgb = SLATE_RGB

    # ------------------------------------------------------------
    # COVER PAGE
    # ------------------------------------------------------------
    p_kicker = doc.add_paragraph()
    p_kicker.paragraph_format.space_before = Pt(48)
    rk = p_kicker.add_run("COMP309 · MACHINE LEARNING & PREDICTIVE ANALYTICS · GROUP PROJECT 2")
    rk.font.name = "Calibri"
    rk.font.size = Pt(11)
    rk.font.bold = True
    rk.font.color.rgb = BLUE_RGB

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(10)
    p_title.paragraph_format.space_after = Pt(10)
    rt = p_title.add_run("Toronto Police Robbery Offence\nClassification & Risk Prediction API")
    rt.font.name = "Calibri"
    rt.font.size = Pt(28)
    rt.font.bold = True
    rt.font.color.rgb = NAVY_RGB

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(24)
    rs = p_sub.add_run(
        "Technical Project Report: Exploratory Data Analysis, Class Imbalance Mitigation (SMOTE), "
        "Feature Selection, Model Optimization, Error & Accuracy Analysis, and Flask Deployment"
    )
    rs.font.name = "Calibri"
    rs.font.size = Pt(13)
    rs.font.color.rgb = SLATE_RGB

    add_styled_table(
        doc,
        ["Project Attribute", "Details"],
        [
            ["Team", "Group 06 (5 Students) — COMP309"],
            ["Dataset", "Toronto Police Service (TPS) Robbery Open Data (Robbery_Open_Data.csv)"],
            ["Documentation", "TPS Public Safety Data Portal: Open Data Documentation (Nov 2026)"],
            ["Dataset Scale", "41,542 Raw Records -> 32,797 Unique Occurrences (2014–Sept 2026 dominant)"],
            ["Target Variable", "OFFENCE (Consolidated into 9 Classes; Rare < 500 Merged into Robbery - Other)"],
            ["Balancing Strategy", "Train-Only SMOTE (k=5) -> 6,685 Samples/Class (60,165 Balanced Training Rows)"],
            ["Selected Best Model", "HistGradientBoosting (SMOTE - Tuned) | Serialized via pickle"],
            ["Key Test Performance", "Macro ROC-AUC: 0.8026 | Macro F1: 0.3989 | Top-1 Acc: 43.03% | Top-3 API Acc: 80.50%"],
            ["Source Repository", "https://github.com/Harshitmadaan7/Toronto-Robbery-Classifier-COMP309-Group06"],
        ],
        col_widths=[2.0, 4.7],
    )

    doc.add_page_break()

    # ------------------------------------------------------------
    # 1. EXECUTIVE SUMMARY
    # ------------------------------------------------------------
    add_h1(doc, "1. Executive Summary")
    add_body(
        doc,
        "Urban robbery incidents vary widely across time of day, premises type, and city neighbourhoods—from commercial "
        "and financial institution robberies to residential home invasions and street-level muggings. Assisting both the "
        "Toronto Police Service (TPS) with targeted patrol planning and the general public with situational crime-risk "
        "awareness requires transforming raw historical police logs into an accurate, transparent predictive service."
    )
    add_body(
        doc,
        "Group 06 analyzed 41,542 official TPS robbery records (32,797 deduplicated occurrences) and built a complete, "
        "leak-free supervised machine learning pipeline deployed through a Flask REST API and interactive web application. "
        "In direct response to professor feedback highlighting severe class imbalance across offence types, we audited "
        "all 14 raw OFFENCE categories (identifying Robbery - Mugging as highest at 8,356 occurrences vs. Robbery To Steal "
        "Firearm at 2 occurrences), consolidated 5 ultra-rare classes (<500 occurrences) into Robbery - Other, and balanced "
        "the training split exclusively via SMOTE."
    )
    add_callout(
        doc,
        "Key Results & Production Recommendation",
        [
            ("Winning Model", "HistGradientBoosting (SMOTE - Tuned) selected across 17 tested configurations and 5-fold stratified CV."),
            ("Headline Metrics (Untouched 6,560-Row Test Set)", "Macro OvR ROC-AUC = 0.8026, Macro F1 = 0.3989 (95% CI: [0.3863, 0.4108]), Weighted F1 = 0.3967, Top-1 Accuracy = 43.03% (vs 25.47% majority baseline / 11.11% random chance)."),
            ("Operational Top-3 Risk Output", "When scoring 200 unseen test occurrences via the Flask /predict-batch API, the true offence appeared inside the Top-3 ranked risks 80.50% of the time (161/200)."),
            ("Accuracy Ceiling Finding", "Open-data privacy rules omit weapon, suspect count, and property details, causing overlap among street ('Outside') offences (37.78% slice accuracy) while location-distinct crimes achieve 0.88–0.99 ROC-AUC."),
        ],
        bg_hex=GREEN_HEX,
        title_rgb=GREEN_RGB,
    )

    # ------------------------------------------------------------
    # 2. OVERVIEW OF SOLUTION
    # ------------------------------------------------------------
    add_h1(doc, "2. Overview of Solution & Architecture")
    add_body(
        doc,
        "The project is structured into reproducible numbered Python modules from profiling through API testing:"
    )
    add_bullet(doc, "Stage 1 — EDA & Data Preparation (scripts 01–04)", "Profiles schema/cardinality, validates dates and missing/zero coordinates, creates record-level and occurrence-level CSVs, and produces temporal and geographic charts.")
    add_bullet(doc, "Stage 2 — Data Modelling & Balancing (script 05)", "Audits OFFENCE counts, merges <500 classes, strips leakage/post-event columns, engineers 23 clean features, splits 80/20 stratified before fitting transformers, ranks 255 encoded features, and applies SMOTE/RandomOverSampler to training data only.")
    add_bullet(doc, "Stage 3 — Model Building & Hyperparameter Tuning (scripts 06, 06b)", "Trains 13 baseline/balanced models across 5 algorithm families, validates with 5-fold stratified CV inside ImbPipeline, optimizes hyperparameters via RandomizedSearchCV / validation-split search, and serializes the winner with pickle.")
    add_bullet(doc, "Stage 4 — Scoring & Diagnostics (script 07)", "Generates classification reports, confusion matrices, OvR ROC curves, 500-resample bootstrap confidence intervals, and slice error analysis.")
    add_bullet(doc, "Stage 5 — Deployment & Client Testing (app.py, templates/, static/, script 08, postman/)", "Deploys the pickled pipeline as a Flask REST API with an accessible Jinja2 web client, Postman collection, and unseen test-data verification script.")

    # ------------------------------------------------------------
    # 3. DATA EXPLORATION & FINDINGS
    # ------------------------------------------------------------
    add_h1(doc, "3. Data Exploration and Findings")
    add_h2(doc, "3.1 Dataset Quality & Occurrence-Level Deduplication")
    add_body(
        doc,
        "The raw Robbery_Open_Data.csv dataset contains 41,542 records across 31 columns (13 numerical, 18 string/categorical) "
        "with zero exact duplicate rows. Because TPS logs one row per victim/offence combination, 8,745 records share an "
        "EVENT_UNIQUE_ID with another row, yielding 32,797 distinct robbery occurrences. Missingness is minimal (104 missing cells "
        "overall: 92 in LOCATION_TYPE and 2 rows missing OCC_* date parts/PREMISES_TYPE), with 0 invalid dates. However, "
        "1,123 records (897 occurrences) carry sentinel (0, 0) coordinates and 1,170 records (939 occurrences) are marked 'NSA' "
        "(Not Specified Area) due to out-of-city or privacy-protected locations."
    )

    add_h2(doc, "3.2 Temporal & Geographic Insights")
    add_body(
        doc,
        "Exploratory analysis on occurrences from 2014 onward revealed pronounced temporal and spatial clustering:"
    )
    add_bullet(doc, "Annual Volume", "Occurrences peaked in 2017 (3,214), dropped during COVID-19 restrictions to 1,802 in 2021, and climbed back to 2,518 in 2024 (2,011 in 2025; 1,447 through Sept 30, 2026).")
    add_bullet(doc, "Seasonality, Day & Hour", "Monthly averages peak in October (234.25) and November (231.50). Fridays (5,077) and Saturdays (4,810) record the highest weekday activity, while hourly occurrences surge after 15:00 (2,086) and peak at 20:00 (2,253) and 21:00 (2,226).")
    add_bullet(doc, "Geographic Concentration", "The top 10 neighbourhoods account for 22.14% of specified-area occurrences, led by Moss Park (1,167), Downtown Yonge East (1,013), and West Humber-Clairville (746). Division D51 leads all TPS divisions (3,505).")

    add_figure(doc, "01_annual_robbery_trend.png", "Figure 1: Annual Robbery Occurrences in Toronto (2014–2026 YTD).")
    add_body(
        doc,
        "To verify why 2017 peaked (3,214) and 2021 dropped (1,802), we cross-tabulated Year x Month and Year x Offence "
        "(Figure 2). Monthly occurrences remained normal through March 2020 (274) before plunging 40% in April 2020 (165) "
        "and hitting a 12-year monthly low of 96 in February 2021 during Ontario stay-at-home orders. Offence-level tracking "
        "confirms that street/pedestrian crimes collapsed from 2017 to 2021 (Outside premises: 1,772 -> 835, -52.9%; "
        "Mugging: 1,012 -> 413, -59.2%; Swarming: 306 -> 64, -79.1%; Financial Institute: 122 -> 40, -67.2%; Taxi: 41 -> 7, "
        "-82.9%), whereas essential Business robberies barely declined (405 -> 380, -6.2%) and Vehicle Jacking surged +80.0% (50 -> 90)."
    )
    add_figure(doc, "16_2017_vs_2021_temporal_offence_heatmaps.png", "Figure 2: Year x Month & Year x Offence Heatmaps Proving the 2017 Peak and 2020–2021 COVID Lockdown Drop.")
    add_figure(doc, "04_hourly_robbery_pattern.png", "Figure 3: Robbery Occurrences by Hour of Day (24-Hour Clock).")
    add_figure(doc, "06_top_10_neighbourhoods.png", "Figure 4: Top 10 Toronto Neighbourhoods by Unique Robbery Occurrences.")

    add_h2(doc, "3.3 Offence Imbalance Audit (Addressing Professor Feedback)")
    add_body(
        doc,
        "Following professor feedback to verify the highest occurrence per offence and balance the target classes, "
        "05_data_modelling.py audited all 14 OFFENCE categories. Robbery - Mugging has the highest count at 8,356 occurrences "
        "(25.48%; 10,013 record-level rows), while Robbery To Steal Firearm has only 2 occurrences (0.01%), creating an "
        "extreme 4,178.0:1 imbalance ratio. Merging the 5 rare classes below 500 occurrences into Robbery - Other produced "
        "9 stable classes with an 8.97:1 imbalance ratio prior to training-set balancing."
    )

    _, audit_rows = load_csv_rows("offence_occurrence_audit.csv")
    add_styled_table(
        doc,
        ["Offence Class", "Record Count", "Occurrence Count", "Unique Events", "Share (%)", "< 500 Merged?"],
        audit_rows,
        col_widths=[2.2, 0.85, 1.0, 0.95, 0.75, 0.95],
    )
    add_figure(doc, "08_offence_class_imbalance_before_after.png", "Figure 5: Offence Distribution — Raw 14 Classes vs. 9 Consolidated Classes vs. SMOTE-Balanced Training Set.")

    # ------------------------------------------------------------
    # 4. FEATURE SELECTION
    # ------------------------------------------------------------
    add_h1(doc, "4. Feature Selection")
    add_body(
        doc,
        "Strict domain screening was applied to prevent target leakage and post-event leakage before model training:"
    )
    add_styled_table(
        doc,
        ["Feature Category", "Columns", "Action", "Justification"],
        [
            ["Target Variable", "OFFENCE", "Target (y)", "Consolidated into 9 classes (merged < 500 into Robbery - Other)."],
            ["Kept Temporal (6)", "OCC_YEAR, OCC_MONTH, OCC_DAY, OCC_DOY, OCC_DOW, OCC_HOUR", "Kept", "Known at occurrence time; captures trend, seasonality, and diurnal patterns."],
            ["Kept Spatial (6)", "DIVISION, PREMISES_TYPE, LOCATION_TYPE, NEIGHBOURHOOD_158, LAT_WGS84, LONG_WGS84", "Kept", "Captures physical venue type and Toronto geography."],
            ["Engineered (11)", "HOUR_SIN/COS, MONTH_SIN/COS, DOY_SIN/COS, IS_WEEKEND, TIME_OF_DAY, IS_ZERO_COORDS, IS_NSA_HOOD, IS_MISSING_LOC_TYPE", "Engineered", "Preserves cyclical midnight/year boundaries and sentinel missingness signals."],
            ["Target Leakage (2)", "UCR_CODE, UCR_EXT", "Dropped", "UCR_EXT deterministically encodes OFFENCE 1-to-1 (would cause 100% leakage)."],
            ["Post-Event (7)", "REPORT_DATE, REPORT_YEAR/MONTH/DAY/DOY/DOW/HOUR", "Dropped", "Only recorded after police reporting, unavailable at occurrence prediction time."],
            ["IDs & Redundant (8)", "OBJECTID, EVENT_UNIQUE_ID, CSI_CATEGORY, x, y, HOOD_158, HOOD_140, NEIGHBOURHOOD_140", "Dropped", "Identifiers, constant value ('Robbery'), Mercator duplicates, and deprecated 140 map."],
        ],
        col_widths=[1.35, 2.25, 0.85, 2.25],
    )
    add_body(
        doc,
        "After One-Hot Encoding on the training split (expanding 23 input features into 255 columns, including 159 neighbourhoods "
        "and 32 location categories with min_frequency=15), we computed Mutual Information and ExtraTrees importance strictly on "
        "X_train_proc. SelectFromModel(threshold='median') selected 128 features. Top predictors were Bank/Financial Institution "
        "Location (0.0591), OCC_YEAR (0.0402), Commercial Premises (0.0354, MI=0.2112), LAT_WGS84/LONG_WGS84 (0.0317/0.0309), "
        "cyclical DOY/HOUR encodings (0.0263–0.0310), and Outside Premises (0.0238, MI=0.1776). While Random Forest was tested "
        "with the 128-feature subset (Macro F1 = 0.3711), HistGradientBoosting achieved higher accuracy using all 255 columns (0.3989) "
        "because tree boosting naturally ignores low-signal sparse indicators."
    )
    add_figure(doc, "09_feature_selection_importance.png", "Figure 6: Top 20 Features Ranked by ExtraTrees Importance on the Training Split.")

    # ------------------------------------------------------------
    # 5. DATA MODELLING, ASSUMPTIONS & CONSTRAINTS
    # ------------------------------------------------------------
    add_h1(doc, "5. Data Modelling, Assumptions and Constraints")
    add_h2(doc, "5.1 Data Cleaning & Leakage-Free Pipeline Ordering")
    add_bullet(doc, "Whitespace & Missing Value Repair", "Stripped trailing spaces in OCC_DOW/OCC_MONTH, recovered 2 rows missing OCC_* parts from OCC_DATE, and imputed 66 missing LOCATION_TYPE values explicitly as 'Unknown' while retaining IS_MISSING_LOC_TYPE.")
    add_bullet(doc, "Sentinel (0, 0) Coordinate Repair", "Replaced 897 occurrence rows with (0, 0) coordinates by NaN before applying median imputation and StandardScaler—preventing artificial zero values from distorting Toronto coordinate scaling while preserving IS_ZERO_COORDS.")
    add_bullet(doc, "Strict Featurization Ordering", "Split into 80% Train (26,237 rows) and 20% Test (6,560 rows) via stratified sampling BEFORE fitting any imputer, encoder, scaler, selector, or resampler.")
    add_bullet(doc, "Training-Only Balancing (SMOTE & ROS)", "Applied SMOTE (k_neighbors=5) and RandomOverSampler exclusively to X_train_proc, scaling all 9 classes equally to 6,685 rows each (60,165 balanced training samples) while leaving X_test_proc untouched.")

    add_callout(
        doc,
        "Explicit Project Assumptions & Constraints",
        [
            ("Single-Label Occurrence Assumption", "Multi-offence incidents (2,648 EVENT_UNIQUE_IDs) were deduplicated to one primary OFFENCE so the problem remains standard multi-class classification."),
            ("Privacy & Spatial Offset Constraint", "Per TPS documentation, coordinates are offset to the nearest road intersection, and out-of-boundary/restricted events are masked as 'NSA' / (0, 0)."),
            ("Missing Incident-Detail Constraint", "Open data omits weapon presence, suspect count, stolen-property category, and case narratives—limiting fine-grained separation of street-level offences."),
            ("Rare-Class Consolidation (< 500)", "Classes below 500 occurrences (0.01%–0.99% each) lack sufficient support for 5-fold stratified CV and SMOTE generalization, so merging them into Robbery - Other stabilizes training."),
        ],
        bg_hex=WARN_HEX,
        title_rgb=AMBER_RGB,
    )

    # ------------------------------------------------------------
    # 6. MODEL BUILDING & TUNING
    # ------------------------------------------------------------
    add_h1(doc, "6. Model Building & Hyperparameter Optimization")
    add_body(
        doc,
        "We trained 13 initial configurations across Logistic Regression and Decision Trees (course minimums), Random Forest, "
        "Extra Trees, HistGradientBoosting, and a DummyClassifier baseline across unbalanced, class-weighted, SMOTE, and "
        "RandomOverSampler setups, followed by leak-free 5-fold stratified cross-validation inside ImbPipeline. We then ran "
        "hyperparameter optimization (06b_hyperparameter_tuning.py) using 3-fold RandomizedSearchCV for Logistic Regression, "
        "Decision Tree, and Random Forest, and a stratified 80/20 internal train/validation search for HistGradientBoosting."
    )

    _, bva_rows = load_csv_rows("tuning_before_vs_after.csv")
    bva_display = [[r[0], r[3], r[4], r[5], r[6], r[7], r[8], r[9]] for r in bva_rows]
    add_styled_table(
        doc,
        ["Algorithm (SMOTE)", "Before F1", "After F1", "Gain", "Before BalAcc", "After BalAcc", "Before AUC", "After AUC"],
        bva_display,
        col_widths=[1.45, 0.72, 0.72, 0.72, 0.85, 0.85, 0.7, 0.69],
    )
    add_figure(doc, "15_hyperparameter_tuning_comparison.png", "Figure 7: Impact of Leak-Free Hyperparameter Optimization Across All Four SMOTE Algorithms.")

    add_body(
        doc,
        "All four SMOTE models improved on the untouched test set after tuning. HistGradientBoosting (SMOTE - Tuned) with "
        "learning_rate=0.05, max_leaf_nodes=80, min_samples_leaf=40, l2_regularization=5.0, max_iter=120, and early_stopping=True "
        "achieved the top overall Macro F1 (0.3989), Weighted F1 (0.3967), and Macro OvR ROC-AUC (0.8026)."
    )

    # ------------------------------------------------------------
    # 7. MODEL SCORING, EVALUATION & CHALLENGES / ACCURACY ANALYSIS
    # ------------------------------------------------------------
    add_h1(doc, "7. Model Scoring, Evaluation & Reasons for Accuracy")
    add_h2(doc, "7.1 Overall Model Comparison & Balancing Impact")
    _, mc_rows = load_csv_rows("model_comparison_scores.csv")
    top_mc_rows = [[r[0], r[2], r[8], r[9], r[12], r[13], r[14]] for r in mc_rows[:10]] + [
        [mc_rows[-1][0], mc_rows[-1][2], mc_rows[-1][8], mc_rows[-1][9], mc_rows[-1][12], mc_rows[-1][13], mc_rows[-1][14]]
    ]
    add_styled_table(
        doc,
        ["Model", "Balancing", "Accuracy", "Bal. Acc", "Macro F1", "Weighted F1", "Macro AUC"],
        top_mc_rows,
        col_widths=[2.35, 0.95, 0.68, 0.68, 0.68, 0.72, 0.64],
        highlight_first=True,
    )
    add_figure(doc, "10_model_comparison_scores.png", "Figure 8: Test-Set Performance Comparison Across Baseline, Balanced, and Tuned Models.")
    add_figure(doc, "14_per_class_f1_unbalanced_vs_balanced.png", "Figure 9: Per-Class F1-Score — How Balancing Restores Minority Offence Recall (e.g., Purse Snatch).")

    add_h2(doc, "7.2 Confusion Matrices, ROC Curves & Per-Class Diagnostics")
    add_figure(doc, "12_best_model_confusion_matrix_detailed.png", "Figure 10: Confusion Matrix of HistGradientBoosting (SMOTE - Tuned) — Raw Counts & Recall %.")
    add_figure(doc, "13_roc_curves_ovr.png", "Figure 11: Multi-Class One-vs-Rest (OvR) ROC Curves (Best Model Macro AUC = 0.8026).")

    _, rep_rows = load_csv_rows("best_model_classification_report.csv")
    add_styled_table(
        doc,
        ["Class / Summary", "Precision", "Recall", "F1-Score", "Support", "OvR ROC-AUC"],
        rep_rows,
        col_widths=[2.2, 0.85, 0.85, 0.85, 0.9, 1.05],
    )

    add_h2(doc, "7.3 Challenges & Why Top-1 Accuracy Is 43.03% (While Top-3 Is 80.50%)")
    add_body(
        doc,
        "A key finding of our diagnostic error analysis is why Top-1 accuracy across 9 classes is 43.03% while Macro ROC-AUC "
        "reaches 0.8026 and Top-3 API accuracy reaches 80.50%. Rather than underfitting, this reflects structural limits in "
        "publicly released police data:"
    )
    add_bullet(doc, "1. Missing Behavioral & Incident Attributes", "TPS Open Data excludes weapon flags, suspect count (solo vs group), stolen property details, and officer narratives. Consequently, whether a street incident is a Mugging, Swarming, Purse Snatch, or With Weapon cannot be separated from timestamp and intersection alone.")
    add_bullet(doc, "2. Street ('Outside') Premises Overlap (51.2% of Test Set)", "Slice-based error analysis confirms Commercial premises achieve 55.25% accuracy (Financial Institute 91.9% recall / 0.9909 AUC; Business 87.5% recall / 0.9514 AUC), whereas the 3,356 Outside test rows drop to 37.78% accuracy—with 50.6% of Purse Snatch, 46.8% of Swarming, and 33.5% of With Weapon misclassified into Mugging.")
    add_bullet(doc, "3. Multi-Offence Label Noise (2,648 Events)", "2,648 occurrences in raw data carry multiple OFFENCE classifications per EVENT_UNIQUE_ID, creating an inherent Bayes-error overlap when predicting a single label.")
    add_bullet(doc, "4. 9-Class Complexity vs. Binary Tasks", "Random guessing on 9 classes is 11.11% (majority baseline = 25.47%). Achieving 43.03% Top-1 (+17.56 percentage points above baseline) and 80.50% Top-3 represents strong practical signal.")
    add_bullet(doc, "5. SMOTE Trade-Off & Technical Challenges", "SMOTE trades several points of majority-class accuracy to restore rare-class recall; additionally, we resolved Windows OpenBLAS multi-threading deadlocks in LogisticRegression via single-threaded BLAS settings while keeping OpenMP parallelism active for HistGradientBoosting.")

    _, slice_rows = load_csv_rows("slice_error_analysis.csv")
    add_styled_table(
        doc,
        ["Slice Dimension", "Slice Value", "Test Count", "Accuracy", "Weighted F1"],
        slice_rows,
        col_widths=[1.45, 1.65, 1.1, 1.25, 1.25],
    )

    # ------------------------------------------------------------
    # 8. DEPLOYMENT & API VERIFICATION
    # ------------------------------------------------------------
    add_h1(doc, "8. Model Deployment, Serialization & API Testing")
    add_body(
        doc,
        "The winning HistGradientBoosting (SMOTE - Tuned) estimator, fitted ColumnTransformer, and LabelEncoder are serialized "
        "with Python's pickle module inside models/best_robbery_model.pkl. A Flask web application (app.py) loads this bundle "
        "once at startup and serves both an interactive, accessible Jinja2 frontend (templates/index.html) and JSON REST endpoints "
        "for Postman and automated clients:"
    )
    add_bullet(doc, "GET / & POST /", "Interactive HTML/JS dashboard with server-side POST fallback, adaptive light/dark theme, unseen test-case loader, Top-3 risk cards, 9-class probability table, and copyable Postman JSON preview.")
    add_bullet(doc, "GET /health & GET /api/metadata", "Exposes model health, class list, valid categories, and training-derived neighbourhood coordinate centroids.")
    add_bullet(doc, "GET /api/sample-test", "Returns unseen held-out test records from models/test_samples.pkl alongside ground-truth labels for live verification.")
    add_bullet(doc, "POST /predict & POST /predict-batch", "Validates incoming JSON via feature_utils.py, engineers all 23 features, and returns predicted_offence, confidence_pct, top_3_predictions, and full 9-class probabilities (or HTTP 400 validation details).")
    add_body(
        doc,
        "Running scripts/08_test_api_client.py against the live http://127.0.0.1:5000 server passed all endpoint checks and "
        "scored 200 unseen held-out test records via /predict-batch with 43.50% Top-1 accuracy (87/200) and 80.50% Top-3 accuracy "
        "(161/200), alongside a verified Postman collection (postman/Toronto_Robbery_API.postman_collection.json)."
    )

    doc.save(DOCX_PATH)
    print(f"Word report saved successfully: {DOCX_PATH}")


if __name__ == "__main__":
    build_report()
