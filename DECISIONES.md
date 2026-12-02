# Decisiones · PP17

1. **Dos demos de la lista v2**: «Aire Frío Quisqueya HVAC (demo)» en Miami (contratista hispano, llamadas perdidas, urgencias de calor y de gas) y «Clínica Dental Costa Ámbar (demo)» en Puerto Plata (turismo dental de la diáspora: cotiza y agenda por fecha de llegada, sin consejo médico). Ambas inventadas.
2. **Motor determinista** (reglas + búsqueda en el archivo del negocio) en lugar de un modelo de lenguaje: cada respuesta se puede explicar y medir, cuesta 0 por mensaje y responde en milisegundos. Un modelo se puede enchufar para el tono sin tocar las reglas de seguridad.
3. **Orden de las reglas**: baja/alta → inyección → seguridad → consejo prohibido → prioridad → persona → cancelar → reserva en curso → nueva reserva → respuesta con cita → saludo → «no lo sé» con oferta de persona. El consejo prohibido va antes que la prioridad para que «me duele, ¿qué pastilla tomo?» se trate como consejo médico.
4. **Pesos de búsqueda**: las palabras de intención («cuánto», «cuántos días», «garantía») pesan más; las genéricas («hacen», «fix», «servicios») pesan poco y solas no bastan para responder. Así «¿arreglan neveras?» da «no lo sé» en vez de la lista de servicios.
5. **Reglas sin tildes**: se comparan sobre el texto normalizado («técnico» = «tecnico»).
6. **Regex en YAML con comillas simples**: en comillas dobles, `\b` es un carácter de retroceso y rompía las palabras de intención (fallo encontrado y corregido).
7. **Dos sets de QA**: 100 conversaciones de desarrollo (primera pasada 91 %, tras ajustar 100 %) y 30 de control escritas después y nunca usadas para ajustar (96,7 %). Se publica la cifra de control.
8. **Canales con formatos reales**: carga del webhook de WhatsApp Cloud API, formulario de Twilio y TwiML; firmas HMAC verificadas. Sin cuentas en la demo.
9. **Llamada perdida**: un solo SMS a quien acaba de llamar y no fue atendido, identificando a la empresa y con STOP; nunca a quien se dio de baja.
10. **Página estática con conversaciones grabadas del motor** (no hay un número de WhatsApp público en la demo).
11. **Plurales y BORRAR (2026-12-02)**: las claves aceptan plural y se quitan repetidos tras normalizar tildes («cuánto»/«cuanto» contaban doble). El comando BORRAR/DELETE va antes del silencio por baja, para que quien se dio de baja también pueda pedir que se borren sus datos; la lista de bajas se conserva, porque es lo que impide volver a escribirle. Queda una constancia con el número enmascarado (últimos 4 dígitos) y un escalado «solicitud_datos» para que una persona confirme.
12. **Control 2**: el control 1 ya no es ciego (destapó el fallo de «cards»). Se escribió un control 2 de 30 conversaciones ANTES de tocar el motor y se publica su cifra (86,7 %, escalados 80 %), aunque baje respecto al 96,7 % anterior. Sus fallos no se corrigen mirándolo: se corrigen con frases nuevas en desarrollo y se mide con un control 3.

