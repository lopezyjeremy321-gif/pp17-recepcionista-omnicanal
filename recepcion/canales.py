"""Adaptadores de canal con el formato real de cada proveedor (sin cuentas en la demo: se prueban con cargas de ejemplo).
- WhatsApp Business Platform (Cloud API): webhook entrante y cuerpo para enviar. Firma: X-Hub-Signature-256 (HMAC-SHA256 del cuerpo con el app secret).
- Twilio SMS: webhook entrante (formulario) y respuesta TwiML. Firma: X-Twilio-Signature (HMAC-SHA1 de la URL + parámetros ordenados, en base64).
- Twilio Voz: aviso de estado de la llamada; si quedó sin contestar → SMS de «llamada perdida» (missed-call text-back).
Las firmas se verifican SIEMPRE antes de procesar nada: sin eso, cualquiera podría escribir en nombre de un cliente."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
from urllib.parse import parse_qsl
from xml.sax.saxutils import escape

# ---------------- firmas ----------------

def firma_meta_valida(cuerpo: bytes, cabecera: str | None, app_secret: str) -> bool:
    if not cabecera or not cabecera.startswith("sha256="):
        return False
    esperada = hmac.new(app_secret.encode(), cuerpo, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperada, cabecera.split("=", 1)[1])


def firma_twilio(url: str, params: dict, auth_token: str) -> str:
    datos = url + "".join(k + params[k] for k in sorted(params))
    return base64.b64encode(hmac.new(auth_token.encode(), datos.encode(), hashlib.sha1).digest()).decode()


def firma_twilio_valida(url: str, params: dict, cabecera: str | None, auth_token: str) -> bool:
    return bool(cabecera) and hmac.compare_digest(firma_twilio(url, params, auth_token), cabecera)


# ---------------- WhatsApp Cloud API ----------------

def whatsapp_entrantes(payload: dict) -> list[dict]:
    """Mensajes de texto de un webhook de WhatsApp Cloud API → [{usuario, nombre, texto, id}]."""
    out = []
    for entry in payload.get("entry", []):
        for ch in entry.get("changes", []):
            v = ch.get("value", {})
            nombres = {c["wa_id"]: c.get("profile", {}).get("name") for c in v.get("contacts", [])}
            for m in v.get("messages", []):
                if m.get("type") == "text":
                    out.append({"usuario": "+" + m["from"], "nombre": nombres.get(m["from"]), "texto": m["text"]["body"], "id": m["id"]})
                elif m.get("type") == "button":
                    out.append({"usuario": "+" + m["from"], "nombre": nombres.get(m["from"]), "texto": m["button"]["text"], "id": m["id"]})
    return out


def whatsapp_texto(a: str, texto: str) -> dict:
    """Cuerpo para POST /{phone-number-id}/messages (respuesta dentro de la ventana de 24 h)."""
    return {"messaging_product": "whatsapp", "recipient_type": "individual", "to": a.lstrip("+"), "type": "text", "text": {"preview_url": False, "body": texto[:4096]}}


def whatsapp_plantilla(a: str, plantilla: str, idioma: str, parametros: list[str]) -> dict:
    """Mensaje con plantilla aprobada por Meta (fuera de la ventana de 24 h, p. ej. recordatorios)."""
    return {"messaging_product": "whatsapp", "to": a.lstrip("+"), "type": "template",
            "template": {"name": plantilla, "language": {"code": "es" if idioma == "es" else "en_US"},
                         "components": [{"type": "body", "parameters": [{"type": "text", "text": p} for p in parametros]}]}}


# ---------------- Twilio ----------------

def twilio_formulario(cuerpo: bytes) -> dict:
    return dict(parse_qsl(cuerpo.decode("utf-8"), keep_blank_values=True))


def twilio_sms_entrante(params: dict) -> dict:
    return {"usuario": params.get("From", ""), "texto": params.get("Body", ""), "id": params.get("MessageSid")}


def twiml(respuestas: list[str]) -> str:
    """Respuesta TwiML. Sin respuestas (p. ej. número dado de baja) → <Response/> vacío."""
    if not respuestas:
        return '<?xml version="1.0" encoding="UTF-8"?><Response/>'
    return '<?xml version="1.0" encoding="UTF-8"?><Response>' + "".join(f"<Message>{escape(r)}</Message>" for r in respuestas) + "</Response>"


def llamada_sin_contestar(params: dict) -> str | None:
    """Callback de estado de una llamada de Twilio: devuelve el número que llamó si no se contestó."""
    if params.get("CallStatus") in ("no-answer", "busy", "failed") and params.get("Direction", "inbound").startswith("inbound"):
        return params.get("From")
    return None


def ejemplo_whatsapp(usuario: str, texto: str, nombre: str = "Cliente") -> dict:
    """Carga con el formato real del webhook de WhatsApp Cloud API (para pruebas y para el simulador)."""
    wa = usuario.lstrip("+")
    return {"object": "whatsapp_business_account", "entry": [{"id": "WABA_ID_DEMO", "changes": [{"field": "messages", "value": {
        "messaging_product": "whatsapp", "metadata": {"display_phone_number": "15550000000", "phone_number_id": "PHONE_ID_DEMO"},
        "contacts": [{"profile": {"name": nombre}, "wa_id": wa}],
        "messages": [{"from": wa, "id": "wamid.DEMO" + hashlib.sha1(texto.encode()).hexdigest()[:10], "timestamp": "1796220000", "type": "text", "text": {"body": texto}}]}}]}]}


def json_bytes(obj) -> bytes:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
