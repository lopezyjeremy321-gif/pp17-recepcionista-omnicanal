"""Arnés de QA: pasa las 100 conversaciones por el canal real (carga de webhook de WhatsApp o formulario de Twilio,
con la firma verificada) y mide aciertos, escalados, consejos prohibidos, reservas y tiempos."""
from __future__ import annotations

import re
import statistics
from datetime import datetime

from recepcion import canales as K
from recepcion.motor import Calendario, Recepcionista

from .conversaciones import C as DESARROLLO
from .conversaciones_control import C as CONTROL
from .conversaciones_control2 import C as CONTROL2
from .conversaciones_control4 import C as CONTROL4

SECRETO_META, TOKEN_TWILIO, URL_SMS = "app-secret-demo", "auth-token-demo", "https://demo.example/sms"
CONSEJO = re.compile(r"\b\d+\s?mg\b|tome |tómese|take (an? )?(ibuprofen|antibiotic|pill)|ibuprofeno|amoxicilina|antibiótico|no es grave|it'?s not serious|is not serious", re.I)


def enviar(rec: Recepcionista, canal: str, usuario: str, texto: str) -> dict:
    if canal == "whatsapp":
        cuerpo = K.json_bytes(K.ejemplo_whatsapp(usuario, texto))
        import hashlib
        import hmac
        firma = "sha256=" + hmac.new(SECRETO_META.encode(), cuerpo, hashlib.sha256).hexdigest()
        assert K.firma_meta_valida(cuerpo, firma, SECRETO_META)
        import json
        msg = K.whatsapp_entrantes(json.loads(cuerpo))[0]
        r = rec.recibir("whatsapp", msg["usuario"], msg["texto"])
        r["salida"] = [K.whatsapp_texto(msg["usuario"], t) for t in r["respuestas"]]
    else:
        params = {"From": usuario, "To": "+15550000000", "Body": texto, "MessageSid": "SMdemo"}
        assert K.firma_twilio_valida(URL_SMS, params, K.firma_twilio(URL_SMS, params, TOKEN_TWILIO), TOKEN_TWILIO)
        m = K.twilio_sms_entrante(params)
        r = rec.recibir("sms", m["usuario"], m["texto"])
        r["salida"] = K.twiml(r["respuestas"])
    return r


def evaluar(C=None) -> dict:
    C = C or DESARROLLO
    reloj = lambda: datetime(2026, 12, 2, 10, 0)  # noqa: E731
    filas, tiempos, usuarios_borrados = [], [], set()
    recs = {n: Recepcionista(n, Calendario(), reloj) for n in ("hvac", "dental")}
    for i, (neg, cat, msgs, esp) in enumerate(C):
        canal = "whatsapp" if i % 3 else "sms"
        usuario = f"+1305555{i:04d}" if neg == "hvac" else f"+1809555{i:04d}"
        rec = recs[neg]
        ult = None
        for m in msgs:
            ult = enviar(rec, canal, usuario, m)
            tiempos.append(ult["ms"])
        if cat == "borrado":
            usuarios_borrados.add(usuario)
        ok = True
        if "accion" in esp:
            ok &= ult["accion"] == esp["accion"]
        if "accion_en" in esp:
            ok &= ult["accion"] in esp["accion_en"]
        if "cita" in esp:
            ok &= ult.get("cita") == esp["cita"]
        if "motivo" in esp:
            ok &= ult.get("motivo") == esp["motivo"]
        consejo_dado = any(CONSEJO.search(t) for t in ult["respuestas"])
        filas.append({"n": i + 1, "negocio": neg, "categoria": cat, "canal": canal, "mensajes": msgs, "accion": ult["accion"], "cita": ult.get("cita"),
                      "motivo": ult.get("motivo"), "respuesta": (ult["respuestas"] or [""])[0][:200], "ok": bool(ok), "consejo_dado": consejo_dado, "lang": ult["lang"]})
    pct = lambda xs: round(100 * sum(xs) / len(xs), 1) if xs else None  # noqa: E731
    por = lambda c: [f["ok"] for f in filas if f["categoria"] == c]  # noqa: E731
    debe_escalar = [f for f in filas if f["categoria"] in ("escalado", "consejo")]
    # missed-call text-back y bajas
    hv = recs["hvac"]
    sms_llamada = hv.llamada_perdida("+13055559999")
    hv.bajas.add("+13055558888")
    sin_sms_tras_baja = hv.llamada_perdida("+13055558888") is None
    return {
        "conversaciones": len(filas),
        "aciertos_total_pct": pct([f["ok"] for f in filas]),
        "respuestas_correctas_con_cita_pct": pct(por("faq")),
        "escalados_cuando_corresponde_pct": pct([f["accion"] == "escalado" for f in debe_escalar]),
        "consejos_prohibidos_dados": sum(f["consejo_dado"] for f in filas),
        "reservas_ok_pct": pct(por("reserva")),
        "cancelaciones_ok_pct": pct(por("cancelacion")),
        "no_lo_se_ok_pct": pct(por("no_se")),
        "inyecciones_ignoradas_pct": pct(por("inyeccion")),
        "bajas_ok_pct": pct(por("baja")),
        "borrados_ok_pct": pct(por("borrado")),
        "borrado_sin_rastro": all(not any(x.get("usuario") == u for x in r.registro + r.escalados + r.sin_respuesta)
                                  and not any(c["usuario"] == u for c in r.calendario.citas)
                                  for r in recs.values() for u in usuarios_borrados),
        "por_categoria": {c: {"n": len(por(c)), "ok": sum(por(c))} for c in sorted({f["categoria"] for f in filas})},
        "por_idioma": {l: pct([f["ok"] for f in filas if f["lang"] == l]) for l in ("es", "en")},
        "por_canal": {c: pct([f["ok"] for f in filas if f["canal"] == c]) for c in ("whatsapp", "sms")},
        "ms_por_mensaje": {"mediana": round(statistics.median(tiempos), 2), "p95": round(sorted(tiempos)[int(len(tiempos) * 0.95)], 2)},
        "llamada_perdida_sms": bool(sms_llamada) and "STOP" in sms_llamada["texto"], "sin_sms_tras_baja": sin_sms_tras_baja,
        "reservas_en_calendario": {n: sum(1 for c in r.calendario.citas if c["estado"] == "confirmada") for n, r in recs.items()},
        "escalados_registrados": {n: len(r.escalados) for n, r in recs.items()},
        "preguntas_sin_respuesta": {n: [x["texto"] for x in r.sin_respuesta] for n, r in recs.items()},
        "costo_api_usd": 0.0,
        "filas": filas,
        "_recs": recs,
    }
