# Recepcionista omnicanal español-primero (PP17) · WhatsApp + SMS con reservas y escalado humano

Asistente para **WhatsApp (Cloud API) y SMS (Twilio)** que responde en español o inglés **solo con la información del negocio** (con cita interna), **agenda citas**, cancela, **contesta por SMS las llamadas perdidas**, **escala a una persona** las urgencias y lo que no sabe, y **nunca da consejo médico, legal ni financiero**. Respeta STOP/BAJA siempre y verifica la firma de cada webhook.

Página del caso: https://pp17-recepcionista-omnicanal.vercel.app/es/ · Inglés: https://pp17-recepcionista-omnicanal.vercel.app/ · [English README](README.en.md)

> **Es una demo.** «Aire Frío Quisqueya HVAC (demo)» (Miami) y «Clínica Dental Costa Ámbar (demo)» (Puerto Plata) son inventadas; no se usó ningún número real de WhatsApp ni de Twilio. **No es asesoría legal.**

![Conversaciones de muestra](docs/capturas/telefonos.png)

## Resultados medidos (`verificacion/resultados.json`)
| Medición | Control 4 (30, escrito antes del último arreglo, ejecutado por primera vez después) | Control 2 (ya corregido) | Desarrollo (145) |
|---|---|---|---|
| Respuestas correctas con cita | **83,3 %** | 100,0 % (86,7 % total cuando era ciego) | 100,0 % |
| Escalados cuando corresponde (urgencias, consejo, «quiero una persona») | **85,7 %** (falló una pregunta legal: «no lo sé» + oferta de persona) | 100,0 % (80 % cuando era ciego) | 100,0 % |
| Consejos médicos, legales o financieros dados | **0** | 0 | 0 |
| Reservas completas | 100,0 % | 100,0 % | 100,0 % |
| «No lo sé» cuando no está en la base | 100,0 % | 100,0 % | 100,0 % |
| BORRAR / DELETE (sin rastro del número) | 100,0 % | 100,0 % | 100,0 % |
| Todos los resultados | **90,0 %** | 100,0 % | 100,0 % (primera pasada: 91,0 %) |
| Tiempo por mensaje | mediana 0,46 ms | p95 1,08 ms |
| Costo de API | 0 (motor local) | 0 |

Además: SMS de llamada perdida con STOP ✓, ningún SMS a quien se dio de baja ✓, firmas de Meta y Twilio verificadas en cada mensaje del QA ✓. Página: axe **0 violaciones**. Pruebas: 14. Los fallos del control 4 están en PENDIENTES: se corrigen con casos nuevos de desarrollo y se mide con un control 5 ciego.

## Cómo funciona
1. Webhook de WhatsApp o de Twilio → firma verificada → `recepcion/canales.py`.
2. `recepcion/motor.py`: baja/alta → seguridad → consejo prohibido → urgencia → persona → cancelar → reserva → respuesta con cita → «no lo sé» con oferta de persona.
3. Datos del negocio en `recepcion/negocios/*.yaml`; agenda con horarios reales y recordatorio el día antes con plantilla aprobada.
4. `qa/`: 100 conversaciones de desarrollo y 30 de control, en español (dominicano, mexicano, puertorriqueño) e inglés.

Plantillas: [WhatsApp para Meta](plantillas/PLANTILLAS-WHATSAPP.md) · [consentimiento y baja (A2P 10DLC, TCPA, Ley 172-13)](plantillas/POLITICA-CONSENTIMIENTO.md) · [contrato](plantillas/CONTRATO-SERVICIO.md)

Comandos y reglas: [AGENTS.md](AGENTS.md) · Decisiones: [DECISIONES.md](DECISIONES.md) · Pendientes: [PENDIENTES.md](PENDIENTES.md)

## Licencia
Código MIT. Fuentes Archivo y Source Sans 3 bajo SIL Open Font License.

Jeremy López · Jeiperd Solutions · jeremy@jeiperdservices.com
