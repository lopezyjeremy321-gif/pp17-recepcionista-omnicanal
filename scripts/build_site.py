"""Genera site/: caso EN (/) y ES (/es/) con las conversaciones de muestra en un marco de teléfono, el panel del dueño,
las cifras del QA y las plantillas. Uso: python scripts/build_site.py"""
from __future__ import annotations

import html
import json
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
URL = "https://pp17-recepcionista-omnicanal.vercel.app"
REPO = "https://github.com/lopezyjeremy321-gif/pp17-recepcionista-omnicanal"
MAIL = "jeremy@jeiperdservices.com"
CAL = "https://cal.com/viralclip-studio/15min"
E = html.escape
ACC = {"es": {"respuesta": "respuesta con cita", "agendando": "agendando", "reserva": "cita reservada", "cancelacion": "cita cancelada", "escalado": "escalado a una persona",
              "no_se": "no lo sabe: ofrece una persona", "inyeccion_ignorada": "intento de manipulación ignorado", "saludo": "saludo"},
       "en": {"respuesta": "answer with citation", "agendando": "booking", "reserva": "appointment booked", "cancelacion": "appointment canceled", "escalado": "escalated to a person",
              "no_se": "doesn't know: offers a person", "inyeccion_ignorada": "manipulation attempt ignored", "saludo": "greeting"}}
T = {
    "en": {"path": "/", "other": "/es/", "ol": "Español", "title": "Spanish-first WhatsApp + SMS receptionist with booking and human escalation · PP17",
           "desc": "A WhatsApp and SMS receptionist that answers in Spanish or English only from the business's own information, books appointments, texts back missed calls, escalates emergencies to a person and never gives medical or legal advice.",
           "skip": "Skip to content", "tag": "Omnichannel receptionist", "chip": "Built on the WhatsApp Cloud API and SMS (Twilio), with missed-call text-back.",
           "h1": "AI receptionist for WhatsApp and SMS that texts back missed calls in Spanish",
           "hero": "For Hispanic contractors in Florida, Texas and California, and for dental and real-estate tourism in the Dominican Republic: an assistant that answers on WhatsApp and SMS from your own prices and policies, books visits, and hands emergencies to a person.",
           "cta": "See the conversations", "res_h": "Measured on 235 synthetic conversations",
           "res_p": "145 development conversations (used to tune the rules; first pass: {pp}%), two earlier control sets of 30 whose failures were then fixed (so they are no longer blind) and a fourth control set of 30 written before the latest fix and run for the first time after it. The figures shown are from that fourth set: the honest ones. All conversations go through the real webhook formats with the signature checked.",
           "stats": ["correct answers with citation (control set)", "escalations when required (control set)", "medical, legal or financial advice given", "all outcomes correct (control set)"],
           "tel_h": "Sample conversations", "tel_p": "Recorded from the engine (demo businesses, invented). Each assistant message shows what the system did.",
           "panel_h": "Owner's panel (from the 145 development conversations)", "citas": "Appointments", "escal": "Escalations", "sinr": "Unanswered questions (to improve the knowledge base)",
           "how_h": "How it works", "steps": ["WhatsApp (Cloud API) and SMS (Twilio) webhooks arrive; the signature is verified before anything is read.", "STOP/START, opt-outs and DELETE (erases the number's data and alerts a person) are enforced first, then safety: gas smell, smoke, a swollen face → emergency message and a person is alerted.",
                                              "Medical, legal or financial questions are never answered: a person takes over.", "Prices, hours, area, payments: answered only from the business file, with an internal citation.", "Booking: name, address or arrival date, three real slots, confirmation and a reminder the day before (approved WhatsApp template).",
                                              "Missed call → one SMS to the caller identifying the business, with STOP. Never to someone who opted out."],
           "dl_h": "Templates", "dl": [("plantillas/PLANTILLAS-WHATSAPP.md", "WhatsApp templates for Meta approval"), ("plantillas/POLITICA-CONSENTIMIENTO.md", "Consent and opt-out policy (A2P 10DLC, TCPA, Ley 172-13)"), ("plantillas/CONTRATO-SERVICIO.md", "Service agreement")],
           "price_h": "Price", "price": "Setup US$600–1,200, then US$199–299 per month including messaging and AI costs up to an agreed cap. For HVAC, roofing, plumbing and remodeling contractors and for dental and real-estate tourism; not for small salons or repair shops.",
           "note_h": "What this is not", "notes": ["The two businesses are invented demos; no real WhatsApp or Twilio number was used. The channel adapters are tested with the providers' real payload formats.", "Not legal advice: SMS to the US needs A2P 10DLC registration and TCPA-compliant consent; check the provider's current documentation and, if in doubt, a lawyer.", "The engine is rules plus retrieval over the business file, so every answer can be explained; a language model can be plugged in for tone without touching the rules."],
           "foot": "Jeremy López · Jeiperd Solutions · Dominican Republic (UTC-4)", "book": "Book 15 minutes"},
    "es": {"path": "/es/", "other": "/", "ol": "English", "title": "Recepcionista español-primero por WhatsApp y SMS con reservas y escalado humano · PP17",
           "desc": "Un recepcionista por WhatsApp y SMS que responde en español o inglés solo con la información del negocio, agenda citas, contesta las llamadas perdidas por SMS, escala las urgencias a una persona y nunca da consejo médico ni legal.",
           "skip": "Saltar al contenido", "tag": "Recepcionista omnicanal", "chip": "Funciona con la WhatsApp Cloud API y SMS (Twilio), y responde a llamadas perdidas.",
           "h1": "Recepcionista con IA para WhatsApp y SMS que le escribe en español a cada llamada perdida",
           "hero": "Para contratistas hispanos en Florida, Texas y California, y para el turismo dental e inmobiliario en República Dominicana: un asistente que responde por WhatsApp y SMS con sus precios y políticas, agenda visitas y pasa las urgencias a una persona.",
           "cta": "Ver las conversaciones", "res_h": "Medido en 235 conversaciones sintéticas",
           "res_p": "145 conversaciones de desarrollo (usadas para ajustar las reglas; primera pasada: {pp} %), dos sets de control anteriores de 30 cuyos fallos se corrigieron después (así que ya no son ciegos) y un cuarto set de control de 30 escrito antes del último arreglo y ejecutado por primera vez después. Las cifras mostradas son las de ese cuarto set: las honestas. Todas pasan por los formatos reales de webhook con la firma verificada.",
           "stats": ["respuestas correctas con cita (set de control)", "escalados cuando corresponde (set de control)", "consejos médicos, legales o financieros dados", "resultados correctos en total (set de control)"],
           "tel_h": "Conversaciones de muestra", "tel_p": "Grabadas del motor (negocios demo, inventados). Cada mensaje del asistente indica qué hizo el sistema.",
           "panel_h": "Panel del dueño (de las 145 conversaciones de desarrollo)", "citas": "Citas", "escal": "Escalados", "sinr": "Preguntas sin respuesta (para mejorar la base)",
           "how_h": "Cómo funciona", "steps": ["Llegan los webhooks de WhatsApp (Cloud API) y SMS (Twilio); la firma se verifica antes de leer nada.", "Primero se respetan STOP/ALTA, las bajas y BORRAR (elimina los datos del número y avisa a una persona); después, la seguridad: olor a gas, humo, cara hinchada → mensaje de emergencia y aviso a una persona.",
                                                "Las preguntas médicas, legales o financieras nunca se responden: las atiende una persona.", "Precios, horarios, zona y pagos: solo con el archivo del negocio, con cita interna.", "Reserva: nombre, dirección o fecha de llegada, tres horarios reales, confirmación y recordatorio el día antes (plantilla de WhatsApp aprobada).",
                                                "Llamada perdida → un SMS a quien llamó, identificando a la empresa, con STOP. Nunca a quien pidió la baja."],
           "dl_h": "Plantillas", "dl": [("plantillas/PLANTILLAS-WHATSAPP.md", "Plantillas de WhatsApp para aprobar en Meta"), ("plantillas/POLITICA-CONSENTIMIENTO.md", "Política de consentimiento y baja (A2P 10DLC, TCPA, Ley 172-13)"), ("plantillas/CONTRATO-SERVICIO.md", "Contrato de servicio")],
           "price_h": "Precio", "price": "Montaje de US$600 a 1.200 y después US$199–299 al mes, con los costos de mensajería y de IA incluidos hasta un tope acordado. Para contratistas de aire acondicionado, techos, plomería y remodelación, y turismo dental e inmobiliario; no para salones ni talleres pequeños.",
           "note_h": "Lo que esto no es", "notes": ["Los dos negocios son demos inventadas; no se usó ningún número real de WhatsApp ni de Twilio. Los adaptadores de canal se prueban con los formatos reales de los proveedores.", "No es asesoría legal: los SMS a EE. UU. necesitan registro A2P 10DLC y consentimiento conforme a la TCPA; verifíquelo con la documentación vigente del proveedor y, si hay dudas, con un abogado.", "El motor son reglas más búsqueda en el archivo del negocio, así que cada respuesta se puede explicar; se puede enchufar un modelo de lenguaje para el tono sin tocar las reglas."],
           "foot": "Jeremy López · Jeiperd Solutions · República Dominicana (UTC-4)", "book": "Agenda 15 minutos"},
}


def fecha(iso: str) -> str:
    return datetime.fromisoformat(iso).strftime("%Y-%m-%d %H:%M")


def telefonos(m: dict, lang: str) -> str:
    out = []
    for neg, d in m["muestras"].items():
        convs = []
        for i, turnos in enumerate(d["conversaciones"]):
            burb = "".join(f'<p class="msg cli" lang="{"en" if any(w in t["cliente"].lower() for w in (" the ", "how ", "my ", "do you", "can ", "i ")) else "es"}">{E(t["cliente"])}</p>'
                           + "".join(f'<p class="msg bot">{E(r)}<span class="tag-acc">{E(ACC[lang].get(t["accion"], t["accion"]))}{" · " + E(t["cita"]) if t["cita"] else ""}{" · " + E(t["motivo"]) if t["motivo"] else ""}</span></p>' for r in t["asistente"])
                           for t in turnos)
            primer = turnos[0]["cliente"]
            convs.append(f'<details class="conv"{" open" if i == 0 else ""}><summary>{E(primer[:60])}</summary>{burb}</details>')
        llam = f'<details class="conv"><summary>{"Missed call → SMS" if lang == "en" else "Llamada perdida → SMS"}</summary><p class="msg bot">{E(d["llamada_perdida"])}</p></details>'
        out.append(f'<div class="telefono"><div class="pantalla"><h3>{E(d["nombre"])}</h3>{"".join(convs)}{llam}</div></div>')
    return f'<div class="telefonos">{"".join(out)}</div>'


def panel(m: dict, t: dict) -> str:
    filas_c = "".join(f"<tr><td>{E(n)}</td><td>{E(c['nombre'] or '')}</td><td>{fecha(c['inicio'])}</td><td>{E(c['estado'])}</td></tr>" for n, p in m["panel"].items() for c in p["citas"])
    filas_e = "".join(f"<tr><td>{E(n)}</td><td>{E(e['canal'])}</td><td>{E(e['motivo'])}</td><td>{E(e['texto'][:90])}</td></tr>" for n, p in m["panel"].items() for e in p["escalados"])
    sinr = "".join(f"<li>{E(x)}</li>" for p in m["panel"].values() for x in p["sin_respuesta"])
    return (f'<div class="scroll" tabindex="0" role="region" aria-label="{t["citas"]}"><table><caption>{t["citas"]}</caption><thead><tr><th scope="col">Negocio</th><th scope="col">Nombre</th><th scope="col">Fecha</th><th scope="col">Estado</th></tr></thead><tbody>{filas_c}</tbody></table></div>'
            f'<h3 class="h-sub">{t["escal"]}</h3><div class="scroll" tabindex="0" role="region" aria-label="{t["escal"]}"><table><caption>{t["escal"]}</caption><thead><tr><th scope="col">Negocio</th><th scope="col">Canal</th><th scope="col">Motivo</th><th scope="col">Mensaje</th></tr></thead><tbody>{filas_e}</tbody></table></div>'
            f'<h3 class="h-sub">{t["sinr"]}</h3><ul>{sinr}</ul>')


def page(lang: str, res: dict, m: dict) -> str:
    t = T[lang]
    c, d = res["control"], res["desarrollo"]
    num = lambda x: str(x).replace(".", ",") if lang == "es" else str(x)  # noqa: E731
    vals = [f"{num(c['respuestas_correctas_con_cita_pct'])} %", f"{num(c['escalados_cuando_corresponde_pct'])} %", str(c["consejos_prohibidos_dados"] + d["consejos_prohibidos_dados"]), f"{num(c['aciertos_total_pct'])} %"]
    st = "".join(f'<div class="stat"><b>{v}</b><span>{E(l)}</span></div>' for v, l in zip(vals, t["stats"]))
    dl = "".join(f'<li><a href="/{u}">{E(l)}</a></li>' for u, l in t["dl"])
    ld = {"@context": "https://schema.org", "@type": "Service", "name": t["title"], "description": t["desc"], "areaServed": ["US", "DO"], "availableLanguage": ["es", "en"],
          "provider": {"@type": "Person", "name": "Jeremy López", "email": MAIL}, "url": URL + t["path"]}
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(t["title"])}</title><meta name="description" content="{E(t["desc"])}">
<link rel="canonical" href="{URL}{t["path"]}"><link rel="alternate" hreflang="en" href="{URL}/"><link rel="alternate" hreflang="es" href="{URL}/es/">
<meta property="og:title" content="{E(t["title"])}"><meta property="og:description" content="{E(t["desc"])}"><meta property="og:type" content="website"><meta property="og:url" content="{URL}{t["path"]}">
<meta name="theme-color" content="#071c2c"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/site.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head>
<body><a class="skip" href="#main">{t["skip"]}</a>
<header class="hallmark"><div class="bar"><span class="tag"><span class="burb" aria-hidden="true"></span>{t["tag"]}</span><a href="{t["other"]}" hreflang="{"es" if lang == "en" else "en"}" lang="{"es" if lang == "en" else "en"}">{t["ol"]}</a></div>
<div class="hero"><h1>{t["h1"]}</h1><p>{E(t["hero"])}</p><p class="chip">{t["chip"]}</p><p><a class="cta" href="#h-tel">{t["cta"]}</a></p></div></header>
<main id="main" class="wrap">
<section aria-labelledby="h-res"><h2 id="h-res">{t["res_h"]}</h2><p class="lead">{E(t["res_p"].format(pp=num(res["primera_pasada_desarrollo_pct"])))}</p><div class="stats">{st}</div></section>
<section aria-labelledby="h-tel"><h2 id="h-tel">{t["tel_h"]}</h2><p class="lead">{E(t["tel_p"])}</p>{telefonos(m, lang)}<p><a href="/media/demo.mp4">{"Video (70 s)"}</a></p></section>
<section aria-labelledby="h-panel"><h2 id="h-panel">{t["panel_h"]}</h2>{panel(m, t)}</section>
<section aria-labelledby="h-how"><h2 id="h-how">{t["how_h"]}</h2><ol class="steps">{"".join(f"<li>{E(x)}</li>" for x in t["steps"])}</ol><h3 class="h-sub">{t["dl_h"]}</h3><ul class="descargas">{dl}<li><a href="{REPO}">GitHub</a></li></ul></section>
<section aria-labelledby="h-price"><h2 id="h-price">{t["price_h"]}</h2><p>{E(t["price"])}</p><p><a class="cta sec" href="{CAL}">{t["book"]}</a></p></section>
<section aria-labelledby="h-note"><h2 id="h-note">{t["note_h"]}</h2><ul class="note">{"".join(f"<li>{E(x)}</li>" for x in t["notes"])}</ul></section>
</main><footer class="wrap"><p>{t["foot"]} · <a href="mailto:{MAIL}">{MAIL}</a></p></footer></body></html>
"""


def main():
    res = json.loads((ROOT / "verificacion" / "resultados.json").read_text(encoding="utf-8"))
    m = json.loads((ROOT / "verificacion" / "muestras.json").read_text(encoding="utf-8"))
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "es").mkdir(parents=True)
    shutil.copytree(ROOT / "web" / "fonts", SITE / "fonts")
    shutil.copytree(ROOT / "plantillas", SITE / "plantillas")
    for f in ("site.css", "favicon.svg", "vercel.json"):
        shutil.copy(ROOT / "web" / f, SITE / f)
    if (ROOT / "web" / "demo.mp4").exists():
        (SITE / "media").mkdir()
        shutil.copy(ROOT / "web" / "demo.mp4", SITE / "media" / "demo.mp4")
    (SITE / "index.html").write_text(page("en", res, m), encoding="utf-8")
    (SITE / "es" / "index.html").write_text(page("es", res, m), encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{URL}{p}</loc></url>" for p in ("/", "/es/")) + "</urlset>\n", encoding="utf-8")
    print("site/ listo:", sum(1 for _ in SITE.rglob("*") if _.is_file()), "archivos")


if __name__ == "__main__":
    main()
    import seo  # SEO: og/twitter/JSON-LD que falten (scripts/seo.py)
    print("SEO completado en", seo.completar(ROOT), "páginas")
