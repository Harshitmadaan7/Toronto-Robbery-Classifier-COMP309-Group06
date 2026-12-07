# -*- coding: utf-8 -*-
"""
SECTION 10A: GENERATE EXECUTIVE POWERPOINT PRESENTATION (.pptx)

Builds a 13-slide widescreen (16:9) presentation in:
deliverables/COMP309_Group06_Toronto_Robbery_Presentation.pptx
with KPI cards, formatted data tables, aspect-ratio-safe high-res charts,
challenges/accuracy explanations, and speaker notes for all 5 group members.
"""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE_DIR, "outputs", "figures")
OUT_DIR = os.path.join(BASE_DIR, "deliverables")
os.makedirs(OUT_DIR, exist_ok=True)

PPTX_PATH = os.path.join(OUT_DIR, "COMP309_Group06_Toronto_Robbery_Presentation.pptx")

# Palette
NAVY = RGBColor(15, 23, 42)        # #0F172A
BLUE = RGBColor(29, 78, 216)       # #1D4ED8
LIGHT_BLUE = RGBColor(239, 246, 255)
SLATE = RGBColor(71, 85, 105)      # #475569
DARK_TEXT = RGBColor(15, 23, 42)
BG_LIGHT = RGBColor(248, 250, 252) # #F8FAFC
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)
GREEN = RGBColor(21, 128, 61)
GREEN_BG = RGBColor(240, 253, 244)
AMBER = RGBColor(180, 83, 9)
AMBER_BG = RGBColor(255, 251, 235)
RED = RGBColor(185, 28, 28)
ROW_ALT = RGBColor(241, 245, 249)

FONT_FAMILY = "Calibri"


def set_slide_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str = "", page_num: int | None = None):
    """Add consistent navy header band + crisp title."""
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    band.fill.solid()
    band.fill.fore_color.rgb = NAVY
    band.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.05))
    accent.fill.solid()
    accent.fill.fore_color.rgb = BLUE
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.12), Inches(11.3), Inches(0.75))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0

    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT_FAMILY
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = FONT_FAMILY
        p2.font.size = Pt(12)
        p2.font.color.rgb = RGBColor(203, 213, 225)

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.15), Inches(9.5), Inches(0.28))
    ft_tf = ft.text_frame
    ft_tf.margin_top = ft_tf.margin_bottom = 0
    fp = ft_tf.paragraphs[0]
    fp.text = "COMP309 Group 06 · Toronto Police Robbery Offence Classifier"
    fp.font.name = FONT_FAMILY
    fp.font.size = Pt(10)
    fp.font.color.rgb = SLATE

    if page_num is not None:
        pg = slide.shapes.add_textbox(Inches(11.8), Inches(7.15), Inches(1.0), Inches(0.28))
        pg_tf = pg.text_frame
        pg_tf.margin_top = pg_tf.margin_bottom = 0
        pp = pg_tf.paragraphs[0]
        pp.alignment = PP_ALIGN.RIGHT
        pp.text = f"{page_num} / 13"
        pp.font.name = FONT_FAMILY
        pp.font.size = Pt(10)
        pp.font.bold = True
        pp.font.color.rgb = SLATE


def add_card(slide, left, top, width, height, title, value, desc="",
             bg=WHITE, border_color=BORDER, title_color=SLATE, value_color=BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.05
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = border_color
    card.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(width - 0.36), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0

    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.name = FONT_FAMILY
    p1.font.size = Pt(11)
    p1.font.bold = True
    p1.font.color.rgb = title_color

    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.name = FONT_FAMILY
    p2.font.size = Pt(22)
    p2.font.bold = True
    p2.font.color.rgb = value_color
    p2.space_before = Pt(3)

    if desc:
        p3 = tf.add_paragraph()
        p3.text = desc
        p3.font.name = FONT_FAMILY
        p3.font.size = Pt(11)
        p3.font.color.rgb = DARK_TEXT
        p3.space_before = Pt(4)
    return card


def add_bullets_box(slide, left, top, width, height, heading, bullets,
                    bg=WHITE, border_color=BORDER, heading_color=NAVY, font_size=13):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = border_color
    box.line.width = Pt(1)

    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.14), Inches(width - 0.4), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0

    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = FONT_FAMILY
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = heading_color
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.font.name = FONT_FAMILY
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(5)
        if isinstance(b, tuple):
            lead, rest = b
            r1 = p.add_run()
            r1.text = f"• {lead}: "
            r1.font.bold = True
            r1.font.name = FONT_FAMILY
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = DARK_TEXT
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT_FAMILY
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = DARK_TEXT
        else:
            p.text = f"• {b}"


def add_picture_fit(slide, img_path, left, top, max_w, max_h):
    """Insert picture fitted cleanly inside (max_w, max_h) preserving aspect ratio."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    dx = left + (max_w - w) / 2
    dy = top + (max_h - h) / 2

    frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(max_w), Inches(max_h))
    frame.fill.solid()
    frame.fill.fore_color.rgb = WHITE
    frame.line.color.rgb = BORDER
    frame.line.width = Pt(1)

    slide.shapes.add_picture(img_path, Inches(dx), Inches(dy), width=Inches(w), height=Inches(h))


def add_table_styled(slide, left, top, width, height, headers, rows, col_widths=None, font_size=11):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = table_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Inches(cw)

    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_FAMILY
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows, start=1):
        bg = ROW_ALT if r_idx % 2 == 0 else WHITE
        is_highlight = (r_idx == 1 and "HistGradientBoosting" in str(row[0]))
        if is_highlight:
            bg = GREEN_BG
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = FONT_FAMILY
            p.font.size = Pt(font_size)
            p.font.bold = is_highlight or (c_idx == 0)
            p.font.color.rgb = GREEN if (is_highlight and c_idx == 0) else DARK_TEXT
    return table_shape


def set_notes(slide, text: str):
    notes = slide.notes_slide.notes_text_frame
    notes.text = text


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------
    # SLIDE 1: Title Slide
    # ------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)

    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.4), Inches(0.14), Inches(4.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.2), Inches(1.4), Inches(11.0), Inches(4.6))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = "COMP309 · GROUP PROJECT 2 · WEEK 14 PRESENTATION"
    p0.font.name = FONT_FAMILY
    p0.font.size = Pt(14)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(96, 165, 250)

    p1 = tf.add_paragraph()
    p1.text = "Toronto Police Robbery Offence\nClassification & Risk Prediction API"
    p1.font.name = FONT_FAMILY
    p1.font.size = Pt(40)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.space_before = Pt(14)

    p2 = tf.add_paragraph()
    p2.text = "End-to-End Machine Learning Pipeline: Exploratory Analysis, SMOTE Class Balancing,\nHistGradientBoosting Optimization, Pickle Serialization & Flask Deployment"
    p2.font.name = FONT_FAMILY
    p2.font.size = Pt(18)
    p2.font.color.rgb = RGBColor(203, 213, 225)
    p2.space_before = Pt(16)

    p3 = tf.add_paragraph()
    p3.text = "Group 06  |  Dataset: Toronto Police Service Public Safety Data Portal (Robbery Open Data)"
    p3.font.name = FONT_FAMILY
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(148, 163, 184)
    p3.space_before = Pt(34)

    set_notes(s1, "Speaker 1 (Intro): Welcome everyone. Today Group 06 presents our end-to-end machine learning classifier and Flask API built on Toronto Police Service Robbery Open Data.")

    # ------------------------------------------------------------
    # SLIDE 2: Executive Summary & Business Value
    # ------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, BG_LIGHT)
    add_header(s2, "Executive Summary & Business Value", "Turning Toronto Police open robbery records into an actionable offence risk prediction service", 2)

    add_card(s2, 0.55, 1.25, 2.9, 1.45, "OCCURRENCES ANALYZED", "32,797", "Deduplicated from 41,542 raw records (2014–Sept 2026)", value_color=BLUE)
    add_card(s2, 3.65, 1.25, 2.9, 1.45, "CONSOLIDATED TARGET", "9 Classes", "Merged 5 rare (<500) offences into Robbery - Other", value_color=NAVY)
    add_card(s2, 6.75, 1.25, 2.9, 1.45, "BEST MACRO ROC-AUC", "0.8026", "HistGradientBoosting (SMOTE - Tuned) on test set", value_color=GREEN)
    add_card(s2, 9.85, 1.25, 2.9, 1.45, "TOP-3 API ACCURACY", "80.50%", "161/200 unseen test cases in Top-3 risk ranking", value_color=GREEN)

    add_bullets_box(s2, 0.55, 2.95, 6.0, 3.95, "Who Uses This & Why It Matters", [
        ("Toronto Police Service (TPS)", "Identifies which robbery types (Business, Financial Institute, Home Invasion, Street Mugging, Vehicle Jacking) dominate specific neighbourhoods, premises, and hours to focus patrols and crime-prevention alerts."),
        ("General Public & Businesses", "Provides a live web tool where users enter time, premises, and neighbourhood to view ranked offence probabilities and take targeted precautions."),
        ("Why Multi-Class Risk Ranking", "Instead of a brittle single guess, the Flask API outputs full 9-class probabilities and Top-3 likelihoods—capturing real uncertainty on street-level robberies."),
    ], font_size=13)

    add_bullets_box(s2, 6.75, 2.95, 6.0, 3.95, "End-to-End Solution Pipeline", [
        ("1. Data Exploration (Scripts 01–04)", "Schema profiling, missingness/duplicate checks, occurrence deduplication, temporal & geographic heatmaps."),
        ("2. Data Modelling (Script 05)", "Offence imbalance audit, leak-free feature engineering (23 features -> 255 encoded), 80/20 split BEFORE preprocessing, SMOTE balancing on train set only."),
        ("3. Model Building & Tuning (Scripts 06, 06b, 07)", "17 evaluated configurations across Logistic Regression, Decision Trees, Random Forest, Extra Trees, and HistGradientBoosting + 5-fold CV + ROC/Confusion Matrices."),
        ("4. Deployment (app.py + Postman)", "Serialized via pickle (best_robbery_model.pkl), served via Flask REST API + accessible web UI."),
    ], font_size=12.5)

    set_notes(s2, "Speaker 1: Summarize the problem, stakeholders (TPS + public), and headline results: 32,797 occurrences, 9 classes, 0.8026 Macro ROC-AUC, and 80.5% Top-3 accuracy.")

    # ------------------------------------------------------------
    # SLIDE 3: Dataset Overview & Data Quality
    # ------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, BG_LIGHT)
    add_header(s3, "Dataset Overview & Data Quality Assessment", "Source: Toronto Police Service Public Safety Data Portal (Robbery_Open_Data.csv)", 3)

    add_table_styled(
        s3, 0.55, 1.25, 6.1, 5.5,
        ["Quality Metric", "Observed Value", "Modelling Decision"],
        [
            ["Raw Records / Columns", "41,542 rows × 31 cols", "Profiled types & cardinality"],
            ["Exact Duplicate Rows", "0", "No exact row duplication"],
            ["Unique Occurrences", "32,797 EVENT_UNIQUE_IDs", "Deduplicated to occurrence level"],
            ["Multi-Offence IDs", "2,648 events (>1 OFFENCE)", "Explains label overlap ceiling"],
            ["Total Missing Values", "104 cells (0.008%)", "LOCATION_TYPE (92), OCC_* (2)"],
            ["Invalid / Inverted Dates", "0 invalid, 0 inverted", "OCC_DATE used to fill 2 missing rows"],
            ["Zero Coordinates (0,0)", "1,123 rec (897 occ)", "Flag IS_ZERO_COORDS + median impute"],
            ["Unspecified Hood (NSA)", "1,170 rec (939 occ)", "Flag IS_NSA_HOOD preserved"],
        ],
        col_widths=[2.1, 1.85, 2.15], font_size=11.5
    )

    add_bullets_box(s3, 6.85, 1.25, 5.9, 5.5, "Key Privacy Constraints (TPS Documentation)", [
        ("Intersection Snapping", "All coordinates (LAT_WGS84, LONG_WGS84) are offset to the nearest road intersection to protect victim privacy—never exact building addresses."),
        ("No Suspect or Weapon Attributes", "Open data omits suspect counts, firearm/knife indicators, stolen item descriptions, and narrative reports."),
        ("NSA & (0, 0) Handling", "Events outside Toronto boundaries or restricted by privacy appear as 'NSA' and (0, 0). Leaving 0.0 uncleaned skews StandardScaler, so we converted (0, 0) -> NaN (train-median imputed) and kept IS_ZERO_COORDS."),
        ("Consistent 158 Neighbourhoods", "Kept Toronto's current 158-neighbourhood structure (NEIGHBOURHOOD_158) and dropped legacy 140-neighbourhood duplicates."),
    ], bg=AMBER_BG, border_color=AMBER, heading_color=AMBER, font_size=13)

    set_notes(s3, "Speaker 2 (EDA & Quality): Walk through data quality findings. Highlight the 8,745 repeated EVENT_UNIQUE_IDs, why 2,648 multi-offence IDs create inherent ambiguity, and how we repaired (0,0) sentinel coordinates.")

    # ------------------------------------------------------------
    # SLIDE 4: EDA — Temporal Patterns
    # ------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, BG_LIGHT)
    add_header(s4, "Exploratory Data Analysis: Temporal Patterns", "Robbery occurrences show clear year-over-year shifts and strong evening/weekend peaks", 4)

    add_picture_fit(s4, os.path.join(FIG_DIR, "01_annual_robbery_trend.png"), 0.55, 1.25, 6.0, 3.8)
    add_picture_fit(s4, os.path.join(FIG_DIR, "04_hourly_robbery_pattern.png"), 6.75, 1.25, 6.0, 3.8)

    add_bullets_box(s4, 0.55, 5.2, 12.2, 1.8, "Key Temporal Findings (2014–2026)", [
        ("Annual Trend", "Peaked in 2017 (3,214 occurrences), dropped sharply during 2020–2021 COVID-19 restrictions (1,802 in 2021), and rebounded to 2,518 in 2024 (2026 covers Jan–Sept 30 = 1,447)."),
        ("Day & Hour Concentration", "Fridays (5,077) and Saturdays (4,810) lead weekly volume; hourly activity rises steeply after 15:00 and peaks at 20:00 (2,253) and 21:00 (2,226), justifying cyclical HOUR_SIN/COS and TIME_OF_DAY features."),
    ], font_size=12.5)

    set_notes(s4, "Speaker 2: Highlight the 2017 peak, 2021 COVID dip, and evening peak (8–9 PM) which directly motivated our cyclical time features.")

    # ------------------------------------------------------------
    # SLIDE 5: EDA — Geographic Hotspots
    # ------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, BG_LIGHT)
    add_header(s5, "Exploratory Data Analysis: Geographic Concentration", "Top 10 neighbourhoods account for 22.14% of all specified-area robberies", 5)

    add_picture_fit(s5, os.path.join(FIG_DIR, "06_top_10_neighbourhoods.png"), 0.55, 1.25, 6.0, 4.1)
    add_picture_fit(s5, os.path.join(FIG_DIR, "07_robbery_by_police_division.png"), 6.75, 1.25, 6.0, 4.1)

    add_bullets_box(s5, 0.55, 5.5, 12.2, 1.5, "Geographic Insights", [
        ("Downtown Core & Transit Hubs", "Moss Park (1,167), Downtown Yonge East (1,013), West Humber-Clairville (746), and Yonge-Bay Corridor (675) lead all 158 Toronto neighbourhoods."),
        ("Police Divisions", "Division D51 leads city-wide (3,505 occurrences), followed by D43 (2,672) and D31 (2,430)—justifying spatial coordinates, DIVISION, and NEIGHBOURHOOD_158 as core predictors."),
    ], font_size=12.5)

    set_notes(s5, "Speaker 2: Point out spatial concentration in D51 and downtown neighbourhoods like Moss Park and Downtown Yonge East.")

    # ------------------------------------------------------------
    # SLIDE 6: Professor Feedback — Offence Audit & SMOTE Balancing
    # ------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, BG_LIGHT)
    add_header(s6, "Addressing Prof Feedback: Offence Audit & SMOTE Balancing", "\"Check the highest occurrence per offence. It is not balanced — balance it.\"", 6)

    add_picture_fit(s6, os.path.join(FIG_DIR, "08_offence_class_imbalance_before_after.png"), 0.55, 1.25, 12.2, 3.65)

    add_bullets_box(s6, 0.55, 5.05, 5.95, 1.95, "1. Offence Occurrence Audit", [
        ("Highest Occurrence", "Robbery - Mugging = 8,356 occurrences (25.48% of occurrence-level data; 10,013 raw records)."),
        ("Lowest Occurrence", "Robbery To Steal Firearm = 2 occurrences (0.01%), yielding a 4,178:1 raw imbalance ratio."),
        ("Rare-Class Consolidation", "Merged 5 classes < 500 (Delivery Person, Taxi, Atm, Armoured Car, Steal Firearm) into Robbery - Other -> 9 classes (8.97:1 ratio)."),
    ], font_size=12)

    add_bullets_box(s6, 6.75, 5.05, 6.0, 1.95, "2. Leak-Free SMOTE Balancing", [
        ("Split First (80/20 Stratified)", "Split into 26,237 train / 6,560 test BEFORE fitting any imputer, encoder, scaler, or resampler."),
        ("Train-Only SMOTE (k=5)", "Balanced training classes from [746..6,685] up to 6,685 each (60,165 balanced training rows)."),
        ("Untouched Test Set", "Test set (6,560 rows) kept in its natural distribution so evaluation reflects real-world performance."),
    ], bg=GREEN_BG, border_color=GREEN, heading_color=GREEN, font_size=12)

    set_notes(s6, "Speaker 3 (Data Modelling): Directly address the professor's comment! Show Mugging is highest (8,356), explain the <500 consolidation to 9 classes, and emphasize SMOTE was applied ONLY on the training set.")

    # ------------------------------------------------------------
    # SLIDE 7: Feature Selection & Leakage Prevention
    # ------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, BG_LIGHT)
    add_header(s7, "Feature Selection & Target Leakage Prevention", "From 31 raw columns -> 23 leak-free inputs -> 255 encoded -> 128 top-ranked features", 7)

    add_picture_fit(s7, os.path.join(FIG_DIR, "09_feature_selection_importance.png"), 0.55, 1.25, 6.65, 5.7)

    add_table_styled(
        s7, 7.4, 1.25, 5.35, 3.1,
        ["Column Group", "Decision", "Reason"],
        [
            ["UCR_CODE, UCR_EXT", "DROPPED", "1:1 deterministic target leak"],
            ["REPORT_* (7 cols)", "DROPPED", "Post-event reporting metadata"],
            ["OBJECTID, EVENT_ID, CSI", "DROPPED", "Unique IDs / constant value"],
            ["x, y, HOOD_140, HOOD_158", "DROPPED", "Redundant projections / old map"],
            ["12 Occurrence + Geo Cols", "KEPT", "Known at occurrence time"],
            ["+11 Engineered Features", "ADDED", "Sin/Cos time, Weekend, Flags"],
        ],
        col_widths=[1.95, 1.1, 2.3], font_size=11
    )

    add_bullets_box(s7, 7.4, 4.5, 5.35, 2.45, "Feature Selection Findings", [
        ("One-Hot Expansion", "23 input features expand to 255 columns (159 neighbourhoods + 32 locations with min_frequency=15)."),
        ("ExtraTrees + Mutual Info", "SelectFromModel (median threshold) selected 128 top features on train only."),
        ("Top Signals", "Bank/Financial Location (0.059), OCC_YEAR (0.040), Commercial Premises (0.035), LAT/LONG (0.031), Cyclical Time & Outside Premises."),
    ], font_size=11.5)

    set_notes(s7, "Speaker 3: Explain why dropping UCR_EXT is essential (otherwise it leaks OFFENCE 100%), explain how 23 inputs become 255 one-hot columns, and highlight top predictors.")

    # ------------------------------------------------------------
    # SLIDE 8: Model Building & Impact of Class Balancing
    # ------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8, BG_LIGHT)
    add_header(s8, "Model Building & Impact of Class Balancing", "Evaluated Logistic Regression, Decision Trees, Random Forest, Extra Trees & HistGradientBoosting", 8)

    add_picture_fit(s8, os.path.join(FIG_DIR, "14_per_class_f1_unbalanced_vs_balanced.png"), 0.55, 1.25, 6.2, 4.15)

    add_table_styled(
        s8, 6.95, 1.25, 5.8, 3.15,
        ["Model Comparison (Before Tuning)", "Acc", "BalAcc", "MacroF1", "AUC"],
        [
            ["HistGradientBoosting (SMOTE)", "0.430", "0.433", "0.395", "0.803"],
            ["HistGradientBoosting (ClassWt)", "0.370", "0.489", "0.378", "0.800"],
            ["Logistic Regression (Unbalanced)", "0.439", "0.418", "0.377", "0.800"],
            ["Random Forest (SMOTE)", "0.414", "0.478", "0.375", "0.797"],
            ["Decision Tree (SMOTE)", "0.398", "0.430", "0.374", "0.761"],
            ["Logistic Regression (SMOTE)", "0.331", "0.478", "0.350", "0.788"],
            ["Dummy Baseline (Majority)", "0.255", "0.111", "0.045", "0.500"],
        ],
        col_widths=[2.65, 0.75, 0.8, 0.85, 0.75], font_size=10.5
    )

    add_bullets_box(s8, 6.95, 4.55, 5.8, 2.4, "Why Balancing Was Essential", [
        ("Unbalanced Failure Mode", "Unbalanced Logistic Regression scored 0.000 F1 on Robbery - Purse Snatch (0% recall) while padding accuracy on Mugging."),
        ("Balanced Accuracy Lift", "Balancing improved Balanced Accuracy across every base model (+0.065 Class-Wt LogReg, +0.060 SMOTE LogReg, +0.031 SMOTE Decision Tree)."),
        ("5-Fold Stratified CV", "Confirmed consistency inside leak-free ImbPipeline folds (HGB Class-Wt CV Macro-F1: 0.3805 +/- 0.0041)."),
    ], font_size=11.5)

    add_bullets_box(s8, 0.55, 5.55, 6.2, 1.4, "Takeaway", [
        "Every balanced tree/boosting model beat the required Logistic Regression and Decision Tree baselines on Macro-F1 and minority-class recall."
    ], bg=LIGHT_BLUE, border_color=BLUE, heading_color=BLUE, font_size=12)

    set_notes(s8, "Speaker 4 (Model Building): Compare minimum required models (LogReg, Decision Tree) with ensembles, and point to Purse Snatch going from 0.00 F1 to positive recall after SMOTE.")

    # ------------------------------------------------------------
    # SLIDE 9: Hyperparameter Optimization & Best Model
    # ------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, BG_LIGHT)
    add_header(s9, "Hyperparameter Optimization & Final Model Selection", "Leak-free tuning improved Macro-F1 across all 4 SMOTE model families", 9)

    add_picture_fit(s9, os.path.join(FIG_DIR, "15_hyperparameter_tuning_comparison.png"), 0.55, 1.25, 6.3, 4.25)

    add_table_styled(
        s9, 7.05, 1.25, 5.7, 2.75,
        ["Algorithm (SMOTE)", "Before F1", "After F1", "Gain", "After AUC"],
        [
            ["HistGradientBoosting", "0.3946", "0.3989", "+0.0043", "0.8026"],
            ["Random Forest", "0.3748", "0.3953", "+0.0205", "0.7973"],
            ["Decision Tree", "0.3741", "0.3818", "+0.0077", "0.7643"],
            ["Logistic Regression", "0.3496", "0.3518", "+0.0022", "0.7868"],
        ],
        col_widths=[1.95, 0.9, 0.9, 0.95, 1.0], font_size=11
    )

    add_bullets_box(s9, 7.05, 4.15, 5.7, 2.8, "Selected Winner: HistGradientBoosting (SMOTE - Tuned)", [
        ("Tuned Hyperparameters", "learning_rate=0.05, max_leaf_nodes=80, min_samples_leaf=40, l2_regularization=5.0, max_iter=120, early_stopping=True."),
        ("95% Bootstrap CIs (500 resamples)", "Accuracy: 0.4303 [0.4188, 0.4411] | Macro-F1: 0.3989 [0.3863, 0.4108] | Balanced Acc: 0.4299."),
        ("Why It Won", "Highest Macro-F1 (0.3989), highest Weighted-F1 (0.3967), and highest Macro ROC-AUC (0.8026) on the untouched test set."),
    ], bg=GREEN_BG, border_color=GREEN, heading_color=GREEN, font_size=11.5)

    add_bullets_box(s9, 0.55, 5.65, 6.3, 1.3, "Leak-Free Tuning Protocol", [
        "LogReg, Decision Tree, and Random Forest used 3-fold RandomizedSearchCV inside ImbPipeline; HistGradientBoosting used a stratified 80/20 internal train/val split."
    ], font_size=11.5)

    set_notes(s9, "Speaker 4: Show Before vs After tuning chart—all 4 SMOTE models improved, and HistGradientBoosting (SMOTE - Tuned) took #1 with 0.3989 Macro-F1 and 0.8026 AUC.")

    # ------------------------------------------------------------
    # SLIDE 10: Confusion Matrix & Multi-Class ROC Curves
    # ------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10, BG_LIGHT)
    add_header(s10, "Model Evaluation: Confusion Matrix & Multi-Class ROC", "Strong separation on location-distinct offences (0.88–0.99 AUC); overlap on street crimes", 10)

    add_picture_fit(s10, os.path.join(FIG_DIR, "12_best_model_confusion_matrix_detailed.png"), 0.55, 1.25, 6.1, 4.0)
    add_picture_fit(s10, os.path.join(FIG_DIR, "13_roc_curves_ovr.png"), 6.8, 1.25, 6.0, 4.0)

    add_bullets_box(s10, 0.55, 5.4, 12.2, 1.6, "Per-Class Highlights (Untouched Test Set, N = 6,560)", [
        ("High-Precision Classes", "Robbery - Financial Institute (Recall 91.9%, F1 0.844, AUC 0.991), Robbery - Business (Recall 87.5%, F1 0.708, AUC 0.951), Robbery - Home Invasion (AUC 0.964), Robbery - Vehicle Jacking (AUC 0.880)."),
        ("Overlapping Street Classes", "Purse Snatch (50.6%), Swarming (46.8%), and With Weapon (33.5%) frequently confuse with Mugging in the confusion matrix because they occur on the exact same streets and hours."),
    ], font_size=12)

    set_notes(s10, "Speaker 4 / 5: Walk through the confusion matrix diagonal and ROC curves. Explain why Financial Institute (0.991 AUC) and Business (0.951 AUC) separate cleanly while street crimes cluster together.")

    # ------------------------------------------------------------
    # SLIDE 11: Challenges & Reasons for ~43% Top-1 Accuracy
    # ------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11, BG_LIGHT)
    add_header(s11, "Challenges & Why Top-1 Accuracy Is 43% (While Top-3 Is 80.5%)", "Open-data privacy limits—not underfitting—define the theoretical accuracy ceiling", 11)

    add_bullets_box(s11, 0.55, 1.25, 6.15, 5.7, "5 Data & Domain Reasons for 43.03% Top-1 Accuracy", [
        ("1. Missing Behavioral Signals", "TPS Open Data omits weapon flags, suspect counts (1 vs group), stolen property details, and narratives—the exact clues needed to separate Mugging vs Swarming vs Purse Snatch vs With Weapon."),
        ("2. Outside Premises Overlap (51.2% of Data)", "3,356 of 6,560 test cases occur 'Outside', where 6 offences share identical streets and evening hours (Outside slice accuracy = 37.8% vs Commercial = 55.3%)."),
        ("3. Multi-Offence Label Ambiguity", "2,648 raw occurrences carried multiple OFFENCE labels per EVENT_UNIQUE_ID; reducing to 1 label creates irreducible label noise."),
        ("4. 9-Class Difficulty vs Binary", "Random guessing across 9 classes is 11.11% (majority baseline = 25.47%). Reaching 43.03% Top-1 (+17.56 pts) and 80.50% Top-3 is substantial lift."),
        ("5. SMOTE & Intersection Snapping", "SMOTE trades raw accuracy on Mugging for fairer rare-class recall; coordinates are snapped to intersections for privacy."),
    ], font_size=12)

    add_table_styled(
        s11, 6.9, 1.25, 5.85, 3.2,
        ["Slice (Premises / Time)", "Test Count", "Accuracy", "Weighted F1"],
        [
            ["Commercial", "1,810", "55.25%", "0.4793"],
            ["Other Premises", "226", "52.65%", "0.5071"],
            ["House", "235", "47.66%", "0.4257"],
            ["Outside (Street Overlap)", "3,356", "37.78%", "0.3383"],
            ["Apartment", "570", "32.63%", "0.2969"],
            ["Morning / Afternoon", "721 / 1,987", "46.2% / 45.0%", "0.431 / 0.415"],
            ["Evening", "2,489", "40.06%", "0.3657"],
        ],
        col_widths=[2.15, 1.2, 1.25, 1.25], font_size=11
    )

    add_bullets_box(s11, 6.9, 4.6, 5.85, 2.35, "Engineering Challenges Solved", [
        ("Windows OpenBLAS Contention", "Multi-threaded BLAS stalled LogisticRegression; resolved cleanly via single-threaded BLAS env defaults while keeping OpenMP fast for HistGradientBoosting."),
        ("Preventing SMOTE Overfitting", "Applied L2 regularization (5.0), min_samples_leaf=40, and early stopping, and verified zero leakage via untouched test split."),
    ], bg=AMBER_BG, border_color=AMBER, heading_color=AMBER, font_size=11.5)

    set_notes(s11, "Speaker 5 (Evaluation & Challenges): This is our defense slide if asked why accuracy is 43%. Show the slice table (Commercial 55.25% vs Outside 37.78%) and emphasize 80.5% Top-3 accuracy!")

    # ------------------------------------------------------------
    # SLIDE 12: Deployment — Pickle, Flask API & Web UI
    # ------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12, BG_LIGHT)
    add_header(s12, "Model Deployment: Pickle, Flask REST API, Web UI & Postman", "Production-ready inference service tested on unseen held-out occurrences", 12)

    add_card(s12, 0.55, 1.25, 2.85, 1.5, "1. SERIALIZATION", "pickle", "best_robbery_model.pkl bundles model, ColumnTransformer & LabelEncoder", value_color=NAVY)
    add_card(s12, 3.65, 1.25, 2.85, 1.5, "2. REST API", "Flask 3.1", "GET /health, /api/metadata, /api/sample-test; POST /predict, /predict-batch", value_color=BLUE)
    add_card(s12, 6.75, 1.25, 2.85, 1.5, "3. WEB CLIENT", "Jinja2 + JS", "Accessible UI with Top-3 cards, 9-class table & unseen test loader", value_color=BLUE)
    add_card(s12, 9.85, 1.25, 2.9, 1.5, "4. API VALIDATION", "80.5% Top-3", "200 unseen test rows via /predict-batch (43.5% Top-1) + 400 validation", value_color=GREEN)

    add_bullets_box(s12, 0.55, 3.0, 6.0, 3.9, "API Endpoints & Features (app.py)", [
        ("GET / & POST /", "Renders templates/index.html with server-side form fallback and adaptive light/dark theme."),
        ("GET /api/sample-test", "Pulls real unseen records from models/test_samples.pkl (optionally filtered by actual offence) to verify predictions live against ground truth."),
        ("POST /predict & /predict-batch", "Validates inputs via feature_utils.py, engineers all 23 features automatically, and returns predicted_offence, confidence_pct, top_3_predictions, and all 9 probabilities."),
        ("Postman Collection Ready", "postman/Toronto_Robbery_API.postman_collection.json + live Copy JSON box in the UI."),
    ], font_size=12.5)

    add_bullets_box(s12, 6.75, 3.0, 6.0, 3.9, "Automated API Test Results (08_test_api_client.py)", [
        ("GET /health & /api/metadata", "PASS (HTTP 200) — confirmed 9 classes, 159 neighbourhoods, 51 location types."),
        ("Single Unseen Test Samples", "PASS — e.g., Business (66.2% match), Financial Institute (97.6% match)."),
        ("Batch Scoring (200 Unseen Rows)", "PASS — Top-1 Accuracy = 43.50% (87/200), Top-3 Accuracy = 80.50% (161/200)."),
        ("Malformed Input Validation", "PASS — Invalid year/month/hour payloads cleanly return HTTP 400 with field-level error details."),
    ], bg=GREEN_BG, border_color=GREEN, heading_color=GREEN, font_size=12.5)

    set_notes(s12, "Speaker 5: Explain how pickle loads the model + preprocessor once at Flask startup, describe the 5 endpoints, and highlight the automated test suite on 200 unseen test rows.")

    # ------------------------------------------------------------
    # SLIDE 13: Live Demo & Conclusion
    # ------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13, BG_LIGHT)
    add_header(s13, "Live Demonstration Plan & Conclusion", "Ready for live Flask UI + Postman execution in Week 14", 13)

    add_bullets_box(s13, 0.55, 1.25, 6.0, 3.85, "Live Demo Checklist (5 Minutes)", [
        ("Step 1 — Start Server", "Run .venv\\Scripts\\python.exe app.py and open http://127.0.0.1:5000."),
        ("Step 2 — Load Unseen Test Cases", "Demo a Financial Institute/Business case (~85–97% confidence) and an Outside street case (showing Top-3 Risk Ranking)."),
        ("Step 3 — Custom Prediction", "Enter a custom evening/location scenario and auto-fill neighbourhood coordinates."),
        ("Step 4 — Postman & Test Client", "Copy JSON into Postman (POST /predict) and run 08_test_api_client.py live."),
    ], font_size=13)

    add_bullets_box(s13, 6.75, 1.25, 6.0, 3.85, "Key Project Takeaways", [
        ("Professor Feedback Resolved", "Audited all 14 OFFENCE counts, merged rare (<500) classes, and applied leak-free SMOTE balancing strictly on training data."),
        ("Rigorous Methodology", "Zero target leakage (removed UCR_EXT & REPORT_*), split before preprocessing, 5-fold CV, hyperparameter tuning, bootstrap CIs."),
        ("Practical Deployment", "Top-3 risk output reaches 80.50% coverage on unseen test data—providing meaningful public safety intelligence within TPS open-data limits."),
    ], bg=LIGHT_BLUE, border_color=BLUE, heading_color=BLUE, font_size=13)

    add_table_styled(
        s13, 0.55, 5.28, 12.2, 1.65,
        ["Suggested 5-Member Presentation Split", "Slides Covered", "Core Talking Points"],
        [
            ["Member 1 — Intro & Business Context", "Slides 1–2", "Problem statement, stakeholders, headline KPIs"],
            ["Member 2 — EDA & Data Quality", "Slides 3–5", "32,797 occurrences, missing/(0,0) repair, temporal & geographic trends"],
            ["Member 3 — Balancing & Feature Selection", "Slides 6–7", "Prof feedback audit (Mugging 8,356), SMOTE, leakage removal"],
            ["Member 4 — Modeling, Tuning & Metrics", "Slides 8–10", "17 models, tuning gains, HistGradientBoosting (0.8026 AUC), CM & ROC"],
            ["Member 5 — Challenges, Flask & Live Demo", "Slides 11–13", "Why 43% Top-1 / 80.5% Top-3, Flask UI + Postman live demo"],
        ],
        col_widths=[3.4, 1.5, 7.3], font_size=10.5
    )

    set_notes(s13, "All Members: Quick live demo run-through and Q&A.")

    prs.save(PPTX_PATH)
    print(f"Presentation saved successfully: {PPTX_PATH}")


if __name__ == "__main__":
    build_presentation()
