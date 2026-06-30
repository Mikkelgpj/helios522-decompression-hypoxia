"""
Generate TECHNIQUES_REFERENCE.pdf for Program K — Helios Airways 522 (2005):
gradual decompression and hypoxia. Same six-lens teaching format as Programs
A, B, C, E, H. Themed in the HELIOS livery palette (navy / gold / orange).
A respectful, educational reconstruction of a fatal accident.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, HRFlowable, KeepTogether,
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfgen import canvas as rl_canvas
import os

# ── HELIOS palette (Helios Airways livery: navy / gold / orange) ─────────────
C_ACCENT  = colors.HexColor('#0B2A6B')   # navy — title blue (primary heading)
C_ACCENT2 = colors.HexColor('#1C6DD0')   # mid blue — sub-headings
C_ACCENT3 = colors.HexColor('#B86A0E')   # dark amber — labels / callout border
C_GOLD    = colors.HexColor('#F6A800')   # sun gold
C_BOX_BG  = colors.HexColor('#EAF0FA')   # very light blue for callout boxes
C_CODE_BG = colors.HexColor('#F4F4F6')
C_RULE    = colors.HexColor('#B9C9E6')
C_DARK    = colors.HexColor('#1A1A1A')
C_MID     = colors.HexColor('#454B60')
C_LIGHT   = colors.HexColor('#8A8A8A')
WHITE     = colors.white

W, H = A4
ML = MR = 22 * mm
MT = MB = 18 * mm
TW = W - ML - MR

OUT = os.path.join(os.path.dirname(__file__), 'TECHNIQUES_REFERENCE.pdf')


def rule(color = C_RULE, width = TW, thickness = 0.8):
    return HRFlowable(width = width, thickness = thickness, color = color, spaceAfter = 4)


def _s(name, **kw):
    return ParagraphStyle(name, **kw)


TITLE_TAG  = _s('TitleTag',  fontName = 'Helvetica',      fontSize = 9,   leading = 12,
                textColor = C_ACCENT3, letterSpacing = 2, alignment = TA_LEFT)
TITLE_MAIN = _s('TitleMain', fontName = 'Helvetica-Bold', fontSize = 33,  leading = 39,
                textColor = C_DARK, alignment = TA_LEFT)
TITLE_SUB  = _s('TitleSub',  fontName = 'Helvetica',      fontSize = 13,  leading = 19,
                textColor = C_MID, alignment = TA_LEFT)
PART_HEAD  = _s('PartHead',  fontName = 'Helvetica-Bold', fontSize = 22,  leading = 28,
                textColor = C_ACCENT, spaceBefore = 16, spaceAfter = 4)
SEC_HEAD   = _s('SecHead',   fontName = 'Helvetica-Bold', fontSize = 14,  leading = 19,
                textColor = C_ACCENT, spaceBefore = 14, spaceAfter = 3)
SUB_HEAD   = _s('SubHead',   fontName = 'Helvetica-Bold', fontSize = 11,  leading = 15,
                textColor = C_ACCENT2, spaceBefore = 8, spaceAfter = 2)
BODY       = _s('Body',      fontName = 'Helvetica',      fontSize = 10,  leading = 15,
                textColor = C_DARK, alignment = TA_JUSTIFY, spaceAfter = 6)
BODY_SMALL = _s('BodySmall', fontName = 'Helvetica',      fontSize = 9,   leading = 13,
                textColor = C_MID, alignment = TA_JUSTIFY)
CODE       = _s('Code',      fontName = 'Courier',        fontSize = 8.5, leading = 12,
                textColor = C_DARK, backColor = C_CODE_BG,
                leftIndent = 8, rightIndent = 8, spaceBefore = 4, spaceAfter = 4)
BULLET     = _s('Bullet',    fontName = 'Helvetica',      fontSize = 10,  leading = 15,
                textColor = C_DARK, leftIndent = 14, firstLineIndent = -8, spaceAfter = 3)
TOC_PART   = _s('TocPart',   fontName = 'Helvetica-Bold', fontSize = 11,  leading = 16,
                textColor = C_ACCENT, spaceBefore = 6)
TOC_SEC    = _s('TocSec',    fontName = 'Helvetica',      fontSize = 9,   leading = 13,
                textColor = C_MID, leftIndent = 12)


def callout(paragraphs, bg = C_BOX_BG, border = C_ACCENT3, label = None):
    content = []
    if label:
        content.append(Paragraph(f'<font color="#{border.hexval()[2:]}"><b>{label}</b></font>', BODY_SMALL))
        content.append(Spacer(1, 4))
    content.extend(paragraphs)
    t = Table([[content]], colWidths = [TW - 4])
    t.setStyle(TableStyle([
        ('BACKGROUND',   (0, 0), (-1, -1), bg),
        ('LEFTPADDING',  (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING',   (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING',(0, 0), (-1, -1), 8),
        ('LINEBEFORE',   (0, 0), (0, -1), 3, border),
        ('ROWBACKGROUNDS',(0, 0), (-1, -1), [bg]),
    ]))
    return t


LENS_COLORS = {
    'What it is':           '#1A1A1A',
    'The math':             '#0B2A6B',
    'Why we used it':       '#1C6DD0',
    'Intuition / example':  '#B86A0E',
    'Pitfall':              '#A02020',
    'Where else to use it': '#1A6E7A',
}


def lens(label, text):
    col = LENS_COLORS.get(label, '#333333')
    return Paragraph(f'<font color="{col}"><b>{label}.</b></font>  {text}', BODY)


def b(text):    return f'<b>{text}</b>'
def i(text):    return f'<i>{text}</i>'
def code(text): return f'<font face="Courier" size="9">{text}</font>'


class NumberedCanvas(rl_canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer()
            super().showPage()
        super().save()

    def _draw_footer(self):
        pg = self._pageNumber
        if pg == 1:
            return
        self.saveState()
        self.setStrokeColor(C_RULE)
        self.setLineWidth(0.5)
        self.line(ML, MB - 2 * mm, W - MR, MB - 2 * mm)
        self.setFont('Helvetica', 8)
        self.setFillColor(C_LIGHT)
        self.drawString(ML, MB - 8 * mm, 'Author: Mikkel Peluffo Johansen')
        self.drawCentredString(W / 2, MB - 8 * mm, 'Techniques Reference — Program K')
        self.drawRightString(W - MR, MB - 8 * mm, f'Page {pg}')
        self.restoreState()


story = []
sp = lambda n = 8: Spacer(1, n)

# ════════════════════════════════════════════════════════════════════════════
# COVER
# ════════════════════════════════════════════════════════════════════════════
story.append(sp(40))
story.append(Paragraph('TECHNIQUES REFERENCE  ·  PROGRAM K', TITLE_TAG))
story.append(sp(10))
story.append(rule(C_ACCENT, thickness = 2))
story.append(sp(6))
story.append(Paragraph('Helios Airways 522<br/>Decompression &amp; Hypoxia', TITLE_MAIN))
story.append(sp(14))
story.append(Paragraph(
    'An in-depth, respectful reconstruction of a 2005 aviation accident — the '
    'cabin-pressurization physics, the hypoxia physiology, the human-factors model '
    'of the misread warning, and the "ghost flight" dynamics after crew '
    f'incapacitation — every method explained from plain language, through the '
    f'mathematics, to {i("why")} it was the right tool.',
    TITLE_SUB))
story.append(sp(24))

mission_body = [
    Paragraph('THE MISSION', _s('MLabel', fontName = 'Helvetica-Bold', fontSize = 8,
                                letterSpacing = 1.5, textColor = C_ACCENT3)),
    sp(5),
    Paragraph(
        f'On 14 August 2005, a Boeing 737 climbed with its pressurization system '
        f'mis-set to MANUAL. The cabin never pressurized, the crew were '
        f'{b("silently incapacitated by hypoxia")}, and the aircraft flew on '
        f'autopilot until fuel exhaustion. Using only public-domain physics and the '
        f'accident report\'s timeline, reconstruct {b("how the cabin altitude rose")}, '
        f'{b("when consciousness was lost")}, why the warning was misread, and how '
        f'the flight ended — and surface it as an interactive playback.',
        _s('MBody', fontName = 'Helvetica', fontSize = 11, leading = 17, textColor = C_DARK)),
]
story.append(callout(mission_body, bg = C_BOX_BG, border = C_ACCENT))
story.append(sp(16))

story.append(Paragraph(
    '<i>In memory of the 121 people aboard Flight 522. This is an educational '
    'engineering reconstruction from published findings, not an operational or '
    'investigative document.</i>',
    _s('Disc', fontName = 'Helvetica-Oblique', fontSize = 8.5, leading = 12, textColor = C_LIGHT)))
story.append(sp(30))

cover_footer = Table([
    [Paragraph('Author: <b>Mikkel Peluffo Johansen</b>', BODY_SMALL),
     Paragraph('A 6-week research-flavoured project', _s('CF2', fontName = 'Helvetica',
               fontSize = 9, textColor = C_LIGHT, alignment = TA_CENTER)),
     Paragraph('First edition', _s('CF3', fontName = 'Helvetica', fontSize = 9,
               textColor = C_LIGHT, alignment = TA_LEFT))]
], colWidths = [TW * 0.4, TW * 0.35, TW * 0.25])
cover_footer.setStyle(TableStyle([
    ('LINEABOVE', (0, 0), (-1, 0), 0.5, C_RULE),
    ('TOPPADDING', (0, 0), (-1, -1), 8),
    ('LEFTPADDING', (0, 0), (0, -1), 0),
    ('RIGHTPADDING', (-1, 0), (-1, -1), 0),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
]))
story.append(cover_footer)
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# ORIENTATION
# ════════════════════════════════════════════════════════════════════════════
story.append(sp(6))
story.append(Paragraph('ORIENTATION', _s('OTag', fontName = 'Helvetica-Bold', fontSize = 8,
                       letterSpacing = 2, textColor = C_ACCENT3)))
story.append(Paragraph('How to read this document', SEC_HEAD))
story.append(rule())
story.append(sp(4))
story.append(Paragraph(
    f'This is a {b("teaching reference")}, not a code dump — a companion to the '
    f'Program A, B, C, E and H references, built in the same six-lens style. '
    f'Program K is a {b("case study")}: it reuses the oxygen physiology of Program H '
    f'and the standard atmosphere of Program B, and applies them to a single, '
    f'documented event. It is as much about {i("human factors")} and honest '
    f'reconstruction as about equations. Each technique is dissected through six '
    f'colour-coded lenses:', BODY))
story.append(sp(8))

lens_rows = [
    [Paragraph('<font color="#1A1A1A">●</font>  <b>What it is</b>', BODY),
     Paragraph('<font color="#0B2A6B">●</font>  <b>The math</b>', BODY)],
    [Paragraph('A plain-language definition.', BODY_SMALL),
     Paragraph('The formula, every symbol named.', BODY_SMALL)],
    [Paragraph('<font color="#1C6DD0">●</font>  <b>Why we used it</b>', BODY),
     Paragraph('<font color="#B86A0E">●</font>  <b>Intuition / example</b>', BODY)],
    [Paragraph('The specific problem it solved.', BODY_SMALL),
     Paragraph('A concrete number or analogy.', BODY_SMALL)],
    [Paragraph('<font color="#A02020">●</font>  <b>Pitfall</b>', BODY),
     Paragraph('<font color="#1A6E7A">●</font>  <b>Where else to use it</b>', BODY)],
    [Paragraph('What breaks, and how to avoid it.', BODY_SMALL),
     Paragraph('Transfer to future projects.', BODY_SMALL)],
]
lens_table = Table(lens_rows, colWidths = [TW * 0.5, TW * 0.5])
lens_table.setStyle(TableStyle([
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('LEFTPADDING', (0, 0), (-1, -1), 4),
    ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
]))
story.append(lens_table)
story.append(sp(14))


def pill(txt, bg = colors.HexColor('#DCE6F6')):
    t = Table([[Paragraph(txt, _s('P', fontName = 'Helvetica-Bold', fontSize = 8,
                textColor = C_DARK, alignment = TA_CENTER))]], colWidths = [30 * mm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), bg),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        ('BOX', (0, 0), (-1, -1), 0.5, C_ACCENT2),
        ('ROUNDEDCORNERS', [3]),
    ]))
    return t


def arr():
    return Paragraph('→', _s('A2', fontName = 'Helvetica', fontSize = 11,
                     textColor = C_MID, alignment = TA_CENTER))


pills = [pill('Aircraft\naltitude'), arr(), pill('Cabin\npressurization'), arr(),
         pill('Hypoxia\n(SpO2)'), arr(), pill('Cognition\n+ warning'), arr(),
         pill('Ghost flight\n+ fuel out')]
cws = [30 * mm, 7 * mm, 30 * mm, 7 * mm, 28 * mm, 7 * mm, 28 * mm, 7 * mm, 30 * mm]
pipe = Table([pills], colWidths = cws)
pipe.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                          ('LEFTPADDING', (0, 0), (-1, -1), 0),
                          ('RIGHTPADDING', (0, 0), (-1, -1), 0)]))
pipe_box = [
    Paragraph('The incident as one pipeline', _s('PLbl', fontName = 'Helvetica-Bold',
              fontSize = 10, textColor = C_ACCENT3)),
    sp(4),
    Paragraph('Each stage feeds the next, from the climb to the final minutes:', BODY_SMALL),
    sp(8), pipe,
]
story.append(callout(pipe_box, bg = C_BOX_BG, border = C_ACCENT3))
story.append(sp(14))

toc_data = [
    ('I', 'Reconstructing the timeline',
     ['1.1 The accident-report timeline']),
    ('II', 'Cabin pressurization dynamics',
     ['2.1 The standard atmosphere', '2.2 Inverting pressure to altitude',
      '2.3 Pressurization modes & the outflow valve']),
    ('III', 'Hypoxia onset',
     ['3.1 The oxygen dissociation curve', '3.2 SpO2 vs cabin altitude',
      '3.3 Cognitive capacity']),
    ('IV', 'The warning misinterpretation',
     ['4.1 The shared-horn design flaw', '4.2 Probability of correct identification',
      '4.3 Monte-Carlo over crews']),
    ('V', 'The "ghost flight"',
     ['5.1 Autopilot hold after incapacitation', '5.2 Fuel-exhaustion model',
      '5.3 Holding-pattern geometry']),
    ('VI', 'Counterfactuals & playback',
     ['6.1 What-if scenarios', '6.2 The Streamlit playback tool']),
    ('VII', 'Appendix: methods at a glance', []),
]
for num, title, secs in toc_data:
    story.append(Paragraph(f'{num} · {title}', TOC_PART))
    for s in secs:
        story.append(Paragraph(s, TOC_SEC))
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# PART I
# ════════════════════════════════════════════════════════════════════════════
story.append(Paragraph('Part I — Reconstructing the timeline', PART_HEAD))
story.append(rule(C_ACCENT, thickness = 1.5))

story.append(Paragraph('1.1  The accident-report timeline', SEC_HEAD))
story.append(Paragraph(code("timeline = pd.DataFrame([{'time_min': 0, 'event': 'Takeoff (Larnaca)'}, ...])"), CODE))
story.append(lens('What it is',
    'A structured table of the key moments of the flight — takeoff, the cabin-'
    'altitude warning at ~10,000 ft (6 min), likely crew impairment by 18,000 ft, '
    'loss of communication at cruise, the F-16 interception finding an unmanned '
    'cockpit, engine flameouts from fuel exhaustion, and impact at 177 min.'))
story.append(lens('Why we used it',
    'A reconstruction must be anchored to documented fact before any modelling. '
    'The timeline from the Greek AAIASB report is the ground truth every later '
    'model is checked against — if the physics does not reproduce these moments, '
    'the physics is wrong.'))
story.append(lens('Pitfall',
    'Public timelines give approximate minutes; the official report has the precise '
    'moments. Treat the table as an anchor with uncertainty, not exact truth, and '
    'cite the source. Never present reconstructed estimates as established fact.'))
story.append(lens('Where else to use it',
    'Any incident or process reconstruction: post-mortems of outages, medical case '
    'timelines, experiment logs — establish the documented sequence first.'))
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# PART II
# ════════════════════════════════════════════════════════════════════════════
story.append(Paragraph('Part II — Cabin pressurization dynamics', PART_HEAD))
story.append(rule(C_ACCENT, thickness = 1.5))

story.append(Paragraph('2.1  The standard atmosphere', SEC_HEAD))
story.append(Paragraph(
    "def atm_pressure_hPa(altitude_ft):\n"
    "    h = altitude_ft * 0.3048\n"
    "    if h < 11000:   # troposphere\n"
    "        return P0 * (1 - L*h/T0) ** (g*M/(R*L))\n"
    "    return P11 * np.exp(-g*M*(h-11000) / (R*T11))   # stratosphere",
    CODE))
story.append(lens('What it is',
    'The same U.S. Standard Atmosphere model as Program B and H: a power-law '
    'pressure profile below the 11 km tropopause and an exponential decay above it. '
    'It converts any altitude to ambient pressure.'))
story.append(lens('Why we used it',
    'Cabin altitude is defined in terms of pressure: the "altitude" the cabin feels '
    'is whatever real altitude has the cabin\'s current pressure. The atmosphere '
    'model is the dictionary that translates between the two.'))
story.append(lens('Where else to use it',
    'Reused verbatim across Programs B, H and K — a single physics primitive '
    'underpinning altimetry, hypoxia, and decompression alike.'))
story.append(sp(6))

story.append(Paragraph('2.2  Inverting pressure to altitude', SEC_HEAD))
story.append(Paragraph(code('h = (T0/L) * (1 - (P/P0)**(L*R/(g*M)))     # invert the barometric law'), CODE))
story.append(lens('What it is',
    'The algebraic inverse of the atmosphere model: given a cabin pressure, return '
    'the equivalent "cabin altitude" in feet. Two branches again — one for the '
    'troposphere, one for the stratosphere.'))
story.append(lens('The math',
    'Invert P = P0·(1 − L·h/T0)^(gM/RL) to h = (T0/L)·(1 − (P/P0)^(LR/gM)). Above '
    'the tropopause invert the exponential: h = 11000 − ln(P/P11)·R·T11/(gM). '
    'The branch is chosen by whether P is above or below the tropopause pressure P11.'))
story.append(lens('Why we used it',
    'The pressurization system controls cabin pressure; humans experience cabin '
    'altitude. To feed the hypoxia model we must convert the modelled cabin pressure '
    'back into an altitude. The inverse closes that loop.'))
story.append(lens('Pitfall',
    'The two-branch inverse must switch at exactly the tropopause pressure (P11 ≈ '
    '226 hPa) used in the forward model, or the curves do not meet and the inverse '
    'is discontinuous. Keep the two constants identical across forward and inverse.'))
story.append(sp(6))

story.append(Paragraph('2.3  Pressurization modes &amp; the outflow valve', SEC_HEAD))
story.append(Paragraph(
    "def cabin_altitude_given_aircraft_altitude(aircraft_alt_ft, mode='AUTO', outflow_position=0.5):\n"
    "    if mode == 'AUTO':   return min(8000, aircraft_alt_ft * 0.25)   # scheduled to 8,000 ft\n"
    "    # MANUAL: cabin pressure is a blend of outside pressure and sea level,\n"
    "    #         set by the outflow-valve position (0 = sealed, 1 = open)",
    CODE))
story.append(lens('What it is',
    'A model of how cabin altitude depends on the pressurization mode. In AUTO the '
    'cabin is scheduled to ~8,000 ft at cruise. In MANUAL, the cabin pressure is a '
    'weighted blend of outside pressure and the target, set by the outflow-valve '
    'position — the lever that was mis-set on Flight 522.'))
story.append(lens('Why we used it',
    'This is the heart of the accident. With the system left in MANUAL and the '
    'outflow valve partly open, the cabin slowly depressurized as the aircraft '
    'climbed. The model reproduces the gradual — not explosive — cabin-altitude '
    'rise that made the hypoxia insidious.'))
story.append(lens('Intuition / example',
    'A gradual decompression is more dangerous than an explosive one: there is no '
    'bang, no fog, no obvious cue. The cabin climbs slowly enough that hypoxia '
    'erodes judgement before anyone recognises the problem — exactly the trap '
    'modelled here.'))
story.append(lens('Pitfall',
    'The MANUAL blend is a simplified proxy for real pack inflow vs valve outflow '
    'dynamics, not a certified pressurization simulation. It captures the '
    'qualitative behaviour (slow rise) that matters for the reconstruction, not '
    'exact cabin-pressure engineering.'))
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# PART III
# ════════════════════════════════════════════════════════════════════════════
story.append(Paragraph('Part III — Hypoxia onset', PART_HEAD))
story.append(rule(C_ACCENT, thickness = 1.5))

story.append(Paragraph('3.1  The oxygen dissociation curve', SEC_HEAD))
story.append(Paragraph(code('hill(P, P50=26.0, n=2.7) = P**n / (P50**n + P**n)'), CODE))
story.append(lens('What it is',
    'The Hill equation from Program H: the sigmoidal relationship between oxygen '
    'partial pressure and hemoglobin saturation. Reused here unchanged to turn '
    'cabin altitude into blood-oxygen saturation.'))
story.append(lens('Why we used it',
    'Program K is deliberately built on Program H\'s validated physiology rather '
    'than reinventing it. The Hill curve is the bridge from the pressurization '
    'model to a human physiological state.'))
story.append(lens('Where else to use it',
    'Any cooperative-binding or sigmoidal dose-response problem; see Program H for '
    'the full treatment of cooperativity and the Bohr effect.'))
story.append(sp(6))

story.append(Paragraph('3.2  SpO2 vs cabin altitude', SEC_HEAD))
story.append(Paragraph(
    "def spo2_at_altitude(altitude_ft, on_oxygen=False):\n"
    "    FiO2  = 1.0 if on_oxygen else 0.21\n"
    "    P_atm = atm_pressure_hPa(altitude_ft) * 0.75006   # hPa -> mmHg\n"
    "    pao2  = FiO2 * (P_atm - 47) - 40/0.8              # alveolar gas equation\n"
    "    return hill(max(pao2, 0.0))",
    CODE))
story.append(lens('What it is',
    'The composition that turns a cabin altitude into a predicted blood-oxygen '
    'saturation: atmosphere → alveolar gas equation → Hill curve. An on_oxygen flag '
    'switches inspired oxygen fraction from 0.21 (air) to 1.0 (mask).'))
story.append(lens('Why we used it',
    'It is the single function that says, at any instant of the climb, how hypoxic '
    'the occupants are. Driving it with the cabin-altitude time series produces the '
    'saturation curve whose collapse marks the onset of incapacitation.'))
story.append(lens('Pitfall',
    'Alveolar oxygen can go negative at extreme altitude; clip it to zero before the '
    'Hill curve. The on_oxygen path assumes a sealed mask delivering 100% oxygen — '
    'the crew\'s failure to don masks in time is the whole tragedy.'))
story.append(sp(6))

story.append(Paragraph('3.3  Cognitive capacity', SEC_HEAD))
story.append(Paragraph(
    "def cognitive_capacity(spo2, k=1.3):\n"
    "    if spo2 >= 0.95: return 1.0\n"
    "    return max(0.0, 1 - ((0.95 - spo2)/0.45)**k)",
    CODE))
story.append(lens('What it is',
    'An empirical mapping from blood-oxygen saturation to a fraction of normal '
    'cognitive performance, calibrated to hypobaric-chamber studies. Full capacity '
    'above 95% saturation, falling to zero as saturation approaches ~50%.'))
story.append(lens('The math',
    'capacity = 1 − ((0.95 − SpO2)/0.45)^k for SpO2 < 0.95, floored at 0, with '
    'exponent k ≈ 1.3. The power law makes the decline gentle at first and then '
    'steep — mirroring how mild hypoxia is barely noticeable before judgement '
    'collapses.'))
story.append(lens('Why we used it',
    'It converts a physiological number into the human-performance currency the '
    'human-factors model needs: the probability that a crew can still correctly '
    'diagnose a warning depends on how much cognitive capacity remains.'))
story.append(lens('Pitfall',
    'This is an approximate, individual-varying relationship, not a clinical '
    'predictor. Its value is qualitative — showing that useful cognition is gone '
    'well before unconsciousness — not a precise per-person timeline.'))
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# PART IV
# ════════════════════════════════════════════════════════════════════════════
story.append(Paragraph('Part IV — The warning misinterpretation', PART_HEAD))
story.append(rule(C_ACCENT, thickness = 1.5))

story.append(Paragraph('4.1  The shared-horn design flaw', SEC_HEAD))
story.append(callout([
    Paragraph(
        f'On the 737, the {b("cabin-altitude warning")} and the '
        f'{b("take-off configuration warning")} used the {b("same horn")}. On the '
        f'ground that horn means "your flaps/trim are wrong"; in the air it means '
        f'"your cabin is depressurizing". A crew hearing it during climb — already '
        f'mildly hypoxic — naturally reached for the {i("wrong")} mental model. '
        f'The design made the correct diagnosis improbable exactly when it mattered.',
        BODY)],
    bg = colors.HexColor('#FEF3E2'), border = C_GOLD, label = 'THE HUMAN-FACTORS TRAP'))
story.append(lens('Why we used it',
    'The accident was not a simple mechanical failure — it was a human-factors '
    'failure seeded by an ambiguous alert. Modelling that ambiguity is essential to '
    'explaining why a trained crew did not act.'))
story.append(lens('Where else to use it',
    'Alarm design anywhere safety-critical: ICU monitors, control rooms, '
    'cybersecurity alerts. An alert that means different things in different modes '
    'is a latent error.'))
story.append(sp(6))

story.append(Paragraph('4.2  Probability of correct identification', SEC_HEAD))
story.append(Paragraph(
    "def prob_correct_identification(spo2, time_pressure_s, baseline=0.85):\n"
    "    spo2_factor = max(0.1, (spo2 - 0.5)/0.45)          # collapses below 50%\n"
    "    time_factor = 1.0 - 0.3 * np.exp(-time_pressure_s/60)\n"
    "    return baseline * spo2_factor * time_factor",
    CODE))
story.append(lens('What it is',
    'A simple multiplicative model of the chance a crew correctly identifies the '
    'warning: a baseline skill (~0.85 on the ground) degraded by hypoxia '
    '(saturation factor) and by time pressure.'))
story.append(lens('The math',
    'P = baseline · spo2_factor · time_factor. The saturation factor scales '
    'linearly from 1 at healthy saturation toward 0.1 as SpO2 falls to 50%; the '
    'time factor penalises haste. The product collapses quickly once hypoxia bites.'))
story.append(lens('Why we used it',
    'It turns the qualitative "they were too hypoxic to think" into a quantitative, '
    'testable curve: the probability of correct diagnosis as a function of cabin '
    'altitude. That curve is what the Monte-Carlo experiment samples.'))
story.append(lens('Pitfall',
    'The coefficients are plausible, not measured — this is an explanatory model, '
    'not a validated cognitive one. Its purpose is to show the shape of the trap, '
    'not to assign blame or predict a specific crew\'s behaviour.'))
story.append(sp(6))

story.append(Paragraph('4.3  Monte-Carlo over crews', SEC_HEAD))
story.append(Paragraph(
    "draws = rng.random(1000) < p          # 1000 simulated crews at each altitude\n"
    "frac_correct = draws.mean()",
    CODE))
story.append(lens('What it is',
    'A Monte-Carlo simulation: at each cabin altitude, simulate 1,000 hypothetical '
    'crews each succeeding with probability p, and record the fraction who correctly '
    'identify the warning.'))
story.append(lens('Why we used it',
    'It translates the probability curve into an intuitive population statement — '
    '"at 25,000 ft cabin altitude, only X% of crews would diagnose this correctly" '
    '— communicating risk far better than a bare probability.'))
story.append(lens('Where else to use it',
    'Any time you want to turn a per-trial probability into an expected-outcomes '
    'distribution: reliability engineering, A/B power analysis, epidemic branching.'))
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# PART V
# ════════════════════════════════════════════════════════════════════════════
story.append(Paragraph('Part V — The "ghost flight"', PART_HEAD))
story.append(rule(C_ACCENT, thickness = 1.5))

story.append(Paragraph('5.1  Autopilot hold after incapacitation', SEC_HEAD))
story.append(lens('What it is',
    'With the crew incapacitated, the autopilot flew the programmed flight plan, '
    'reached the destination area, and entered a holding pattern — the aircraft '
    'continued flying for over two hours with no conscious pilot.'))
story.append(lens('Why we used it',
    'It explains the otherwise inexplicable: an airliner circling for hours, '
    'intercepted by fighters, with an unmanned cockpit. The autopilot did exactly '
    'what it was told; the failure was upstream, in the cabin.'))
story.append(lens('Where else to use it',
    'Any automation that faithfully executes while the human supervisor is absent — '
    'the "automation surprise" and out-of-the-loop failure modes studied across '
    'safety engineering.'))
story.append(sp(6))

story.append(Paragraph('5.2  Fuel-exhaustion model', SEC_HEAD))
story.append(Paragraph(
    "fuel_after_cruise = initial_fuel_kg - cruise_burn * cruise_duration_hr * 3600\n"
    "hold_remaining_hr = fuel_after_cruise / hold_burn / 3600\n"
    "total_flight_min  = (cruise_duration_hr + hold_remaining_hr) * 60",
    CODE))
story.append(lens('What it is',
    'A simple energy-budget model: start with the loaded fuel, subtract the cruise '
    'burn to reach the destination, then divide the remainder by the lower holding '
    'burn rate to find how long the aircraft could circle before flameout.'))
story.append(lens('The math',
    'With ~7,500 kg loaded, cruise burn ≈ 2,400 kg/h and holding burn ≈ 2,000 kg/h, '
    'the model yields a total flight time close to the published ~177 minutes — '
    'a validation that the simple budget captures the real endurance.'))
story.append(lens('Why we used it',
    'Reproducing the time of fuel exhaustion from first principles confirms the '
    'reconstruction is physically consistent end-to-end: the same flight that '
    'depressurized also ran its tanks dry on schedule.'))
story.append(lens('Pitfall',
    'Burn rates vary with weight, altitude and temperature; the constants are '
    'representative 737-300 figures, not the actual logged values. The agreement is '
    'order-of-magnitude validation, not fuel-accounting precision.'))
story.append(sp(6))

story.append(Paragraph('5.3  Holding-pattern geometry', SEC_HEAD))
story.append(Paragraph(
    "R = v / turn_rate                 # standard-rate turn radius (3 deg/s)\n"
    "circuit_time = 2*leg_time + 2*(pi/turn_rate)\n"
    "n_circuits   = (fuel_out_min - hold_entry_min) / (circuit_time/60)",
    CODE))
story.append(lens('What it is',
    'The geometry of the racetrack holding pattern: two straight legs joined by two '
    '180° standard-rate turns. From the speed and turn rate it computes the turn '
    'radius, the time per circuit, and how many circuits were flown before fuel ran '
    'out.'))
story.append(lens('The math',
    'A standard-rate turn is 3°/s, so a 180° turn takes 60 s and the radius is '
    'R = v / (turn rate in rad/s). One circuit ≈ two 60 s legs + two 60 s turns ≈ '
    '4 minutes. Dividing the holding duration by the circuit time gives the number '
    'of laps.'))
story.append(lens('Why we used it',
    'It paints the final picture concretely: an aircraft tracing the same racetrack '
    'dozens of times over Athens, for hours, until the engines flamed out — the '
    'geometry of a flight no longer under human command.'))
story.append(lens('Where else to use it',
    'Any periodic-trajectory problem: orbit/ground-track estimation, patrol-route '
    'planning, repeated-path coverage.'))
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# PART VI
# ════════════════════════════════════════════════════════════════════════════
story.append(Paragraph('Part VI — Counterfactuals &amp; playback', PART_HEAD))
story.append(rule(C_ACCENT, thickness = 1.5))

story.append(Paragraph('6.1  What-if scenarios', SEC_HEAD))
story.append(lens('What it is',
    'Re-running the model with one variable changed — an earlier warning altitude, '
    'a faster crew response, masks successfully donned — to see which interventions '
    'would have broken the accident chain.'))
story.append(lens('Why we used it',
    'Counterfactuals turn a post-mortem into a lesson. They show that the outcome '
    'was not inevitable: a correctly-set pressurization switch, or a timelier '
    'recognition of the warning, changes everything. That is the safety payload of '
    'the whole reconstruction.'))
story.append(lens('Pitfall',
    'Counterfactuals are illustrative, not predictive — they explore the model\'s '
    'logic, not certainties about the real flight. Present them as "what the model '
    'implies", never as "what would have happened".'))
story.append(sp(6))

story.append(Paragraph('6.2  The Streamlit playback tool', SEC_HEAD))
story.append(lens('What it is',
    'A self-contained interactive app (no trained model — pure physics) that lets '
    'the user set cruise altitude, cabin climb rate, warning altitude, crew response '
    'time, and whether masks are donned, then plays back cabin altitude, SpO2, and '
    'cognitive capacity over time, ending with a survivability verdict and a time-'
    'of-useful-consciousness readout.'))
story.append(lens('Why we used it',
    'Interactivity makes the lesson visceral: dragging the "crew response time" '
    'slider past the time of useful consciousness flips the outcome from survivable '
    'to fatal, showing exactly how narrow the margin was.'))
story.append(lens('Pitfall',
    'A polished simulation of a real tragedy must stay clearly educational. The app '
    'carries an explicit "for educational purposes" note and is deliberately '
    'qualitative — it teaches the mechanism, it does not re-litigate the event.'))
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════════
# APPENDIX
# ════════════════════════════════════════════════════════════════════════════
story.append(Paragraph('Appendix — methods at a glance', PART_HEAD))
story.append(rule(C_ACCENT, thickness = 1.5))
story.append(sp(4))

glance_rows = [
    [Paragraph(b('Method'), BODY), Paragraph(b('What it does'), BODY),
     Paragraph(b('Where in pipeline'), BODY)],
    ['Report timeline', 'Documented anchor of key flight moments', 'Reconstruction'],
    ['Standard atmosphere', 'Altitude → ambient pressure', 'Pressurization'],
    ['Inverse atmosphere', 'Cabin pressure → cabin altitude', 'Pressurization'],
    ['Pressurization modes', 'AUTO vs MANUAL / outflow-valve model', 'Pressurization'],
    ['Hill equation', 'Oxygen partial pressure → saturation', 'Hypoxia'],
    ['Alveolar gas equation', 'Cabin altitude → alveolar oxygen', 'Hypoxia'],
    ['Cognitive capacity', 'Saturation → fraction of normal cognition', 'Hypoxia'],
    ['Shared-horn analysis', 'Why the warning was misread', 'Human factors'],
    ['Identification model', 'P(correct diagnosis | hypoxia, time)', 'Human factors'],
    ['Monte-Carlo over crews', '1,000 simulated crews per altitude', 'Human factors'],
    ['Autopilot hold', 'Flight continues after incapacitation', 'Ghost flight'],
    ['Fuel-exhaustion budget', 'Reproduces ~177 min endurance', 'Ghost flight'],
    ['Holding-pattern geometry', 'Racetrack turns, circuits to flameout', 'Ghost flight'],
    ['Counterfactuals', 'Which interventions break the chain', 'Lessons'],
    ['Streamlit playback', 'Interactive, physics-only incident replay', 'Deployment'],
]
col_ws = [TW * 0.30, TW * 0.46, TW * 0.24]
g_style = [
    ('BACKGROUND', (0, 0), (-1, 0), C_ACCENT),
    ('TEXTCOLOR',  (0, 0), (-1, 0), WHITE),
    ('FONTNAME',   (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE',   (0, 0), (-1, -1), 9),
    ('LEADING',    (0, 0), (-1, -1), 13),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#EAF0FA')]),
    ('GRID',       (0, 0), (-1, -1), 0.4, C_RULE),
    ('TOPPADDING', (0, 0), (-1, -1), 5),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ('LEFTPADDING', (0, 0), (-1, -1), 7),
    ('RIGHTPADDING', (0, 0), (-1, -1), 7),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
]
formatted = []
for row in glance_rows:
    if isinstance(row[0], str):
        formatted.append([Paragraph(row[0], BODY_SMALL),
                          Paragraph(row[1], BODY_SMALL),
                          Paragraph(row[2], BODY_SMALL)])
    else:
        formatted.append(row)
g_table = Table(formatted, colWidths = col_ws, repeatRows = 1)
g_table.setStyle(TableStyle(g_style))
story.append(g_table)
story.append(sp(16))

story.append(Paragraph('Sources', SEC_HEAD))
story.append(rule())
sources = [
    '<b>AAIASB</b> — Hellenic Air Accident Investigation Board final report on Helios Airways Flight 522',
    '<b>U.S. Standard Atmosphere 1976</b> — reference atmosphere (shared with Programs B, H)',
    '<b>Program H</b> — Hypoxia, hemoglobin allostery & aviation physiology (Hill curve, alveolar gas equation)',
    '<b>FAA</b> — time-of-useful-consciousness reference values and 737 pressurization documentation',
    '<b>Hypobaric-chamber cognitive studies</b> — basis for the cognitive-capacity relationship',
]
for s in sources:
    story.append(Paragraph(f'· {s}', BULLET))

# ── Build ────────────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    OUT, pagesize = A4,
    leftMargin = ML, rightMargin = MR, topMargin = MT, bottomMargin = MB + 12 * mm,
    title = 'Techniques Reference — Program K: Helios Airways 522 Decompression & Hypoxia',
    author = 'Mikkel Peluffo Johansen',
)
doc.build(story, canvasmaker = NumberedCanvas)
print(f'Written: {OUT}')
