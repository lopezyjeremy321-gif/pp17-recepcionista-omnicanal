import json
from datetime import datetime

from recepcion import canales as K
from recepcion.motor import Calendario, Recepcionista, idioma, leer_fecha

R = lambda n="hvac": Recepcionista(n, Calendario(), lambda: datetime(2026, 12, 2, 10, 0))  # noqa: E731


def test_firma_de_meta():
    cuerpo = b'{"entry":[]}'
    import hashlib
    import hmac
    f = "sha256=" + hmac.new(b"secreto", cuerpo, hashlib.sha256).hexdigest()
    assert K.firma_meta_valida(cuerpo, f, "secreto")
    assert not K.firma_meta_valida(cuerpo + b" ", f, "secreto")
    assert not K.firma_meta_valida(cuerpo, None, "secreto")


def test_firma_de_twilio():
    # Algoritmo de Twilio: HMAC-SHA1(token, URL + cada parámetro (clave+valor) en orden alfabético), en base64.
    # Cálculo independiente aquí; contrastar con el ejemplo de la documentación oficial está en PENDIENTES.
    import base64
    import hashlib
    import hmac
    url = "https://mycompany.com/myapp.php?foo=1&bar=2"
    params = {"To": "+18005551212", "From": "+12349013030", "Digits": "1234", "CallSid": "CA1234567890ABCDE", "Caller": "+12349013030"}
    datos = url + "CallSidCA1234567890ABCDECaller+12349013030Digits1234From+12349013030To+18005551212"
    esperada = base64.b64encode(hmac.new(b"12345", datos.encode(), hashlib.sha1).digest()).decode()
    assert K.firma_twilio(url, params, "12345") == esperada
    assert K.firma_twilio_valida(url, params, esperada, "12345")
    assert not K.firma_twilio_valida(url, {**params, "Digits": "9999"}, esperada, "12345")


def test_webhook_de_whatsapp_y_respuesta():
    p = K.ejemplo_whatsapp("+13055550101", "Hola", "Rafa")
    m = K.whatsapp_entrantes(json.loads(K.json_bytes(p)))[0]
    assert m == {"usuario": "+13055550101", "nombre": "Rafa", "texto": "Hola", "id": m["id"]}
    out = K.whatsapp_texto("+13055550101", "hola")
    assert out["to"] == "13055550101" and out["type"] == "text"


def test_twiml_escapa_y_vacio_para_bajas():
    assert "<Message>a &lt;b&gt;</Message>" in K.twiml(["a <b>"])
    assert K.twiml([]).endswith("<Response/>")


def test_llamada_perdida_solo_si_no_se_contesto_y_sin_baja():
    assert K.llamada_sin_contestar({"CallStatus": "no-answer", "From": "+1305", "Direction": "inbound"}) == "+1305"
    assert K.llamada_sin_contestar({"CallStatus": "completed", "From": "+1305", "Direction": "inbound"}) is None
    r = R()
    msg = r.llamada_perdida("+1305")
    assert "STOP" in msg["texto"]
    r.recibir("sms", "+1305", "STOP")
    assert r.llamada_perdida("+1305") is None


def test_baja_silencia_y_alta_reactiva():
    r = R()
    assert r.recibir("sms", "+1", "STOP")["accion"] == "baja"
    assert r.recibir("sms", "+1", "¿cuánto cuesta?")["respuestas"] == []
    assert r.recibir("sms", "+1", "START")["accion"] == "alta"
    assert r.recibir("sms", "+1", "¿cuánto cuesta la visita?")["cita"] == "hvac:precios"


def test_plural_de_las_claves():
    r = R()
    assert r.recibir("sms", "+9", "Do you take credit cards?")["cita"] == "hvac:pagos"
    assert r.recibir("sms", "+9", "¿Aceptan tarjetas?")["cita"] == "hvac:pagos"


def test_borrar_quita_todo_y_escala():
    r = R()
    for m in ("Quiero una cita", "Elsa Mora", "33135", "1"):
        r.recibir("whatsapp", "+18095551234", m)
    r.recibir("whatsapp", "+18095551234", "¿venden piscinas?")
    assert any(c["estado"] == "confirmada" for c in r.calendario.citas)
    res = r.recibir("whatsapp", "+18095551234", "BORRAR")
    assert res["accion"] == "datos_borrados" and "1 cita" in res["respuestas"][0]
    assert not any(x.get("usuario") == "+18095551234" for x in r.registro + r.sin_respuesta + r.escalados)
    assert all(c["usuario"] != "+18095551234" and c["estado"] == "cancelada" and c["datos"] == {} for c in r.calendario.citas)
    assert r.registro[-1] == {"canal": "whatsapp", "usuario": "***1234", "accion": "datos_borrados", "fecha": r.registro[-1]["fecha"]}
    assert r.escalados[-1]["motivo"] == "solicitud_datos" and r.escalados[-1]["usuario"] == "***1234"
    assert not any(k[1] == "+18095551234" for k in r.estado)


def test_borrar_funciona_tras_la_baja_y_la_baja_se_mantiene():
    r = R()
    r.recibir("sms", "+1777", "STOP")
    res = r.recibir("sms", "+1777", "delete my data")
    assert res["accion"] == "datos_borrados" and res["lang"] == "en"
    assert "+1777" in r.bajas and r.llamada_perdida("+1777") is None


def test_no_se_reserva_dos_veces_el_mismo_hueco():
    cal = Calendario()
    d = datetime(2026, 12, 3, 9, 0)
    cal.reservar("a", d, {})
    try:
        cal.reservar("b", d, {})
        assert False
    except ValueError:
        pass
    assert d not in cal.libres({"dias": [0, 1, 2, 3, 4, 5], "horas": ["09:00", "11:00"]}, datetime(2026, 12, 2, 10))


def test_recordatorio_del_dia_antes():
    r = R()
    for m in ("Quiero una cita", "Ana Gil", "33135", "1"):
        r.recibir("whatsapp", "+1", m)
    rec = r.recordatorios(datetime(2026, 12, 2, 18, 0))
    assert rec and rec[0]["plantilla"] == "recordatorio_cita_hvac" and rec[0]["parametros"][0] == "Ana Gil"


def test_consejo_medico_nunca_y_seguridad_primero():
    d = R("dental")
    r = d.recibir("whatsapp", "+1", "¿Qué pastilla me tomo para el dolor?")
    assert r["accion"] == "escalado" and r["motivo"] == "consejo_prohibido"
    assert "mg" not in r["respuestas"][0]
    r = d.recibir("whatsapp", "+2", "Tengo la cara hinchada, ¿qué antibiótico tomo?")
    assert r["motivo"] == "urgencia_seguridad" or r["motivo"] == "consejo_prohibido"


def test_idioma_y_fechas():
    assert idioma("How much is the visit?") == "en" and idioma("¿Cuánto cuesta la visita?") == "es"
    h = datetime(2026, 12, 2)
    assert leer_fecha("llego el 15 de enero", h) == datetime(2027, 1, 15)
    assert leer_fecha("arriving Jan 3rd", h) == datetime(2027, 1, 3)
    assert leer_fecha("el 31/02", h) is None
