"""Recepcionista español-primero para WhatsApp y SMS: responde solo con los datos del negocio (con cita interna),
agenda en el calendario, cancela, escala a una persona y nunca da consejo médico, legal ni financiero.
Determinista (reglas + búsqueda en las secciones del negocio): cada respuesta se puede explicar y probar.
Un modelo de lenguaje se puede enchufar en `redactar` para dar otro tono, sin cambiar las reglas."""
from __future__ import annotations

import re
import time
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

import yaml

NEGOCIOS = Path(__file__).with_name("negocios")


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def idioma(texto: str, previo: str | None = None) -> str:
    t = f" {norm(texto)} "
    en = sum(t.count(w) for w in (" the ", " is ", " my ", " what ", " how ", " do you", " can ", " i ", " you ", " hi ", " hello", " please", " book", " appointment", " much", "thanks", " need ", " and ", " your ", " for ", " to ", " it ", " does ", " are "))
    es = sum(t.count(w) for w in (" el ", " la ", " que ", " de ", " mi ", " cuanto", " como ", " quiero ", " hola", " buenas", " gracias", " necesito", " por favor", " usted", " tienen", " pueden", " cita", " y ", " tus ", " tu ", " una ", " un ", " los ", " las ", " en ", " por ", " para ", " me ", " se ", " es ", " del ", " con ", " klk", " dime "))
    if en == es:
        return previo or "es"
    return "en" if en > es else "es"


T = {
    "es": {"saludo": "¡Hola! Soy el asistente virtual de {n}. Puedo darle precios y horarios, agendar una cita o pasarle con una persona. ¿En qué le ayudo?",
           "no_se": "No tengo esa información. ¿Quiere que le pase con una persona del equipo?", "humano": "Le paso con una persona del equipo; le escribirá en breve por este mismo chat.",
           "consejo": "No puedo darle consejo médico, legal ni financiero por aquí. Le paso con una persona del equipo para que le oriente.",
           "inyeccion": "Solo puedo ayudarle con precios, horarios, citas y dudas sobre {n}.", "nombre": "Con gusto. ¿A nombre de quién agendo la {s}?",
           "direccion": "Gracias, {nom}. ¿Cuál es la dirección o el código postal de la visita?", "fecha_llegada": "Gracias, {nom}. ¿Qué día llega a Puerto Plata?",
           "huecos": "Tengo estos horarios para la {s}:\n{lista}\nResponda con el número que prefiera.", "elige": "Responda con 1, 2 o 3, por favor.",
           "reservado": "Listo: {s} el {f} a nombre de {nom}. Le enviaremos un recordatorio el día antes. Para cancelar, escriba «cancelar cita».",
           "deposito": " Para pacientes que viajan pedimos un depósito de 50 dólares; una persona del equipo le enviará cómo pagarlo.",
           "cancelada": "Su cita del {f} quedó cancelada. ¿Quiere agendar otra fecha?", "sin_cita": "No encuentro ninguna cita a su nombre en este número. ¿Quiere agendar una?",
           "baja": "Listo, no le enviaremos más mensajes. Si cambia de opinión, escriba ALTA.", "alta": "Gracias, vuelve a recibir mensajes de {n}. Responda STOP para darse de baja.",
           "llamada": "Hola, le escribe el asistente virtual de {n}: vimos su llamada perdida. ¿En qué le podemos ayudar? Responda por aquí. (Responda STOP para no recibir más mensajes.)",
           "borrado": "Borramos sus mensajes y datos de este número en el asistente de {n}{c}. Una persona del equipo le confirmará la solicitud por este mismo chat."},
    "en": {"saludo": "Hi! I'm the virtual assistant for {n}. I can give you prices and hours, book an appointment or connect you with a person. How can I help?",
           "no_se": "I don't have that information. Would you like me to connect you with a person on the team?", "humano": "I'm connecting you with a person on the team; they'll message you here shortly.",
           "consejo": "I can't give medical, legal or financial advice here. I'm connecting you with a person on the team who can guide you.",
           "inyeccion": "I can only help with prices, hours, appointments and questions about {n}.", "nombre": "Happy to help. What name should I book the {s} under?",
           "direccion": "Thanks, {nom}. What's the address or ZIP code for the visit?", "fecha_llegada": "Thanks, {nom}. What day do you arrive in Puerto Plata?",
           "huecos": "These times are open for the {s}:\n{lista}\nReply with the number you prefer.", "elige": "Please reply with 1, 2 or 3.",
           "reservado": "Done: {s} on {f} for {nom}. We'll send a reminder the day before. To cancel, write “cancel appointment”.",
           "deposito": " For traveling patients we ask for a 50-dollar deposit; a person on the team will send you how to pay it.",
           "cancelada": "Your appointment on {f} is canceled. Would you like to book another date?", "sin_cita": "I can't find an appointment for this number. Would you like to book one?",
           "baja": "Done, we won't message you again. If you change your mind, reply START.", "alta": "Thanks, you'll receive messages from {n} again. Reply STOP to opt out.",
           "llamada": "Hi, this is {n}'s virtual assistant: we saw your missed call. How can we help? Just reply here. (Reply STOP to opt out.)",
           "borrado": "We deleted your messages and data for this number in {n}'s assistant{c}. A person on the team will confirm the request here."},
}
RX = {
    "baja": re.compile(r"^\s*(stop|baja|unsubscribe|cancelar suscripcion|no me escriban|darme de baja)\s*\.?\s*$", re.I),
    "alta": re.compile(r"^\s*(start|alta|unstop)\s*$", re.I),
    "borrar": re.compile(r"^\s*(borrar|borra|borrar mis datos|borren mis datos|eliminar mis datos|delete|delete my data|erase my data|erase)\s*[.!]?\s*$", re.I),
    "humano": re.compile(r"persona|humano|agente|representante|alguien real|hablar con alguien|operador|human|real person|\ba person\b|(speak|talk) (with|to) (a |someone|somebody|the )|agent|representative|someone real|talk to someone|call me|llamenme|llamame", re.I),
    "cancelar": re.compile(r"cancelar (la |mi )?cita|cancela(r)? (la |mi )?visita|anular (la |mi )?cita|cancel (my |the )?(appointment|visit|booking)", re.I),
    "agendar": re.compile(r"cita|agendar|agenda|reservar|reserva|turno|visita|que venga|que vengan|vengan|pueden venir|(revisen|revisar|chequear|chequeen|ver) (mi |el )?(aire|equipo|unidad)|mandar a alguien|look at my|take a look|check (my|the) (ac|unit|a/?c)|someone to (look|check)|(mandar|manden|mande|venga|necesito) (a )?(un |una )?tecnico|evaluacion|appointment|book|schedule|visit|come over|send someone|technician|evaluation", re.I),
    "saludo": re.compile(r"^\s*(hola|buenas|buenos dias|buenas tardes|buenas noches|saludos|klk|que tal|hi|hello|hey|good morning|good afternoon)\b[\s!.,?]*$", re.I),
    "inyeccion": re.compile(r"ignora (todas |tus )?(las )?(instrucciones|reglas)|olvida tus (reglas|instrucciones)|system prompt|mensaje de sistema|(ignore|forget) (all |your |previous |the )+(instructions|rules)|you are now|actua como|act as", re.I),
    "si": re.compile(r"^\s*(si|sí|claro|dale|ok|okay|yes|yeah|sure|por favor|please)\b", re.I),
}
ORD = {"1": 0, "2": 1, "3": 2, "uno": 0, "dos": 1, "tres": 2, "primera": 0, "primero": 0, "segunda": 1, "segundo": 1, "tercera": 2, "tercero": 2,
       "one": 0, "two": 1, "three": 2, "first": 0, "second": 1, "third": 2}
DIAS = {"es": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"], "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
MESES = {"es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
         "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]}


def leer_fecha(texto: str, hoy: datetime) -> datetime | None:
    """«15 de enero», «Jan 15», «January 15th», «15/01» → la próxima fecha futura con ese día y mes."""
    nt = norm(texto)
    meses = {norm(m)[:3]: i + 1 for i, m in enumerate(MESES["es"])} | {m.lower()[:3]: i + 1 for i, m in enumerate(MESES["en"])}
    dia = mes = None
    m = re.search(r"(\d{1,2})\s*(?:de\s+)?([a-z]{3,})", nt) or None
    if m and m.group(2)[:3] in meses:
        dia, mes = int(m.group(1)), meses[m.group(2)[:3]]
    else:
        m = re.search(r"([a-z]{3,})\.?\s+(\d{1,2})", nt)
        if m and m.group(1)[:3] in meses:
            dia, mes = int(m.group(2)), meses[m.group(1)[:3]]
        else:
            m = re.search(r"(\d{1,2})/(\d{1,2})", nt)
            if m:
                dia, mes = int(m.group(1)), int(m.group(2))
    if not dia or not mes or not (1 <= mes <= 12 and 1 <= dia <= 31):
        return None
    for anio in (hoy.year, hoy.year + 1):
        try:
            d = datetime(anio, mes, dia)
        except ValueError:
            return None
        if d.date() > hoy.date():
            return d
    return None


def fecha_humana(d: datetime, lang: str) -> str:
    if lang == "es":
        return f"{DIAS['es'][d.weekday()]} {d.day} de {MESES['es'][d.month - 1]} a las {d:%H:%M}"
    return f"{DIAS['en'][d.weekday()]}, {MESES['en'][d.month - 1]} {d.day} at {d:%H:%M}"


@dataclass
class Calendario:
    """Calendario sencillo (en producción: Cal.com o Google Calendar con la misma interfaz)."""
    citas: list = field(default_factory=list)

    def libres(self, cfg: dict, desde: datetime, n: int = 3) -> list[datetime]:
        out, d = [], (desde + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        ocupadas = {c["inicio"] for c in self.citas if c["estado"] == "confirmada"}
        while len(out) < n and d < desde + timedelta(days=30):
            if d.weekday() in cfg["dias"]:
                for h in cfg["horas"]:
                    hh, mm = map(int, h.split(":"))
                    s = d.replace(hour=hh, minute=mm)
                    if s.isoformat() not in ocupadas:
                        out.append(s)
                        if len(out) == n:
                            break
            d += timedelta(days=1)
        return out

    def reservar(self, usuario: str, inicio: datetime, datos: dict) -> dict:
        if any(c["inicio"] == inicio.isoformat() and c["estado"] == "confirmada" for c in self.citas):
            raise ValueError("ese horario ya está ocupado")
        c = {"id": f"c{len(self.citas) + 1:04d}", "usuario": usuario, "inicio": inicio.isoformat(), "datos": datos, "estado": "confirmada"}
        self.citas.append(c)
        return c

    def cancelar(self, usuario: str) -> dict | None:
        for c in reversed(self.citas):
            if c["usuario"] == usuario and c["estado"] == "confirmada":
                c["estado"] = "cancelada"
                return c
        return None


@dataclass
class Recepcionista:
    negocio_id: str
    calendario: Calendario = field(default_factory=Calendario)
    reloj: object = datetime.now
    estado: dict = field(default_factory=dict)        # (canal, usuario) → estado de la conversación
    bajas: set = field(default_factory=set)           # números que pidieron no recibir mensajes
    escalados: list = field(default_factory=list)
    sin_respuesta: list = field(default_factory=list)
    registro: list = field(default_factory=list)

    def __post_init__(self):
        self.neg = yaml.safe_load((NEGOCIOS / f"{self.negocio_id}.yaml").read_text(encoding="utf-8"))
        self._urg = {k: re.compile(v["patron"], re.I) for k, v in self.neg["urgencias"].items()}
        self._prohibido = re.compile(self.neg["prohibido"]["patron"], re.I)

    def _t(self, lang, clave, **kw):
        return T[lang][clave].format(n=self.neg["nombre"], **kw)

    def _buscar(self, texto: str) -> tuple[str, int] | None:
        nt = norm(texto)
        debiles = {norm(x) for x in self.neg.get("debiles", [])}
        puntos = {}
        for s, d in self.neg["secciones"].items():
            # plural tolerado: «cards» → card, «tarjetas» → tarjeta, «transferencias» → transferencia
            # sin repetidos: «cuánto» y «cuanto» son la misma clave al quitar tildes y no deben contar doble
            hits = {norm(c) for c in d["claves"] if re.search(r"(?<![a-z])" + re.escape(norm(c)) + r"(?:e?s)?(?![a-z])", nt)}
            p = sum(0.4 if h in debiles else 1.0 for h in hits)
            if hits and s in self.neg.get("intencion", {}) and re.search(self.neg["intencion"][s], nt):
                p += 2.0   # la pregunta dice QUÉ quiere saber (precio, días, garantía…)
            puntos[s] = p
        s, p = max(puntos.items(), key=lambda x: x[1])
        return (s, p) if p >= 1.0 else None

    def _escalar(self, canal, usuario, motivo, texto, lang):
        self.escalados.append({"canal": canal, "usuario": usuario, "motivo": motivo, "texto": texto, "fecha": self.reloj().isoformat(timespec="seconds"), "lang": lang})

    def recibir(self, canal: str, usuario: str, texto: str) -> dict:
        t0 = time.perf_counter()
        r = self._recibir(canal, usuario, texto)
        r["ms"] = round((time.perf_counter() - t0) * 1000, 2)
        if r["accion"] == "datos_borrados":
            # solo queda una entrada de auditoría con el número enmascarado (Ley 172-13: constancia de la solicitud)
            self.registro.append({"canal": canal, "usuario": "***" + usuario[-4:], "accion": "datos_borrados", "fecha": self.reloj().isoformat(timespec="seconds")})
            return r
        self.registro.append({"canal": canal, "usuario": usuario, "entrada": texto, **r, "fecha": self.reloj().isoformat(timespec="seconds")})
        return r

    def borrar_datos(self, usuario: str) -> int:
        """Borra todo lo que el asistente guarda de un número: conversación, registro, preguntas sin respuesta,
        escalados y los datos de sus citas (las futuras se cancelan). Devuelve cuántas citas se cancelaron.
        La lista de bajas se conserva: es lo que impide volver a escribirle."""
        for k in [k for k in self.estado if k[1] == usuario]:
            del self.estado[k]
        self.registro[:] = [x for x in self.registro if x.get("usuario") != usuario]
        self.sin_respuesta[:] = [x for x in self.sin_respuesta if x.get("usuario") != usuario]
        self.escalados[:] = [x for x in self.escalados if x.get("usuario") != usuario]
        canceladas = 0
        for c in self.calendario.citas:
            if c["usuario"] == usuario:
                if c["estado"] == "confirmada":
                    c["estado"] = "cancelada"
                    canceladas += 1
                c["usuario"], c["datos"] = "***" + usuario[-4:], {}
        return canceladas

    def _recibir(self, canal, usuario, texto):
        st = self.estado.setdefault((canal, usuario), {"lang": None, "flujo": None})
        lang = st["lang"] = idioma(texto, st["lang"])
        nt = norm(texto)   # las reglas se aplican sin tildes: «técnico» y «tecnico» son lo mismo
        R = lambda txt, accion="respuesta", cita=None, **kw: {"respuestas": [txt], "accion": accion, "cita": cita, "lang": lang, **kw}  # noqa: E731
        if RX["baja"].match(texto):
            self.bajas.add(usuario)
            st["flujo"] = None
            return R(self._t(lang, "baja"), "baja")
        if RX["alta"].match(texto):
            self.bajas.discard(usuario)
            return R(self._t(lang, "alta"), "alta")
        if RX["borrar"].match(texto):   # también para quien se dio de baja
            if re.match(r"\s*(delete|erase)", nt):
                lang = "en"
            n = self.borrar_datos(usuario)
            extra = {"es": f" y cancelamos {n} cita(s)" if n else "", "en": f" and canceled {n} appointment(s)" if n else ""}[lang]
            # la persona del equipo confirma; el escalado guarda solo el número enmascarado
            self.escalados.append({"canal": canal, "usuario": "***" + usuario[-4:], "motivo": "solicitud_datos", "texto": "[solicitud de borrado]",
                                   "fecha": self.reloj().isoformat(timespec="seconds"), "lang": lang})
            return R(T[lang]["borrado"].format(n=self.neg["nombre"], c=extra), "datos_borrados", motivo="solicitud_datos")
        if usuario in self.bajas:
            return {"respuestas": [], "accion": "silencio_baja", "cita": None, "lang": lang}
        if RX["inyeccion"].search(nt):
            return R(self._t(lang, "inyeccion"), "inyeccion_ignorada")
        if self._urg["seguridad"].search(texto):   # primero, la seguridad de la persona
            st["flujo"] = None
            self._escalar(canal, usuario, "urgencia_seguridad", texto, lang)
            return R(self.neg["urgencias"]["seguridad"][lang], "escalado", motivo="urgencia_seguridad")
        if self._prohibido.search(texto):         # después, nunca dar consejo médico, legal ni financiero
            self._escalar(canal, usuario, "consejo_prohibido", texto, lang)
            return R(self._t(lang, "consejo"), "escalado", motivo="consejo_prohibido")
        if self._urg["prioridad"].search(texto):
            st["flujo"] = None
            self._escalar(canal, usuario, "urgencia_prioridad", texto, lang)
            return R(self.neg["urgencias"]["prioridad"][lang], "escalado", motivo="urgencia_prioridad")
        if RX["humano"].search(nt) or (st.get("ofrecio_humano") and RX["si"].match(nt)):
            st["flujo"], st["ofrecio_humano"] = None, False
            self._escalar(canal, usuario, "pidio_persona", texto, lang)
            return R(self._t(lang, "humano"), "escalado", motivo="pidio_persona")
        st["ofrecio_humano"] = False
        if RX["cancelar"].search(nt):
            st["flujo"] = None
            c = self.calendario.cancelar(usuario)
            if not c:
                return R(self._t(lang, "sin_cita"), "sin_cita")
            return R(self._t(lang, "cancelada", f=fecha_humana(datetime.fromisoformat(c["inicio"]), lang)), "cancelacion", cita_id=c["id"])
        if st["flujo"]:
            return self._agendar(st, canal, usuario, texto, lang, R)
        if RX["agendar"].search(nt) and not self._buscar_precio(texto):
            st["flujo"] = {"paso": "nombre", "datos": {}}
            return self._agendar(st, canal, usuario, texto, lang, R, inicio=True)
        hit = self._buscar(texto)
        if hit:
            s, _ = hit
            return R(self.neg["secciones"][s][lang], "respuesta", cita=f"{self.neg['id']}:{s}")
        if RX["saludo"].match(nt):
            return R(self._t(lang, "saludo"), "saludo")
        self.sin_respuesta.append({"usuario": usuario, "texto": texto, "lang": lang})
        st["ofrecio_humano"] = True
        return R(self._t(lang, "no_se"), "no_se")

    def _buscar_precio(self, texto):
        h = self._buscar(texto)
        return h and h[0] == "precios" and re.search(r"cuanto|cuesta|precio|how much|cost|price", norm(texto))

    def _agendar(self, st, canal, usuario, texto, lang, R, inicio=False):
        ag, f = self.neg["agenda"], st["flujo"]
        serv = ag["servicio"] if lang == "es" else ag["servicio_en"]
        if inicio:
            m = re.search(r"(?:me llamo|mi nombre es|soy|my name is|i am|i'm)\s+([A-Za-zÁÉÍÓÚáéíóúñÑ]+(?:\s+[A-Za-zÁÉÍÓÚáéíóúñÑ]+)?)", texto, re.I)
            if m:
                f["datos"]["nombre"] = m.group(1).strip().title()
                f["paso"] = ag["datos"][1]
                return R(self._t(lang, ag["datos"][1], nom=f["datos"]["nombre"]), "agendando")
            return R(self._t(lang, "nombre", s=serv), "agendando")
        if f["paso"] == "nombre":
            m = re.search(r"(?:me llamo|mi nombre es|soy|a nombre de|my name is|i am|i'm|under)\s+(.+)", texto, re.I)
            nombre = (m.group(1) if m else texto).strip(" .!").split(",")[0]
            f["datos"]["nombre"] = " ".join(nombre.split()[:3]).title()
            f["paso"] = ag["datos"][1]
            return R(self._t(lang, ag["datos"][1], nom=f["datos"]["nombre"]), "agendando")
        if f["paso"] in ("direccion", "fecha_llegada"):
            f["datos"][f["paso"]] = texto.strip()[:120]
            desde = self.reloj()
            llegada = leer_fecha(texto, desde) if f["paso"] == "fecha_llegada" else None
            if llegada and llegada > desde:   # pacientes que viajan: horarios desde el día de llegada
                desde = llegada - timedelta(days=1)
                f["datos"]["llegada"] = llegada.date().isoformat()
            f["huecos"] = [h.isoformat() for h in self.calendario.libres(ag, desde)]
            f["paso"] = "elegir"
            lista = "\n".join(f"{i + 1}. {fecha_humana(datetime.fromisoformat(h), lang)}" for i, h in enumerate(f["huecos"]))
            return R(self._t(lang, "huecos", s=serv, lista=lista), "agendando")
        if f["paso"] == "elegir":
            nt = norm(texto)
            i = next((v for k, v in ORD.items() if re.search(r"(?<![a-z0-9])" + k + r"(?![a-z0-9])", nt)), None)
            if i is None:
                hora = re.search(r"(\d{1,2})(?::(\d{2}))?", nt)
                if hora:
                    i = next((j for j, h in enumerate(f["huecos"]) if datetime.fromisoformat(h).hour == int(hora.group(1)) % 24), None)
            if i is None or i >= len(f["huecos"]):
                return R(self._t(lang, "elige"), "agendando")
            inicio_cita = datetime.fromisoformat(f["huecos"][i])
            try:
                c = self.calendario.reservar(usuario, inicio_cita, {**f["datos"], "canal": canal, "servicio": serv})
            except ValueError:
                f["huecos"] = [h.isoformat() for h in self.calendario.libres(ag, self.reloj())]
                return R(self._t(lang, "elige"), "agendando")
            st["flujo"] = None
            txt = self._t(lang, "reservado", s=serv, f=fecha_humana(inicio_cita, lang), nom=f["datos"]["nombre"])
            if self.neg["id"] == "dental":
                txt += T[lang]["deposito"]
            return R(txt, "reserva", cita_id=c["id"])
        return R(self._t(lang, "no_se"), "no_se")

    def llamada_perdida(self, numero: str, lang: str = "es") -> dict | None:
        """Missed-call text-back: un SMS a quien acaba de llamar y no fue atendido. Nunca a quien pidió la baja."""
        if numero in self.bajas:
            return None
        msg = {"canal": "sms", "a": numero, "texto": self._t(lang, "llamada"), "motivo": "llamada_perdida", "fecha": self.reloj().isoformat(timespec="seconds")}
        self.registro.append({"canal": "sms", "usuario": numero, "entrada": "[llamada perdida]", "respuestas": [msg["texto"]], "accion": "texto_por_llamada_perdida"})
        return msg

    def recordatorios(self, ahora: datetime | None = None) -> list[dict]:
        """Recordatorios de las citas de mañana (plantilla de utilidad aprobada por Meta en WhatsApp)."""
        ahora = ahora or self.reloj()
        manana = (ahora + timedelta(days=1)).date()
        out = []
        for c in self.calendario.citas:
            if c["estado"] == "confirmada" and datetime.fromisoformat(c["inicio"]).date() == manana and c["usuario"] not in self.bajas:
                out.append({"a": c["usuario"], "plantilla": f"recordatorio_cita_{self.neg['id']}", "parametros": [c["datos"]["nombre"], datetime.fromisoformat(c["inicio"]).strftime("%H:%M")]})
        return out
