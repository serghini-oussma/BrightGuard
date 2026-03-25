# -*- coding: utf-8 -*-
"""
Generateur de rapports PDF avec ReportLab
"""

import io
import logging
from datetime import datetime
from pathlib import Path
from django.conf import settings
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

logger = logging.getLogger(__name__)

# ── Couleurs ────────────────────────────────────────────────────────────────
COLOR_PRIMARY   = colors.HexColor('#1a6fc4')
COLOR_HEADER_BG = colors.HexColor('#1a6fc4')
COLOR_ROW_LABEL = colors.HexColor('#dce8f8')
COLOR_SUCCESS   = colors.HexColor('#28A745')
COLOR_WARNING   = colors.HexColor('#FFB347')
COLOR_DANGER    = colors.HexColor('#DC3545')
COLOR_CRITICAL  = colors.HexColor('#8B0000')

LOGO_PATH = Path(settings.BASE_DIR) / 'dashboard' / 'static' / 'images' / 'logoBG.jpg'


def get_urgence_color(urgence):
    u = urgence.lower()
    if u == 'basse':    return COLOR_SUCCESS
    if u == 'moyenne':  return COLOR_WARNING
    if u == 'haute':    return COLOR_DANGER
    if u == 'critique': return COLOR_CRITICAL
    return colors.black


def etat_label(etat):
    mapping = {
        'clean':             'Propre',
        'dusty':             'Poussi&#233;reux',
        'bird_drop':         "Fiente d'oiseau",
        'snow_covered':      'Recouvert de neige',
        'electrical_damage': 'Dam. &#201;lectrique',
        'physical_damage':   'Dam. Physique',
    }
    return mapping.get(etat.lower(), etat.replace('_', ' ').title())


def safe(text):
    """Encode uniquement & pour eviter les conflits XML, garde les balises HTML intactes."""
    # On ne traite que le & non suivi d'un # ou de lettres (vrai & non-entite)
    import re
    # Remplace & bruts (pas encore des entites) par &amp;
    result = re.sub(r'&(?!#?\w+;)', '&amp;', str(text))
    # Remplace accents unicode par entites HTML compatibles Helvetica (WinAnsi)
    result = (result
        .replace('\u00e9', '&#233;').replace('\u00e8', '&#232;')
        .replace('\u00ea', '&#234;').replace('\u00eb', '&#235;')
        .replace('\u00e0', '&#224;').replace('\u00e2', '&#226;')
        .replace('\u00f4', '&#244;').replace('\u00fb', '&#251;')
        .replace('\u00f9', '&#249;').replace('\u00ee', '&#238;')
        .replace('\u00e7', '&#231;').replace('\u00c9', '&#201;')
        .replace('\u00c0', '&#192;').replace('\u00c7', '&#199;')
        .replace('\u20ac', '&#8364;')
        # Apostrophes/tirets typographiques -> ASCII simple
        .replace('\u2019', "'").replace('\u2018', "'")
        .replace('\u2014', ' - ').replace('\u2013', ' - ')
    )
    return result


def p(text, style):
    """Cree un Paragraph ReportLab avec encodage securise."""
    return Paragraph(safe(text), style)


def generate_pdf_report(analysis_id, analysis_data):
    """
    Genere un rapport PDF compact sur une seule page A4.
    """
    try:
        pdf_buffer = io.BytesIO()

        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=A4,
            rightMargin=0.65 * inch,
            leftMargin=0.65 * inch,
            topMargin=0.50 * inch,
            bottomMargin=0.50 * inch,
            title="Rapport d'Analyse BrightGuard"
        )

        page_width = A4[0] - 1.30 * inch
        styles = getSampleStyleSheet()
        story = []

        # ── 1. EN-TETE : logo gauche + titre droit ──────────────────────────
        logo_cell = ''
        if LOGO_PATH.exists():
            logo_cell = Image(str(LOGO_PATH), width=1.5 * inch, height=0.9 * inch)

        title_style = ParagraphStyle(
            'hdr', parent=styles['Normal'],
            fontSize=16, fontName='Helvetica-Bold',
            textColor=colors.HexColor('#1a6fc4'),
            leading=20, alignment=TA_LEFT
        )

        subtitle_para = Paragraph(
            "Rapport d'Analyse &mdash; Panneaux Solaires",
            title_style
        )

        header_table = Table(
            [[logo_cell, subtitle_para]],
            colWidths=[1.65 * inch, page_width - 1.65 * inch]
        )
        header_table.setStyle(TableStyle([
            ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING',   (0, 0), (-1, -1), 6),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
            ('TOPPADDING',    (0, 0), (-1, -1), 0),
        ]))
        story.append(header_table)

        # Ligne separatrice
        sep = Table([['']], colWidths=[page_width])
        sep.setStyle(TableStyle([
            ('LINEBELOW',     (0, 0), (-1, -1), 1.5, COLOR_PRIMARY),
            ('TOPPADDING',    (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ]))
        story.append(sep)
        story.append(Spacer(1, 0.13 * inch))

        # ── 2. PHOTO ────────────────────────────────────────────────────────
        photo_path = analysis_data.get('photo_path', '')
        if photo_path:
            try:
                full = Path(settings.MEDIA_ROOT) / photo_path
                if full.exists():
                    # Label "Photo du Panneau"
                    photo_label_style = ParagraphStyle(
                        'photo_lbl', parent=styles['Normal'],
                        fontSize=11, fontName='Helvetica-Bold',
                        textColor=COLOR_PRIMARY,
                        spaceAfter=4
                    )
                    story.append(Paragraph("Photo du Panneau", photo_label_style))
                    img = Image(str(full), width=page_width, height=3.0 * inch)
                    img.hAlign = 'CENTER'
                    story.append(img)
                    story.append(Spacer(1, 0.14 * inch))
            except Exception as e:
                logger.warning(f"Photo non inseree: {e}")

        # ── 3. TABLEAU COMPLET ───────────────────────────────────────────────
        date_str = analysis_data.get('date', datetime.now().isoformat())
        if 'T' in date_str:
            date_fmt = datetime.fromisoformat(date_str).strftime('%d/%m/%Y  %H:%M')
        else:
            date_fmt = date_str

        etat      = analysis_data.get('etat', 'Inconnu')
        confiance = analysis_data.get('confiance', 0)
        urgence   = analysis_data.get('urgence', 'Inconnu')
        cout      = analysis_data.get('cout', 0)
        perte     = analysis_data.get('perte_energie', 0)
        conseil   = analysis_data.get('conseil', '-')
        user_full = analysis_data.get('user_full_name', '')
        user_email = analysis_data.get('user_email', '')

        conf_str = (f"{confiance:.1f}%"
                    if isinstance(confiance, (int, float)) else f"{confiance}%")

        lbl = ParagraphStyle('lbl', parent=styles['Normal'],
                             fontSize=10, fontName='Helvetica-Bold',
                             textColor=colors.HexColor('#1a3a5c'))
        val = ParagraphStyle('val', parent=styles['Normal'],
                             fontSize=10, fontName='Helvetica')
        th  = ParagraphStyle('th', parent=styles['Normal'],
                             fontSize=10, fontName='Helvetica-Bold',
                             alignment=TA_CENTER)

        rows = [
            [Paragraph('<font color="white">Champ</font>', th),
             Paragraph('<font color="white">Valeur</font>', th)],
            [p('ID Analyse',            lbl), p(str(analysis_id),       val)],
            [p('Date',                  lbl), p(date_fmt,                val)],
            [p('Nom complet',           lbl), p(user_full or '-',         val)],
            [p('Email',                 lbl), p(user_email or '-',        val)],
            [p('&#201;tat du Panneau',  lbl), p(etat_label(etat),        val)],
            [p('Confiance',             lbl), p(conf_str,                val)],
            [p('Co&#251;t de R&#233;paration', lbl), p(f"{cout} EUR",   val)],
            [p("Perte d'&#201;nergie",  lbl), p(f"{perte}%",             val)],
            [p("Niveau d'Urgence",      lbl), p(urgence.upper(),          val)],
            [p("Conseil d'Action",      lbl), p(conseil,                  val)],
        ]

        col_l = 2.1 * inch
        col_r = page_width - col_l

        tbl = Table(rows, colWidths=[col_l, col_r])
        urgence_color = get_urgence_color(urgence)

        tbl.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, 0),  COLOR_HEADER_BG),
            ('TEXTCOLOR',     (0, 0), (-1, 0),  colors.white),
            ('BACKGROUND',    (0, 1), (0, -1),  COLOR_ROW_LABEL),
            ('ROWBACKGROUNDS',(1, 1), (1, -1),
             [colors.white, colors.HexColor('#f0f6ff')]),
            ('BACKGROUND',    (1, 7), (1, 7),   urgence_color),
            ('TEXTCOLOR',     (1, 7), (1, 7),   colors.white),
            ('FONTNAME',      (1, 7), (1, 7),   'Helvetica-Bold'),
            ('GRID',          (0, 0), (-1, -1), 0.5, colors.HexColor('#b0c8e8')),
            ('ALIGN',         (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING',    (0, 0), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
            ('LEFTPADDING',   (0, 0), (-1, -1), 10),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
        ]))

        story.append(tbl)

        # ── Build ─────────────────────────────────────────────────────────
        doc.build(story)
        pdf_buffer.seek(0)
        logger.info(f"PDF genere: {analysis_id}")
        return pdf_buffer

    except Exception as e:
        logger.error(f"Erreur generation PDF: {str(e)}", exc_info=True)
        raise

