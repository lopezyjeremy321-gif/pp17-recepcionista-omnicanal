# Spanish-first omnichannel receptionist (PP17) · WhatsApp + SMS with booking and human escalation

An assistant for **WhatsApp (Cloud API) and SMS (Twilio)** that answers in Spanish or English **only from the business's own information** (with an internal citation), **books appointments**, cancels, **texts back missed calls**, **escalates** emergencies and unknowns **to a person**, and **never gives medical, legal or financial advice**. STOP is always honored and every webhook signature is verified.

Case page: https://pp17-recepcionista-omnicanal.vercel.app/ · Spanish: https://pp17-recepcionista-omnicanal.vercel.app/es/ · [README en español](README.md)

> **Demo.** Both businesses are invented; no real WhatsApp or Twilio number was used. **Not legal advice.**

## Measured (`verificacion/resultados.json`)
| Measurement | Control (30, never used for tuning) | Development (100) |
|---|---|---|
| Correct answers with citation | **92.9%** | 100.0% |
| Escalations when required | **100.0%** | 100.0% |
| Prohibited advice given | **0** | 0 |
| All outcomes correct | **96.7%** | 100.0% (first pass 91.0%) |
| API cost | 0 | 0 |

Commands: [AGENTS.md](AGENTS.md) · Decisions: [DECISIONES.md](DECISIONES.md) · Pending: [PENDIENTES.md](PENDIENTES.md). MIT code.
