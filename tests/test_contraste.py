"""Contraste WCAG de los pares de colores de web/site.css (claro y oscuro)."""


def lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


PAIRS = {"texto": ("#111827", "#f4f5f7"), "apagado": ("#3f4652", "#ffffff"), "apagado en arena": ("#3f4652", "#e8eaee"), "enlace": ("#1d4ed8", "#f4f5f7"),
         "burbuja cliente": ("#111827", "#dcf8c6"), "héroe": ("#f4f8fb", "#071c2c"), "héroe apagado": ("#c4d6e4", "#071c2c"), "chip": ("#fdba8c", "#071c2c"),
         "botón": ("#071c2c", "#fdba8c"), "oscuro texto": ("#eef3f8", "#0a1119"), "oscuro apagado": ("#c2cfdb", "#172433"), "oscuro enlace": ("#a8bfff", "#111b26"),
         "oscuro burbuja cliente": ("#eef3f8", "#14462c"), "oscuro burbuja bot": ("#eef3f8", "#1b2a3a")}


def test_contraste():
    bad = {k: round(ratio(a, b), 2) for k, (a, b) in PAIRS.items() if ratio(a, b) < 4.5}
    assert not bad, bad
