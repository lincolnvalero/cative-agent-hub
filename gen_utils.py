#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Utilidades compartilhadas para geracao dos PDFs de metodologia."""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT

W, H = A4

# Paleta principal
DARK    = colors.HexColor('#1a1a2e')
NAVY    = colors.HexColor('#16213e')
BLUE    = colors.HexColor('#0f3460')
RED     = colors.HexColor('#e94560')
GOLD    = colors.HexColor('#f5a623')
LIGHT   = colors.HexColor('#f0f4f8')
GREY    = colors.HexColor('#8895a7')
GREEN   = colors.HexColor('#27ae60')
PURPLE  = colors.HexColor('#6c5ce7')
TEAL    = colors.HexColor('#00cec9')
ORANGE  = colors.HexColor('#e17055')
WHITE   = colors.white
BLACK   = colors.black

# Paletas por doc
COPY_BG   = colors.HexColor('#2c3e50')
COPY_ACC  = colors.HexColor('#e74c3c')
SOC_BG    = colors.HexColor('#1a0533')
SOC_ACC   = colors.HexColor('#a855f7')
COMP_BG   = colors.HexColor('#0d1b2a')

CW = W - 2*cm  # coluna util

def styles():
    base = getSampleStyleSheet()
    return {
        'cover_title': ParagraphStyle('ct', fontName='Helvetica-Bold', fontSize=30,
            leading=38, textColor=WHITE, alignment=TA_CENTER, spaceAfter=10),
        'cover_sub': ParagraphStyle('cs', fontName='Helvetica', fontSize=13,
            leading=18, textColor=GOLD, alignment=TA_CENTER, spaceAfter=6),
        'cover_meta': ParagraphStyle('cm', fontName='Helvetica', fontSize=10,
            leading=14, textColor=WHITE, alignment=TA_CENTER),
        'h1': ParagraphStyle('h1', fontName='Helvetica-Bold', fontSize=18,
            leading=24, textColor=WHITE, spaceBefore=4, spaceAfter=4,
            backColor=BLUE, leftIndent=0, borderPad=8),
        'h2': ParagraphStyle('h2', fontName='Helvetica-Bold', fontSize=13,
            leading=18, textColor=BLUE, spaceBefore=12, spaceAfter=5),
        'h3': ParagraphStyle('h3', fontName='Helvetica-Bold', fontSize=11,
            leading=15, textColor=DARK, spaceBefore=8, spaceAfter=3),
        'body': ParagraphStyle('body', fontName='Helvetica', fontSize=10,
            leading=15, textColor=DARK, spaceBefore=3, spaceAfter=3,
            alignment=TA_JUSTIFY),
        'bullet': ParagraphStyle('bul', fontName='Helvetica', fontSize=10,
            leading=15, textColor=DARK, leftIndent=16, spaceBefore=2, spaceAfter=2),
        'bullet2': ParagraphStyle('bul2', fontName='Helvetica', fontSize=9.5,
            leading=14, textColor=DARK, leftIndent=32, spaceBefore=1, spaceAfter=1),
        'quote': ParagraphStyle('qt', fontName='Helvetica-Oblique', fontSize=11,
            leading=17, textColor=BLUE, leftIndent=20, rightIndent=20,
            spaceBefore=8, spaceAfter=8, alignment=TA_JUSTIFY),
        'tag': ParagraphStyle('tag', fontName='Helvetica-Bold', fontSize=9,
            leading=13, textColor=WHITE, alignment=TA_CENTER),
        'small': ParagraphStyle('sm', fontName='Helvetica', fontSize=8.5,
            leading=12, textColor=GREY, alignment=TA_CENTER),
        'th': ParagraphStyle('th', fontName='Helvetica-Bold', fontSize=9,
            leading=13, textColor=WHITE, alignment=TA_CENTER),
        'td': ParagraphStyle('td', fontName='Helvetica', fontSize=9,
            leading=13, textColor=DARK, alignment=TA_LEFT),
        'tdc': ParagraphStyle('tdc', fontName='Helvetica', fontSize=9,
            leading=13, textColor=DARK, alignment=TA_CENTER),
        'tdb': ParagraphStyle('tdb', fontName='Helvetica-Bold', fontSize=9,
            leading=13, textColor=DARK, alignment=TA_LEFT),
        'ad_hook': ParagraphStyle('ah', fontName='Helvetica-Bold', fontSize=13,
            leading=18, textColor=RED, spaceBefore=5, spaceAfter=3),
        'ad_body': ParagraphStyle('ab', fontName='Helvetica', fontSize=10,
            leading=15, textColor=DARK, alignment=TA_JUSTIFY),
        'ad_cta': ParagraphStyle('ac', fontName='Helvetica-Bold', fontSize=11,
            leading=16, textColor=GREEN, spaceBefore=4),
        'section_label': ParagraphStyle('sl', fontName='Helvetica-Bold', fontSize=8,
            leading=12, textColor=RED, spaceBefore=14, spaceAfter=2),
        'highlight': ParagraphStyle('hl', fontName='Helvetica-Bold', fontSize=11,
            leading=16, textColor=DARK, backColor=GOLD, borderPad=8, alignment=TA_CENTER),
        'footer': ParagraphStyle('ft', fontName='Helvetica', fontSize=8,
            leading=12, textColor=GREY, alignment=TA_CENTER),
    }

S = styles()

def sp(h=8):  return Spacer(1, h)
def hr(c=BLUE, t=1.2): return HRFlowable(width='100%', thickness=t, color=c, spaceBefore=4, spaceAfter=4)
def pb(): return PageBreak()

def h1(txt, bg=BLUE, fg=WHITE):
    st = ParagraphStyle('xh1', parent=S['h1'], textColor=fg, backColor=bg)
    data = [[Paragraph(txt, st)]]
    t = Table(data, colWidths=[CW])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('TOPPADDING', (0,0), (-1,-1), 10), ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 14), ('RIGHTPADDING', (0,0), (-1,-1), 14),
    ]))
    return KeepTogether([t, sp(6)])

def h2(txt, c=BLUE):
    return Paragraph(txt, ParagraphStyle('xh2', parent=S['h2'], textColor=c))

def h3(txt, c=DARK):
    return Paragraph(txt, ParagraphStyle('xh3', parent=S['h3'], textColor=c))

def body(txt): return Paragraph(txt, S['body'])
def bul(txt):  return Paragraph(f'<bullet>&bull;</bullet> {txt}', S['bullet'])
def bul2(txt): return Paragraph(f'<bullet>-</bullet> {txt}', S['bullet2'])
def qt(txt):   return Paragraph(f'<i>"{txt}"</i>', S['quote'])

def colored_box(txt, bg=BLUE, fg=WHITE):
    st = ParagraphStyle('cb', fontName='Helvetica-Bold', fontSize=10,
        leading=15, textColor=fg, alignment=TA_CENTER)
    data = [[Paragraph(txt, st)]]
    t = Table(data, colWidths=[CW])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('TOPPADDING', (0,0), (-1,-1), 10), ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 16), ('RIGHTPADDING', (0,0), (-1,-1), 16),
    ]))
    return KeepTogether([t, sp(8)])

def info_box(title, items, bg=LIGHT, title_bg=BLUE, title_fg=WHITE):
    rows = [[Paragraph(title, ParagraphStyle('ibt', fontName='Helvetica-Bold',
        fontSize=10, textColor=title_fg, leading=14))]]
    for it in items:
        rows.append([Paragraph(f'• {it}', S['bullet'])])
    t = Table(rows, colWidths=[CW])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('BACKGROUND', (0,0), (-1,0), title_bg),
        ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 12), ('RIGHTPADDING', (0,0), (-1,-1), 12),
    ]))
    return KeepTogether([t, sp(8)])

def two_col(l_title, l_items, r_title, r_items, l_bg=LIGHT, r_bg=colors.HexColor('#e8f4fd')):
    hw = CW / 2 - 3
    def col(title, items, bg):
        rows = [[Paragraph(title, S['h3'])]]
        for it in items:
            rows.append([Paragraph(f'• {it}', S['bullet'])])
        t = Table(rows, colWidths=[hw])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), bg),
            ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING', (0,0), (-1,-1), 10), ('RIGHTPADDING', (0,0), (-1,-1), 10),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ]))
        return t
    outer = Table([[col(l_title, l_items, l_bg), col(r_title, r_items, r_bg)]], colWidths=[hw+3, hw+3])
    outer.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP'), ('LEFTPADDING', (0,0), (-1,-1), 0), ('RIGHTPADDING', (0,0), (-1,-1), 0)]))
    return KeepTogether([outer, sp(8)])

def cover_page(story, title, subtitle, version, badge, bg=DARK, acc=RED):
    data = [
        [Paragraph('&nbsp;', S['cover_meta'])],
        [Paragraph('&nbsp;', S['cover_meta'])],
        [Paragraph('&nbsp;', S['cover_meta'])],
        [Paragraph(title, S['cover_title'])],
        [Paragraph(subtitle, S['cover_sub'])],
        [Paragraph('&nbsp;', S['cover_meta'])],
        [Paragraph(badge, ParagraphStyle('badg', fontName='Helvetica-Bold', fontSize=10,
            textColor=acc, leading=16, alignment=TA_CENTER,
            backColor=colors.HexColor('#ffffff22'), borderPad=6))],
        [Paragraph(version, S['cover_meta'])],
        [Paragraph('Cative Intelligence Hub  |  Powered by Squads AIOS', S['cover_meta'])],
        [Paragraph('&nbsp;', S['cover_meta'])],
        [Paragraph('&nbsp;', S['cover_meta'])],
    ]
    t = Table(data, colWidths=[CW])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('TOPPADDING', (0,0), (-1,-1), 14), ('BOTTOMPADDING', (0,0), (-1,-1), 14),
        ('LEFTPADDING', (0,0), (-1,-1), 20), ('RIGHTPADDING', (0,0), (-1,-1), 20),
        ('LINEBELOW', (0,4), (-1,4), 2.5, acc),
        ('LINEABOVE', (0,6), (-1,6), 0.5, colors.HexColor('#ffffff44')),
    ]))
    story.append(t)
    story.append(pb())

def make_doc(path, title=''):
    return SimpleDocTemplate(path, pagesize=A4,
        leftMargin=cm, rightMargin=cm, topMargin=cm, bottomMargin=cm,
        title=title, author='Cative Intelligence Hub')
