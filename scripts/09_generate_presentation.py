# -*- coding: utf-8 -*-
"""
SECTION 10A: GENERATE CLEAN, NON-TECHNICAL POWERPOINT PRESENTATION (.pptx)

Builds a clean, scannable 12-slide (16:9) presentation in:
deliverables/COMP309_Group06_Toronto_Robbery_Presentation.pptx
focused on storytelling, clear visuals, and plain-English takeaways.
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
NAVY = RGBColor(15, 23, 42)
BLUE = RGBColor(29, 78, 216)
LIGHT_BLUE = RGBColor(239, 246, 255)
SLATE = RGBColor(71, 85, 105)
DARK_TEXT = RGBColor(15, 23, 42)
BG_LIGHT = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)
GREEN = RGBColor(21, 128, 61)
GREEN_BG = RGBColor(240, 253, 244)
AMBER = RGBColor(180, 83, 9)
AMBER_BG = RGBColor(255, 251, 235)
ROW_ALT = RGBColor(241, 245, 249)

FONT_FAMILY = "Calibri"
TOTAL_SLIDES = 12


def set_slide_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str = "", page_num: int | None = None):
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    band.fill.solid()
    band.fill.fore_color.rgb = NAVY
    band.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.05))
    accent.fill.solid()
    accent.fill.fore_color.rgb = BLUE
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.12), Inches(11.6), Inches(0.75))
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
        p2.font.size = Pt(12.5)
        p2.font.color.rgb = RGBColor(203, 213, 225)

    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.15), Inches(9.5), Inches(0.28))
    ft_tf = ft.text_frame
    ft_tf.margin_top = ft_tf.margin_bottom = 0
    fp = ft_tf.paragraphs[0]
    fp.text = "COMP309 Group 06 · Toronto Robbery Offence Predictor"
    fp.font.name = FONT_FAMILY
    fp.font.size = Pt(10)
    fp.font.color.rgb = SLATE

    if page_num is not None:
        pg = slide.shapes.add_textbox(Inches(11.8), Inches(7.15), Inches(1.0), Inches(0.28))
        pg_tf = pg.text_frame
        pg_tf.margin_top = pg_tf.margin_bottom = 0
        pp = pg_tf.paragraphs[0]
        pp.alignment = PP_ALIGN.RIGHT
        pp.text = f"{page_num} / {TOTAL_SLIDES}"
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

    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.14), Inches(width - 0.4), Inches(height - 0.24))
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
    p2.font.size = Pt(26)
    p2.font.bold = True
    p2.font.color.rgb = value_color
    p2.space_before = Pt(4)

    if desc:
        p3 = tf.add_paragraph()
        p3.text = desc
        p3.font.name = FONT_FAMILY
        p3.font.size = Pt(11.5)
        p3.font.color.rgb = DARK_TEXT
        p3.space_before = Pt(4)


def add_bullets_box(slide, left, top, width, height, heading, bullets,
                    bg=WHITE, border_color=BORDER, heading_color=NAVY, font_size=14):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = bg
    box.line.color.rgb = border_color
    box.line.width = Pt(1)

    tb = slide.shapes.add_textbox(Inches(left + 0.24), Inches(top + 0.18), Inches(width - 0.48), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0

    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = FONT_FAMILY
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = heading_color
    p0.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.font.name = FONT_FAMILY
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(8)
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


def add_table_styled(slide, left, top, width, height, headers, rows, col_widths=None, font_size=12, highlight_first=False):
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
        bg = GREEN_BG if (highlight_first and r_idx == 1) else (ROW_ALT if r_idx % 2 == 0 else WHITE)
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = FONT_FAMILY
            p.font.size = Pt(font_size)
            p.font.bold = (highlight_first and r_idx == 1) or (c_idx == 0)
            p.font.color.rgb = GREEN if (highlight_first and r_idx == 1 and c_idx == 0) else DARK_TEXT
    return table_shape


def set_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text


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

    bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(1.6), Inches(0.14), Inches(4.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.25), Inches(1.6), Inches(11.0), Inches(4.2))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = "COMP309 · GROUP PROJECT 2 · WEEK 14"
    p0.font.name = FONT_FAMILY
    p0.font.size = Pt(14)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(96, 165, 250)

    p1 = tf.add_paragraph()
    p1.text = "Toronto Robbery Offence\nPrediction & Risk Web App"
    p1.font.name = FONT_FAMILY
    p1.font.size = Pt(42)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.space_before = Pt(14)

    p2 = tf.add_paragraph()
    p2.text = "Helping police and citizens anticipate robbery types using Toronto Police Open Data"
    p2.font.name = FONT_FAMILY
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(203, 213, 225)
    p2.space_before = Pt(16)

    p3 = tf.add_paragraph()
    p3.text = "Group 06  |  Toronto Police Service Robbery Open Data (2014–2026)"
    p3.font.name = FONT_FAMILY
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(148, 163, 184)
    p3.space_before = Pt(34)

    set_notes(s1, "Welcome everyone. Today Group 06 presents our Toronto Robbery Offence Prediction system and live web application.")

    # ------------------------------------------------------------
    # SLIDE 2: Project Goal & Key Results
    # ------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, BG_LIGHT)
    add_header(s2, "Project Goal & Headline Results", "Predicting robbery offence risk from time, place, and neighbourhood", 2)

    add_card(s2, 0.55, 1.3, 2.9, 1.55, "INCIDENTS STUDIED", "32,797", "Unique Toronto robbery occurrences", value_color=BLUE)
    add_card(s2, 3.65, 1.3, 2.9, 1.55, "ROBBERY TYPES", "9 Classes", "Consolidated from 14 raw offences", value_color=NAVY)
    add_card(s2, 6.75, 1.3, 2.9, 1.55, "MODEL SEPARATION", "0.80 AUC", "Strong ranking across crime types", value_color=GREEN)
    add_card(s2, 9.85, 1.3, 2.9, 1.55, "TOP-3 ACCURACY", "80.5%", "True offence in Top-3 risk predictions", value_color=GREEN)

    add_bullets_box(s2, 0.55, 3.15, 6.0, 3.65, "Who Uses This Solution?", [
        ("Toronto Police Service", "Helps officers anticipate which robbery types (Business, Bank, Home Invasion, Street Mugging) are most likely by area and hour."),
        ("General Public & Businesses", "Lets residents and shop owners check local offence risks and take smarter safety precautions."),
        ("Top-3 Risk View", "Shows the 3 most likely robbery types with confidence percentages—far more helpful than a single label."),
    ], font_size=14)

    add_bullets_box(s2, 6.75, 3.15, 6.0, 3.65, "How We Built It", [
        ("1. Explore & Clean", "Removed duplicate event rows, repaired missing dates, and fixed invalid (0, 0) map points."),
        ("2. Balance the Data", "Resolved severe offence imbalance using SMOTE so rare crimes aren't ignored."),
        ("3. Train & Tune Models", "Compared 5 model families and tuned our best boosting model for fair accuracy."),
        ("4. Deploy Live App", "Built an interactive web app and API tested on unseen robbery cases."),
    ], font_size=14)

    set_notes(s2, "Highlight the 4 headline numbers and explain why showing Top-3 robbery risks is useful for both police and the public.")

    # ------------------------------------------------------------
    # SLIDE 3: Dataset & Data Cleaning
    # ------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, BG_LIGHT)
    add_header(s3, "Understanding & Cleaning the Data", "Toronto Police Service Robbery Open Data (2014–Sept 2026)", 3)

    add_table_styled(
        s3, 0.55, 1.3, 6.2, 5.3,
        ["What We Checked", "Finding", "How We Handled It"],
        [
            ["Total Rows vs. Events", "41,542 rows / 32,797 events", "Kept 1 row per unique event"],
            ["Missing Values", "Only 104 cells (under 0.3%)", "Filled safely without dropping data"],
            ["Date Errors", "0 invalid dates", "Recovered 2 incomplete date rows"],
            ["Missing Map Points", "897 events marked (0, 0)", "Flagged & replaced with city median"],
            ["Unlisted Areas", "939 events marked 'NSA'", "Preserved as an 'Unknown area' flag"],
        ],
        col_widths=[2.0, 2.0, 2.2], font_size=12.5
    )

    add_bullets_box(s3, 6.95, 1.3, 5.8, 5.3, "Important Data Privacy Rules", [
        ("Intersection-Only Locations", "To protect victims, Toronto Police rounds every location to the nearest street intersection—no exact addresses exist."),
        ("No Suspect or Weapon Info", "Public data hides whether a weapon was used, how many suspects were involved, or what item was stolen."),
        ("Clean Neighbourhood Map", "We used Toronto's updated 158-neighbourhood map and dropped older duplicate area columns."),
    ], bg=AMBER_BG, border_color=AMBER, heading_color=AMBER, font_size=14)

    set_notes(s3, "Explain that the dataset is very clean overall, and note the TPS privacy protections (intersection snapping and no suspect/weapon details)—which becomes important later when discussing accuracy.")

    # ------------------------------------------------------------
    # SLIDE 4: Temporal Patterns
    # ------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, BG_LIGHT)
    add_header(s4, "When Do Robberies Happen?", "Clear yearly shifts and strong evening / weekend peaks", 4)

    add_picture_fit(s4, os.path.join(FIG_DIR, "01_annual_robbery_trend.png"), 0.55, 1.3, 6.0, 4.0)
    add_picture_fit(s4, os.path.join(FIG_DIR, "04_hourly_robbery_pattern.png"), 6.75, 1.3, 6.0, 4.0)

    add_bullets_box(s4, 0.55, 5.45, 12.2, 1.5, "Key Time Takeaways", [
        ("Yearly Trend", "Robberies peaked in 2017 (3,214), dropped during COVID lockdowns (1,802 in 2021), and rebounded to 2,518 in 2024."),
        ("Peak Days & Hours", "Fridays and Saturdays see the most robberies; activity surges after 3 PM and peaks between 8 PM and 9 PM."),
    ], font_size=13.5)

    set_notes(s4, "Walk through the two charts briefly: 2017 peak, 2021 COVID drop, and the 8–9 PM evening surge.")

    # ------------------------------------------------------------
    # SLIDE 5: Geographic Hotspots
    # ------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, BG_LIGHT)
    add_header(s5, "Where Do Robberies Happen?", "Just 10 neighbourhoods account for 22% of all specified robberies", 5)

    add_picture_fit(s5, os.path.join(FIG_DIR, "06_top_10_neighbourhoods.png"), 0.55, 1.3, 6.0, 4.15)
    add_picture_fit(s5, os.path.join(FIG_DIR, "07_robbery_by_police_division.png"), 6.75, 1.3, 6.0, 4.15)

    add_bullets_box(s5, 0.55, 5.6, 12.2, 1.35, "Key Location Takeaways", [
        ("Downtown Concentration", "Moss Park (1,167) and Downtown Yonge East (1,013) lead Toronto; Division D51 records the highest volume (3,505)."),
    ], font_size=13.5)

    set_notes(s5, "Point out that location strongly concentrates in downtown Toronto (Moss Park, Yonge East, Division D51).")

    # ------------------------------------------------------------
    # SLIDE 6: Addressing Prof Feedback — Balancing the Offences
    # ------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, BG_LIGHT)
    add_header(s6, "Balancing Offence Classes (Professor Feedback)", "\"Check the highest occurrence per offence. It is not balanced — balance it.\"", 6)

    add_picture_fit(s6, os.path.join(FIG_DIR, "08_offence_class_imbalance_before_after.png"), 0.55, 1.25, 12.2, 3.75)

    add_bullets_box(s6, 0.55, 5.15, 5.95, 1.8, "1. What We Found", [
        ("Highest Offence", "Robbery - Mugging leads with 8,356 cases (25.5%)."),
        ("Lowest Offence", "Steal Firearm has only 2 cases (4,178× gap!)."),
        ("Clean Grouping", "Merged 5 rare types (<500 cases) into 'Other' -> 9 clear classes."),
    ], font_size=13)

    add_bullets_box(s6, 6.75, 5.15, 6.0, 1.8, "2. How We Balanced Fairly", [
        ("Split First (80/20)", "Locked away 20% (6,560 cases) as an untouched real-world test."),
        ("SMOTE on Training Only", "Balanced all 9 training classes to 6,685 examples each."),
        ("Honest Testing", "Test data was never touched, so scores reflect real life."),
    ], bg=GREEN_BG, border_color=GREEN, heading_color=GREEN, font_size=13)

    set_notes(s6, "Directly address the professor's feedback: Mugging is highest at 8,356, rare classes under 500 were grouped into Other, and SMOTE balanced only the training data.")

    # ------------------------------------------------------------
    # SLIDE 7: Information Used vs. Removed
    # ------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, BG_LIGHT)
    add_header(s7, "Selecting Fair, Meaningful Predictors", "Keeping only clues known when a robbery happens—zero data leakage", 7)

    add_picture_fit(s7, os.path.join(FIG_DIR, "09_feature_selection_importance.png"), 0.55, 1.3, 6.6, 5.6)

    add_bullets_box(s7, 7.35, 1.3, 5.4, 2.65, "What We Kept (23 Clues)", [
        ("When It Happened", "Year, month, day, weekday, hour, and weekend/time-of-day flags."),
        ("Where It Happened", "Premises (Outside, Commercial, House), venue type, neighbourhood, police division, and map coordinates."),
    ], bg=GREEN_BG, border_color=GREEN, heading_color=GREEN, font_size=13.5)

    add_bullets_box(s7, 7.35, 4.15, 5.4, 2.75, "What We Removed (And Why)", [
        ("Police Offence Codes", "Dropped because they directly reveal the answer (cheating / leakage)."),
        ("Report Timestamps & IDs", "Only known after police filing, not when the crime occurs."),
        ("Strongest Predictors", "Bank/Commercial venues, coordinates, and time of occurrence ranked #1."),
    ], bg=AMBER_BG, border_color=AMBER, heading_color=AMBER, font_size=13.5)

    set_notes(s7, "Explain simply: we kept time and location clues, removed police codes that would cheat, and found venue type and coordinates are the strongest predictors.")

    # ------------------------------------------------------------
    # SLIDE 8: Models Tested & Best Model
    # ------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8, BG_LIGHT)
    add_header(s8, "Comparing Models & Choosing the Winner", "Balancing fixed minority blind spots, and tuning boosted every model", 8)

    add_picture_fit(s8, os.path.join(FIG_DIR, "15_hyperparameter_tuning_comparison.png"), 0.55, 1.3, 6.2, 4.0)

    add_table_styled(
        s8, 6.95, 1.3, 5.8, 3.0,
        ["Model Tested", "Accuracy", "Macro F1", "ROC-AUC"],
        [
            ["HistGradientBoosting (SMOTE, Tuned)", "43.0%", "0.399", "0.803"],
            ["Random Forest (SMOTE, Tuned)", "42.6%", "0.395", "0.797"],
            ["Decision Tree (SMOTE, Tuned)", "39.1%", "0.382", "0.764"],
            ["Logistic Regression (Unbalanced)", "43.9%", "0.377", "0.800"],
            ["Logistic Regression (SMOTE, Tuned)", "33.4%", "0.352", "0.787"],
            ["Naive Majority Guess (Baseline)", "25.5%", "0.045", "0.500"],
        ],
        col_widths=[2.95, 0.95, 0.95, 0.95], font_size=11.5, highlight_first=True
    )

    add_bullets_box(s8, 6.95, 4.45, 5.8, 2.45, "Why HistGradientBoosting (SMOTE) Won", [
        ("Why Not Unbalanced LogReg?", "It got 0% on Purse Snatch by ignoring small classes."),
        ("Best Overall Balance", "Highest Macro F1 (0.399) and highest ROC-AUC (0.803) across all 9 offences."),
        ("Consistent Gains", "Tuning improved every single balanced model."),
    ], font_size=13)

    add_bullets_box(s8, 0.55, 5.45, 6.2, 1.45, "Why Balancing Mattered", [
        "Without balancing, models ignore smaller offences; SMOTE lifted rare-class detection across the board."
    ], bg=LIGHT_BLUE, border_color=BLUE, heading_color=BLUE, font_size=13)

    set_notes(s8, "Show how unbalanced Logistic Regression failed on Purse Snatch (0%), while HistGradientBoosting with SMOTE and tuning achieved the best balanced score and 0.803 ROC-AUC.")

    # ------------------------------------------------------------
    # SLIDE 9: Where the Model Excels vs. Overlaps
    # ------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, BG_LIGHT)
    add_header(s9, "Where the Model Excels vs. Overlaps", "Location-specific robberies are highly predictable; street robberies overlap", 9)

    add_picture_fit(s9, os.path.join(FIG_DIR, "12_best_model_confusion_matrix_detailed.png"), 0.55, 1.3, 6.1, 4.1)
    add_picture_fit(s9, os.path.join(FIG_DIR, "13_roc_curves_ovr.png"), 6.8, 1.3, 6.0, 4.1)

    add_bullets_box(s9, 0.55, 5.55, 12.2, 1.4, "What the Charts Show", [
        ("High Confidence Where Venue Defines Crime", "Financial Institutes (92% caught, 0.99 AUC), Businesses (87% caught, 0.95 AUC), and Home Invasions (0.96 AUC) separate cleanly."),
        ("Street Confusion", "Purse Snatch, Swarming, and Weapon robberies happen on the same streets at night, so they often overlap with Mugging."),
    ], font_size=13)

    set_notes(s9, "Point to the dark blue diagonal on Business and Financial Institute, and the top-left ROC curves reaching 0.95–0.99 AUC.")

    # ------------------------------------------------------------
    # SLIDE 10: Challenges & Why Accuracy Is 43% (Top-3 Is 80.5%)
    # ------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10, BG_LIGHT)
    add_header(s10, "Challenges & Why Top-1 Accuracy Is 43%", "Public data privacy limits—not model failure—explain the overlap on street crimes", 10)

    add_bullets_box(s10, 0.55, 1.3, 6.2, 5.55, "5 Reasons for 43% Top-1 (and 80.5% Top-3)", [
        ("1. Missing Crime Details", "Public data hides weapon type, number of suspects, and stolen items—the clues needed to tell Mugging, Swarming, and Purse Snatch apart."),
        ("2. Half of Robberies Happen Outdoors", "51% of cases happen on streets/roads where 6 different robbery types share identical times and places."),
        ("3. Multiple Tags per Event", "2,648 incidents originally had multiple offence labels, creating natural overlap."),
        ("4. 9 Choices vs. Yes/No", "Random guessing across 9 classes is only 11% (majority guess is 25%). Our 43% Top-1 is ~4× better than chance."),
        ("5. Fair Balancing Trade-Off", "SMOTE trades a few accuracy points on Mugging so smaller offences still get predicted—lifting Top-3 accuracy to 80.5%."),
    ], font_size=13)

    add_table_styled(
        s10, 6.95, 1.3, 5.8, 2.95,
        ["Location Setting", "Test Cases", "Accuracy"],
        [
            ["Commercial (Stores / Banks)", "1,810", "55.3%"],
            ["Other Venues", "226", "52.7%"],
            ["House", "235", "47.7%"],
            ["Outside (Street Overlap)", "3,356", "37.8%"],
            ["Apartment", "570", "32.6%"],
        ],
        col_widths=[2.9, 1.45, 1.45], font_size=12.5
    )

    add_bullets_box(s10, 6.95, 4.45, 5.8, 2.4, "Key Takeaway for Stakeholders", [
        ("Practical Solution", "Because street crimes share similar time/location patterns, our app shows the Top-3 most likely offence risks—capturing the true answer 80.5% of the time."),
    ], bg=GREEN_BG, border_color=GREEN, heading_color=GREEN, font_size=13.5)

    set_notes(s10, "This answers 'why is accuracy 43%?' clearly in plain language: missing weapon/suspect info, 51% outdoor street overlap (Commercial is 55% vs Outside 38%), and 80.5% Top-3 accuracy.")

    # ------------------------------------------------------------
    # SLIDE 11: Live Web App & API
    # ------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11, BG_LIGHT)
    add_header(s11, "Live Web Application & API Deployment", "From saved model to an easy-to-use Flask web tool and Postman API", 11)

    add_card(s11, 0.55, 1.3, 2.85, 1.55, "STEP 1", "Saved Model", "Best model saved & reloaded cleanly with pickle", value_color=NAVY)
    add_card(s11, 3.65, 1.3, 2.85, 1.55, "STEP 2", "Flask API", "Receives time & location, returns ranked risks", value_color=BLUE)
    add_card(s11, 6.75, 1.3, 2.85, 1.55, "STEP 3", "Web Dashboard", "Clean form, Top-3 cards & 9-class risk table", value_color=BLUE)
    add_card(s11, 9.85, 1.3, 2.9, 1.55, "STEP 4", "Tested Live", "80.5% Top-3 on 200 unseen test cases", value_color=GREEN)

    add_bullets_box(s11, 0.55, 3.15, 6.0, 3.65, "What Users Can Do in the Web App", [
        ("Enter Any Scenario", "Pick date, hour, venue type, and neighbourhood (coordinates auto-fill automatically)."),
        ("Load Unseen Test Cases", "Pull real police occurrences never seen during training and check Predicted vs. Actual offence."),
        ("See Full Risk Breakdown", "View the #1 prediction, Top-3 likelihood cards, and all 9 offence probabilities."),
    ], font_size=13.5)

    add_bullets_box(s11, 6.75, 3.15, 6.0, 3.65, "Verified API & Postman Testing", [
        ("Postman Ready", "Built-in JSON preview lets anyone copy-paste requests straight into Postman."),
        ("Batch Testing", "Tested 200 unseen robberies in one call: 43.5% Top-1 and 80.5% Top-3 accuracy."),
        ("Input Protection", "Bad dates, invalid hours, or out-of-city coordinates are caught cleanly with clear messages."),
    ], bg=GREEN_BG, border_color=GREEN, heading_color=GREEN, font_size=13.5)

    set_notes(s11, "Walk through how the user interacts with the web app and Postman API without getting bogged down in code.")

    # ------------------------------------------------------------
    # SLIDE 12: Live Demo & Team Split
    # ------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12, BG_LIGHT)
    add_header(s12, "Live Demo & Conclusion", "Ready to demonstrate the web UI and Postman API live", 12)

    add_bullets_box(s12, 0.55, 1.3, 6.0, 3.3, "Live Demo Flow", [
        ("1. Commercial / Bank Case", "Show high-confidence (~85–97%) exact match on an unseen test case."),
        ("2. Outdoor Street Case", "Show how Top-3 risk ranking captures overlapping street crimes."),
        ("3. Custom Scenario + Postman", "Test a new scenario in the UI and send the JSON request in Postman."),
    ], font_size=13.5)

    add_bullets_box(s12, 6.75, 1.3, 6.0, 3.3, "Project Summary", [
        ("Balanced Fairly", "Solved class imbalance (Mugging 8,356 vs rare types) without data leakage."),
        ("Honest Evaluation", "Proved 0.80 ROC-AUC and 80.5% Top-3 accuracy on unseen real data."),
        ("Complete Product", "Delivered full pipeline, Flask API, web frontend, Postman suite & report."),
    ], bg=LIGHT_BLUE, border_color=BLUE, heading_color=BLUE, font_size=13.5)

    add_table_styled(
        s12, 0.55, 4.85, 12.2, 2.0,
        ["Team Presentation Split", "Slides", "Focus"],
        [
            ["Member 1", "Slides 1–2", "Problem statement, stakeholders & headline results"],
            ["Member 2", "Slides 3–5", "Dataset quality, privacy limits, time & location hotspots"],
            ["Member 3", "Slides 6–7", "Prof feedback (SMOTE balancing) & fair feature selection"],
            ["Member 4", "Slides 8–9", "Model comparison, tuning winner & confusion matrix / ROC"],
            ["Member 5", "Slides 10–12", "Why accuracy is 43% (80.5% Top-3), Flask UI & live Postman demo"],
        ],
        col_widths=[2.2, 1.6, 8.4], font_size=11.5
    )

    set_notes(s12, "Thank the class and professor, then switch to the live browser window at http://127.0.0.1:5000 and Postman for the live demo.")

    prs.save(PPTX_PATH)
    print(f"Clean presentation saved successfully: {PPTX_PATH}")


if __name__ == "__main__":
    build_presentation()
