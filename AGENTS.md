# AGENTS.md · PP17 Recepcionista omnicanal español-primero (WhatsApp + SMS)

## Comandos (siempre con `.venv/Scripts/python.exe`)
| Qué | Comando |
|---|---|
| Datos de cada negocio | `recepcion/negocios/{hvac,dental}.yaml` (secciones con claves, urgencias, agenda, temas prohibidos) |
| QA (100 de desarrollo + 30 de control) y muestras | `python scripts/medir.py` → `verificacion/resultados.json` |
| Página del caso | `python scripts/video_demo.py`, `python scripts/build_site.py`, `python scripts/verify_site.py` |
| Pruebas | `python -m pytest -q tests` |
| Desplegar | `git push` a `main` (Vercel `pp17-recepcionista-omnicanal`, Root Directory `site`) |

## Reglas
- **Nunca** consejo médico, legal ni financiero: se escala. La seguridad (gas, humo, cara hinchada, no poder respirar) va antes que todo.
- STOP/BAJA se respeta siempre, también en recordatorios y en el SMS de llamada perdida. Nada de mensajes masivos no solicitados.
- Las firmas de Meta y Twilio se verifican antes de procesar cualquier webhook.
- El set de control (`qa/conversaciones_control.py`) **no se usa para ajustar** el motor: si falla algo ahí, se anota en PENDIENTES y se corrige con casos nuevos del set de desarrollo.
- Antes de un cliente real: registro A2P 10DLC, plantillas aprobadas por Meta, consentimiento según la TCPA y Ley 172-13 en RD; costos de Meta, Twilio y del modelo a cargo del cliente o con tope.
- No vender a salones ni talleres pequeños (regatean y cancelan).
