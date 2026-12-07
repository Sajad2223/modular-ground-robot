"""Create the UGV prototype wiring sheets as matching vector SVG and PDF files."""
from pathlib import Path
from html import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "documentation"
W, H = 1200, 850
INK, BLUE, RED, GREEN, GRAY = "#172b3a", "#176b98", "#b43c35", "#247557", "#607582"


class Sheet:
    """Draw the same geometry to SVG and a ReportLab page; coordinates start top-left."""

    def __init__(self, pdf, title, subtitle, number):
        self.pdf = pdf
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
        self.rect(0, 0, W, H, "#ffffff", "#ffffff")
        self.text(38, 44, title, 25, bold=True)
        self.text(38, 70, subtitle, 12, GRAY)
        self.rect(38, 91, 1124, 34, "#fff4da", "#d5aa4a")
        self.text(52, 113, "PROTOTYPE CIRCUIT - no physical electrical validation; operation held for tests stated below.", 13, "#705310", True)
        self.line([(38, 807), (1162, 807)], GRAY, 1)
        self.text(38, 829, "Fresh UGV A / B | common electrical design | revision 2 | 2026-09-27", 11, GRAY)
        self.text(1070, 829, f"Sheet {number} / 2", 11, GRAY)

    def text(self, x, y, value, size=13, color=INK, bold=False):
        self.svg.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{escape(value)}</text>')
        self.pdf.setFillColor(HexColor(color))
        self.pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        self.pdf.drawString(x, H-y, value)

    def line(self, points, color=RED, width=2):
        self.svg.append(f'<polyline points="{" ".join(f"{x},{y}" for x,y in points)}" fill="none" stroke="{color}" stroke-width="{width}"/>')
        self.pdf.setStrokeColor(HexColor(color)); self.pdf.setLineWidth(width)
        p = self.pdf.beginPath(); p.moveTo(points[0][0], H-points[0][1])
        for x, y in points[1:]: p.lineTo(x, H-y)
        self.pdf.drawPath(p)

    def rect(self, x, y, w, h, fill="#f2f6f8", stroke="#b7c7cf"):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}"/>')
        self.pdf.setFillColor(HexColor(fill)); self.pdf.setStrokeColor(HexColor(stroke)); self.pdf.setLineWidth(1)
        self.pdf.roundRect(x, H-y-h, w, h, 5, stroke=1, fill=1)

    def box(self, x, y, w, h, title, lines, color=BLUE):
        self.rect(x,y,w,h)
        self.text(x+12, y+23, title, 14, color, True)
        for i, line in enumerate(lines): self.text(x+12, y+44+18*i, line, 12)

    def finish(self, stem):
        self.svg.append('</svg>')
        (OUT/f'{stem}.svg').write_text('\n'.join(self.svg))
        self.pdf.showPage()


def power(pdf):
    s = Sheet(pdf, "Power distribution and traction isolation", "Read with the research report: wire gauges and fuse values are initial engineering selections.", 1)
    blocks = [(38, 168, 180, 100, 'E01 Battery', ['Bioenno BLF-2410A', '24 V class / 29.2 V full', '10 Ah; protected pack']),
              (251, 168, 140, 100, 'F1 / service', ['10 A ATO, 32 V', 'Fuse close to pack', 'Keyed PP45 plug']),
              (424, 168, 165, 100, 'E12 Pololu 5388', ['Reverse / ideal diode', 'Blocks reverse current', '4-60 V module']),
              (622, 168, 165, 100, 'E04 INA260', ['Battery current only', 'I2C logic at 3.3 V', '36 V bus maximum']),
              (820, 168, 342, 100, 'Protected BAT+ / BAT- distribution', ['14 AWG main positive and return pair', 'Traction, logic and control are separate branches', 'Initial total battery limit: 8 A continuous'])]
    for b in blocks: s.box(*b)
    for x1,x2 in [(218,251),(391,424),(589,622),(787,820)]: s.line([(x1,215),(x2,215)])
    s.text(40, 298, 'TRACTION: both parallel paths open on E-stop; no permanent precharge bypass', 14, INK, True)
    s.text(40, 348, 'BAT+', 13, RED, True)
    s.line([(90,344),(125,344),(125,349),(230,349)])
    s.box(230,315,250,71,'Kmain - E10 / G9EJ',['NO power contact; observe polarity'])
    s.line([(480,349),(575,349),(575,386),(625,386)])
    s.line([(125,349),(125,444),(230,444)])
    s.box(230,410,160,71,'Kpre - E10',['NO power contact'])
    s.line([(390,444),(420,444)])
    s.box(420,410,155,71,'Rpre - E17',['10 ohm / 100 W'])
    s.line([(575,444),(600,444),(600,386),(625,386)])
    s.box(625,315,235,126,'E13 ODrive Regen Clamp',['IN+ from switched paths', 'IN- to BAT-; OUT+/- to motors', '14 AWG motor power pair', 'Keep downstream of Kmain/Kpre'])
    s.line([(860,350),(900,350)])
    s.box(900,315,262,86,'Two AK60-6 V3 drives',['OUT+/- split to left and right', 'Power pinout: supplied CubeMars', 'harness; inspect before crimping'])
    s.line([(740,441),(740,468)])
    s.box(625,468,537,66,'E14 brake resistor / E15 sensor',['R+ / R- -> 6.8 ohm, 100 W on metal heatsink; PT1000 -> J11', 'Guard both hot resistors; zero-input clamp behavior is UNVERIFIED'], RED)
    s.text(230, 502, 'Coils and 2 s initial sequence: sheet 2.', 12, GRAY)
    s.text(40, 562, 'LOGIC: remains powered during E-stop; separate regulated 24 V control supply on sheet 2', 14, INK, True)
    s.text(40, 615, 'BAT+', 13, RED, True)
    s.line([(90,611),(122,611)])
    s.box(122,581,124,71,'F2 input',['3 A; 18 AWG'])
    s.line([(246,615),(280,615)])
    s.box(280,581,228,90,'E05 SD-50B-5',['19-36 V -> 5 V / 10 A', 'Set 5.10 V; guard terminals', 'BAT- to input-; output 0 V common'])
    s.line([(508,611),(550,611),(550,600),(595,600)])
    s.line([(550,611),(550,655),(595,655)])
    s.line([(550,655),(550,710),(595,710)])
    s.box(595,579,567,45,'F4 5 A -> 16 AWG -> E06 PD dongle -> Pi5',[''], BLUE)
    s.box(595,634,567,45,'F5 2 A -> 20 AWG -> E31 Y-adapter -> OAK camera',[''], BLUE)
    s.box(595,689,567,45,'F6 1 A -> 20 AWG -> ESP32 / auxiliary sensors',[''], BLUE)
    s.text(38, 705, 'All 5 V loads have dedicated returns.', 12, GRAY)
    s.text(38, 726, 'Check USB backfeed paths before joining power sources.', 12, GRAY)
    s.text(38, 760, 'HOLD: scope bus during full-battery braking, E-stop and BMS-open simulation; verify precharge >=95% before main closure.', 12, RED, True)
    s.text(38, 783, 'No guarantee of active braking after E-stop. No parking-brake function. Service only after isolation and bus-voltage check.', 12, RED)
    s.finish('electrical_power')


def control(pdf):
    s = Sheet(pdf, 'Manual ARM, precharge and E-stop controls', 'Terminal names shown are functional nets; verify the exact supplied device revision before wiring.', 2)
    s.box(38,150,300,86,'E27 regulated control supply',['BAT+ -> F3 1 A -> SD-15B-24 input+', 'BAT- -> input-; output set 24.0 V', 'Output0V returns only control loads'])
    s.line([(338,193),(383,193)])
    s.box(383,150,345,86,'E11 Dold LG5925-48-61-24',['A1 = +24 V; A2 = control 0 V', 'Manual monitored start; dual channel', 'Upright DIN rail; follow supplied manual'])
    s.box(775,150,387,86,'Control power and switching limits',['22 AWG control wires; ferrules as permitted', 'Timer switches 50 mA contactor coils', 'No whole-robot safety category is claimed'])
    s.text(38, 271, 'INPUTS: use the Dold internally generated S-terminal signals', 14, INK, True)
    pairs=[(300,'S11','S12','E08 E-stop NC1'),(349,'S21','S22','E09 E-stop NC2'),(398,'S33','S34','E28 ARM momentary NO')]
    for y,a,b,label in pairs:
        s.text(54,y+5,a,14,BLUE,True); s.text(588,y+5,b,14,BLUE,True)
        s.line([(99,y),(200,y)],GREEN)
        s.rect(200,y-19,350,38,'#edf6f1','#9dbdad');s.text(213,y+5,label,13,GREEN,True)
        s.line([(550,y),(584,y)],GREEN)
    s.text(675,303,'No auto-start jumper.',13,RED,True)
    s.text(675,327,'S33/S34 reset differs from output 33/34.',12)
    s.text(675,351,'Unused output pairs 23/24 and33/34 stay isolated.',12)
    s.text(675,375,'Do not inject external 24 V into S terminals.',12)
    s.text(675,399,'Releasing E-stop does not authorize motion.',12,RED)
    s.text(38, 444, 'OUTPUTS: Dold 13 receives +24 V; Dold 14 creates the switched EN net', 14, INK, True)
    s.box(38,465,240,70,'Dold 13 -> NO ->14',['EN removed by either stop input'])
    s.line([(278,500),(317,500)])
    s.box(317,465,325,113,'E18 Klemsan Z1T-NDX',['A1 = EN; A2 = control 0 V', '15 COM = EN; on-delay initially 2 s', '16 NC -> Kpre coil+', '18 NO -> Kmain coil+'])
    s.line([(642,500),(680,500),(680,488),(720,488)],GREEN)
    s.line([(642,553),(680,553),(680,564),(720,564)],GREEN)
    s.text(651,483,'16',11,GREEN,True)
    s.text(651,545,'18',11,GREEN,True)
    s.box(720,465,442,57,'Kpre coil / regulated 24 V',['Coil- -> control 0 V; E-stop also kills precharge'],GREEN)
    s.box(720,541,442,57,'Kmain coil / regulated 24 V',['Coil- -> control 0 V; power contacts on sheet 1'],GREEN)
    s.text(38,570,'After ARM: precharge -> delay -> main.',12,GRAY)
    s.text(38,591,'Require a fresh software command to move.',12,RED,True)
    s.box(38,623,540,137,'E29 suppression: one network across each coil',['Diode 1N4007 anode -> coil- (control 0 V)', 'Diode cathode joined to 24 V zener 1N5359B cathode', 'Zener anode -> coil+; insulate the joined cathodes', 'Do not use a plain flyback diode; measure release/pulse load', 'G9EJ has no monitored force-guided feedback'],BLUE)
    s.box(600,623,562,137,'Required restrained bench checks',['1. Held ARM, power cycle and E-stop release cause no restart.', '2. E-stop during precharge removes both relay coil voltages.', '3. Bus reaches >=95% of pack before Kmain; log inrush.', '4. Test welded-contact limitation; stop is not fault-certified.', '5. Check coil suppression, wire heating and controller timeout.'],RED)
    s.text(38,787,'Source drawings: Dold LG5925/LH5925 manual; Klemsan 040156 timer data; Omron G9EJ data. Links in power_sensors.md.',11,GRAY)
    s.finish('electrical_control')


def main():
    OUT.mkdir(exist_ok=True)
    pdf = canvas.Canvas(str(OUT/'electrical_wiring.pdf'), pagesize=(W,H))
    pdf.setTitle('UGV A and B - prototype electrical wiring revision2')
    power(pdf); control(pdf); pdf.save()
    print(OUT/'electrical_wiring.pdf')


if __name__ == '__main__':
    main()
