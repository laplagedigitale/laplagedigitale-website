#!/usr/bin/env python3
"""The Flex check-in QR code for the reception desk (Partner request 1127).

Writes two files under templates/print/:
  flex-pointer-qr.svg  the QR code alone, navy on white, to drop into any layout
  flex-pointer-a5.svg  an A5 poster (148 x 210 mm): title, QR, the short address,
                       two lines on the half and full day. Open it in a browser
                       and print at 100 %.

The QR encodes https://laplagedigitale.fr/pointer, which config/redirects.yaml
sends to /espace-membre/pointer (signed out: /connexion, then back there).

Needs segno (pure Python): python3 -m pip install segno
Run: python3 scripts/make-flex-qr.py
"""
import io
import pathlib

try:
    import segno
except ImportError:
    raise SystemExit("segno is needed: python3 -m pip install segno")

URL = "https://laplagedigitale.fr/pointer"
NAVY, ORANGE, BG = "#273a61", "#f08137", "#fbf8f4"
OUT = pathlib.Path(__file__).resolve().parent.parent / "templates" / "print"


def qr_svg(scale: int) -> str:
    buf = io.BytesIO()
    segno.make(URL, error="m").save(buf, kind="svg", scale=scale, border=2, dark=NAVY, light="#ffffff", xmldecl=False, svgns=True)
    return buf.getvalue().decode()


def poster() -> str:
    size = 96.0  # mm
    x0, y0 = (148 - size) / 2, 52.0
    # segno's own drawing (one stroked path, no seams between modules), nested
    # and scaled to `size`: its root <svg> gets a position and a size.
    inner = qr_svg(scale=1)
    n = int(inner.split('width="', 1)[1].split('"', 1)[0])
    inner = inner.replace("<svg ", f'<svg x="{x0}" y="{y0}" viewBox="0 0 {n} {n}" ', 1)
    inner = inner.replace(f'width="{n}" height="{n}"', f'width="{size}" height="{size}"', 1)
    font = "Outfit, 'Helvetica Neue', Arial, sans-serif"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="148mm" height="210mm" viewBox="0 0 148 210">
  <rect width="148" height="210" fill="{BG}"/>
  <rect x="0" y="0" width="148" height="6" fill="{ORANGE}"/>
  <text x="74" y="26" text-anchor="middle" font-family="{font}" font-size="11" font-weight="700" fill="{NAVY}">Tu viens en Flex ?</text>
  <text x="74" y="39" text-anchor="middle" font-family="{font}" font-size="7" fill="{NAVY}">Flashe et pointe ta venue en un geste</text>
  <rect x="{x0 - 3}" y="{y0 - 3}" width="{size + 6}" height="{size + 6}" rx="4" fill="#ffffff"/>
  {inner}
  <text x="74" y="{y0 + size + 13}" text-anchor="middle" font-family="{font}" font-size="7.5" font-weight="700" fill="{NAVY}">laplagedigitale.fr/pointer</text>
  <text x="74" y="{y0 + size + 26}" text-anchor="middle" font-family="{font}" font-size="5.5" fill="{NAVY}">Journée complète · 14 € HT — Demi-journée · 7 € HT</text>
  <text x="74" y="{y0 + size + 34}" text-anchor="middle" font-family="{font}" font-size="5.5" fill="{NAVY}">Une seule présence par jour, facturée le 1er du mois.</text>
  <text x="74" y="{y0 + size + 46}" text-anchor="middle" font-family="{font}" font-size="5" fill="{NAVY}">Première visite ? Présente-toi d'abord à l'accueil.</text>
</svg>
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "flex-pointer-qr.svg").write_text(qr_svg(scale=10))
    (OUT / "flex-pointer-a5.svg").write_text(poster())
    print(f"wrote {OUT / 'flex-pointer-qr.svg'} and {OUT / 'flex-pointer-a5.svg'} for {URL}")


if __name__ == "__main__":
    main()
