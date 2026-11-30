#!/usr/bin/env python3
"""Draws assets/img/hero-devices.svg: a tablet and a phone showing a payments dashboard.
No text to translate, so one file serves the Arabic and English pages."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PURPLE, CYAN, GREEN, PINK, VIOLET, AMBER = "#ad13ad", "#0db4ef", "#2fed39", "#ef008f", "#7038ff", "#ffba27"
BEZEL, EDGE, LINE, MUTE, MUTE2 = "#2b3350", "#46507a", "#e5e9f6", "#d4daee", "#eceff9"


def bars():
    out, x = [], 386
    for i, h in enumerate([34, 58, 44, 76, 52, 88, 66]):
        col = PURPLE if i == 5 else (GREEN if i == 3 else CYAN)
        out.append('<rect x="%d" y="%d" width="16" height="%d" rx="5" fill="%s"/>' % (x, 240 - h, h, col))
        x += 26
    return "".join(out)


def rows():
    spec = [(292, PURPLE, GREEN, 140, 84, "+"), (328, CYAN, PINK, 120, 70, "-"), (364, GREEN, GREEN, 156, 96, "+")]
    out = []
    for y, c, amt, w1, w2, sign in spec:
        out.append('<circle cx="142" cy="%d" r="13" fill="%s" opacity=".18"/><circle cx="142" cy="%d" r="5.5" fill="%s"/>' % (y + 6, c, y + 6, c))
        out.append('<rect x="166" y="%d" width="%d" height="8" rx="4" fill="%s"/>' % (y, w1, MUTE))
        out.append('<rect x="166" y="%d" width="%d" height="6" rx="3" fill="%s"/>' % (y + 13, w2, MUTE2))
        out.append('<rect x="516" y="%d" width="52" height="20" rx="10" fill="%s" opacity=".22"/>' % (y - 1, amt))
        out.append('<rect x="528" y="%d" width="28" height="6" rx="3" fill="%s"/>' % (y + 6, amt))
    return "".join(out)


svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 600" width="700" height="600" role="img" aria-label="">
  <defs>
    <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
    <linearGradient id="g2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#eef2ff"/></linearGradient>
  </defs>

  <!-- tablet -->
  <g transform="rotate(-8 360 240)">
    <rect x="80" y="40" width="540" height="380" rx="38" fill="{BEZEL}"/>
    <rect x="81" y="41" width="538" height="378" rx="37" fill="none" stroke="{EDGE}" stroke-width="2"/>
    <circle cx="350" cy="50" r="3" fill="#1d2440"/>
    <rect x="98" y="58" width="504" height="344" rx="22" fill="#f4f7ff"/>
    <!-- top bar -->
    <path d="M98 80a22 22 0 0 1 22-22h460a22 22 0 0 1 22 22v28H98z" fill="#fff"/>
    <rect x="124" y="86" width="30" height="8" rx="4" fill="{PURPLE}" transform="rotate(-30 139 90)"/>
    <rect x="130" y="92" width="38" height="8" rx="4" fill="{CYAN}" transform="rotate(-30 149 96)"/>
    <rect x="140" y="76" width="22" height="8" rx="4" fill="{GREEN}" transform="rotate(-30 151 80)"/>
    <rect x="196" y="80" width="46" height="8" rx="4" fill="{MUTE}"/>
    <rect x="256" y="80" width="46" height="8" rx="4" fill="{MUTE}"/>
    <rect x="316" y="80" width="46" height="8" rx="4" fill="{MUTE}"/>
    <rect x="490" y="72" width="58" height="22" rx="11" fill="{VIOLET}"/>
    <circle cx="574" cy="83" r="13" fill="{MUTE2}"/>
    <!-- balance card -->
    <rect x="118" y="122" width="232" height="134" rx="18" fill="url(#g1)"/>
    <rect x="136" y="142" width="54" height="7" rx="3.5" fill="#fff" opacity=".7"/>
    <text x="136" y="190" font-size="34" font-weight="700" fill="#fff" font-family="Public Sans, Arial, sans-serif">12,480</text>
    <rect x="136" y="210" width="132" height="6" rx="3" fill="#fff" opacity=".35"/>
    <rect x="136" y="210" width="84" height="6" rx="3" fill="#fff" opacity=".95"/>
    <circle cx="302" cy="232" r="13" fill="#fff" opacity=".55"/><circle cx="318" cy="232" r="13" fill="{AMBER}" opacity=".95"/>
    <!-- chart card -->
    <rect x="366" y="122" width="216" height="134" rx="18" fill="#fff" stroke="{LINE}"/>
    <rect x="384" y="140" width="70" height="7" rx="3.5" fill="{MUTE}"/>
    <rect x="384" y="153" width="44" height="6" rx="3" fill="{MUTE2}"/>
    {bars()}
    <rect x="384" y="241" width="182" height="1.5" fill="{LINE}"/>
    <!-- transactions -->
    <rect x="118" y="270" width="464" height="118" rx="18" fill="#fff" stroke="{LINE}"/>
    {rows()}
  </g>

  <!-- phone -->
  <g transform="rotate(8 150 470)">
    <rect x="52" y="250" width="178" height="330" rx="34" fill="{BEZEL}"/>
    <rect x="53" y="251" width="176" height="328" rx="33" fill="none" stroke="{EDGE}" stroke-width="2"/>
    <rect x="62" y="262" width="158" height="306" rx="26" fill="#fff"/>
    <rect x="121" y="270" width="40" height="9" rx="4.5" fill="{BEZEL}"/>
    <circle cx="141" cy="346" r="48" fill="{GREEN}" opacity=".2"/>
    <circle cx="141" cy="346" r="33" fill="{GREEN}"/>
    <path d="M126 347l11 11 21-23" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="96" y="412" width="90" height="10" rx="5" fill="{MUTE}"/>
    <rect x="108" y="432" width="66" height="7" rx="3.5" fill="{MUTE2}"/>
    <rect x="80" y="456" width="122" height="50" rx="12" fill="#f5eefd"/>
    <circle cx="80" cy="481" r="7" fill="#fff"/><circle cx="202" cy="481" r="7" fill="#fff"/>
    <rect x="98" y="470" width="62" height="7" rx="3.5" fill="{PURPLE}" opacity=".85"/>
    <rect x="98" y="486" width="86" height="6" rx="3" fill="#dcc4ef"/>
    <rect x="80" y="520" width="122" height="32" rx="16" fill="{VIOLET}"/>
    <rect x="116" y="533" width="50" height="7" rx="3.5" fill="#fff" opacity=".95"/>
  </g>

  <!-- floating notification -->
  <g>
    <rect x="404" y="446" width="236" height="76" rx="22" fill="#fff"/>
    <rect x="405" y="447" width="234" height="74" rx="21" fill="none" stroke="{LINE}"/>
    <circle cx="446" cy="484" r="20" fill="{GREEN}" opacity=".25"/><circle cx="446" cy="484" r="13" fill="{GREEN}"/>
    <path d="M440 484l4.5 4.5 9-10" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="480" y="468" width="96" height="9" rx="4.5" fill="{MUTE}"/>
    <rect x="480" y="486" width="64" height="7" rx="3.5" fill="{MUTE2}"/>
    <rect x="590" y="476" width="30" height="16" rx="8" fill="{VIOLET}" opacity=".9"/>
  </g>

  <!-- brand strokes -->
  <rect x="600" y="498" width="70" height="16" rx="8" fill="{CYAN}" transform="rotate(-32 635 506)"/>
  <rect x="622" y="522" width="48" height="14" rx="7" fill="{PURPLE}" transform="rotate(-32 646 529)"/>
  <rect x="24" y="190" width="54" height="14" rx="7" fill="{GREEN}" transform="rotate(-32 51 197)"/>
</svg>
'''

out = os.path.join(ROOT, "assets", "img", "hero-devices.svg")
with open(out, "w", encoding="utf-8") as f:
    f.write(svg)
print("wrote", out, len(svg), "bytes")
