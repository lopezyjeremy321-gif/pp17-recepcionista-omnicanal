# Política de consentimiento y baja (SMS y WhatsApp) · Consent and opt-out policy

> Plantilla técnica. No es asesoría legal: verifique con la documentación vigente del proveedor (Twilio, Meta) y, si hay dudas, con un abogado. / Technical template, not legal advice.

## EE. UU. (SMS)
- **Registro A2P 10DLC**: el número de empresa que envía SMS a EE. UU. debe tener la marca y la campaña registradas (a través de Twilio u otro proveedor) antes de enviar. / The business number must have its brand and campaign registered before sending.
- **TCPA**: solo se escribe a quien dio su consentimiento o inició el contacto. El mensaje de «llamada perdida» se envía únicamente al número que acaba de llamar a la empresa y no fue atendido, una sola vez, identificando a la empresa y con la opción de baja. / Only message people who consented or initiated contact. The missed-call text goes only to the number that just called and wasn't answered, once, identifying the business and with opt-out.
- **Baja**: STOP, BAJA, UNSUBSCRIBE → se confirma la baja y no se vuelve a escribir (el sistema lo bloquea, también para recordatorios y llamadas perdidas). START o ALTA reactiva. / STOP etc. → opt-out confirmed and enforced in code; START reactivates.
- Horario: no enviar mensajes no urgentes antes de las 8:00 ni después de las 21:00 hora local del cliente. / No non-urgent messages before 8:00 or after 21:00 local time.
- Nada de mensajes masivos no solicitados. / No unsolicited bulk messaging.

## WhatsApp
- El cliente escribe primero (o pidió que le escriban por WhatsApp). Las plantillas fuera de 24 h son de utilidad y aprobadas por Meta. / The customer writes first (or asked to be contacted). Templates outside 24 h are approved utility templates.

## República Dominicana (Ley 172-13 de protección de datos personales)
- Informar para qué se usan los datos (citas y cotizaciones), cuánto tiempo se guardan y cómo pedir acceso, rectificación o eliminación. / Inform purpose, retention and how to request access, correction or deletion.
- Para pacientes: el asistente no recoge historia clínica ni da consejo médico; los datos de salud los gestiona la clínica por sus canales. / The assistant does not collect medical history or give medical advice.

## Registro
Cada baja, alta y mensaje enviado queda registrado con fecha (`Recepcionista.registro`). / Every opt-out, opt-in and sent message is logged with a timestamp.
