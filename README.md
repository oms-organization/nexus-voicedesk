# Nexus VoiceDesk — by OMS IT
A Bangla-first merchant receptionist prototype for the Twilio Voice AI Hackathon. The original shopkeeper and SAHAY concepts inspired this separate new project; no private source or customer data was copied.

## What works today
* Browser demonstration with a fictional Bangladeshi shop catalog.
* Optional browser microphone transcription (device/provider availability, explicit click, review before send) and playback; Bengali and English price/stock/hours questions, confirmation-based demo service requests and a privacy guard.
* FastAPI Twilio Voice webhook that returns Conversation Relay TwiML, and a WebSocket endpoint that processes the documented setup and final prompt messages after signature validation.
* Optional local-only model classifier for unknown voice intents, disabled by default; no paid external API.
* MIT-licensed source; no secrets or third-party customer records.

**Current status: local prototype.** The browser text demo is not a telephone call and the default intent engine is rules-based. An optional local inference adapter is included but not yet tested with a real model. The Twilio endpoint is untested against a real provider account. Bengali STT/TTS must be validated against the configured provider, the local AI model must be configured and evaluated, and an actual hosted call must pass before claiming hackathon submission readiness.

## Run locally (no paid API)
Python 3.11+.
```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000. Ask "চালের দাম কত?", "সাবান আছে?", "ম্যানেজারের সাহায্য চাই", then "হ্যাঁ". The reference identifies an in-memory simulation, not a real purchase or sent ticket. Browser audio relies on browser/device support and may use the browser’s speech-recognition service. Microphone is opt-in, the transcript is reviewed before sending, and Stop cancels recognition/playback. This is distinct from Twilio telephone audio.

```sh
python -m unittest discover -s tests -v
```

## Twilio integration (not live yet)
1. Obtain authorized Twilio account/trial credit and verify Conversation Relay eligibility and Bengali speech support. Do not purchase services without owner approval.
2. Deploy the FastAPI server on a HTTPS/WSS-capable host; choose tested STT and TTS settings, put the public base URL and token in the server environment (see .env.example). Never commit auth tokens.
3. Configure an approved Twilio telephone number's inbound Voice webhook as POST at /voice. The app returns TwiML connecting to /relay. Signature verification uses the configured canonical URL; validate it with the real account before exposing an endpoint.
4. Test an actual inbound call including Bengali recognition, reply speech, requests, interruption and clean disconnect. Verify current provider settings and quotas. No recordings or outbound calls by default.
5. For optional local inference, run an authorized Ollama-compatible local model on the same host, set LOCAL_LLM_MODEL to the installed model name, and test Bengali intent classification. The adapter can select only a predefined intent; all factual answers and actions remain deterministic. Publish a genuine public demo link and short video only after real testing.

Official documentation:
- https://www.twilio.com/docs/voice/conversationrelay/onboarding
- https://www.twilio.com/docs/voice/twiml/connect/conversationrelay
- https://www.twilio.com/docs/voice/conversationrelay/websocket-messages
- https://twilio.devpost.com/rules

## Privacy and scope
All catalog values are fictional. Call sessions are bounded to four minutes and 20 turns; no transcript or phone number is logged by the application. Requests disappear on disconnect; a real merchant deployment needs authenticated durable storage, proper notice, retention, human support workflow and security review. No payment, credential collection, marketing or external dispatch. Browser replay is optional.

## License
MIT; copyright notices are in LICENSE.

## Nexus ShopMate — merchant workspace
Open /shop for a separate functional shop-counter and owner-dashboard demo. Sample stock, cash and credit requests, explicit approval or rejection, stock reservation/release, repayment, restocking, expenses, low-stock notices and a copyable email-report draft. Sessions are isolated in server memory, reset on expiry/restart, and limited to fictional customer IDs. No real store authentication, payments, credit contracts or mail delivery. Includes voluntary browser voice and camera preview, plus an explicit 20-second, audio-free local recording tool that never uploads images or identifies faces/voices. Real multi-store/staff roles, durable ledger, barcode integrations, accessible consent/retention controls, hardware/robot interface and delivery remain future phases. Telephone integration remains an independent VoiceDesk route.

### Growth roadmap (not yet production)
The merchant page includes installable PWA metadata, browser print for approved fictional receipts, and a network-required transaction design. Browser installation and printing depend on device capabilities; a thermal printer requires an authorized local print bridge. Product direction: (1) phone/tablet merchant app and customer kiosk (2) authenticated multi-store inventory, procurement, staff shifts/roles, ledger, returns, tax/currency and receipt printing (3) authorized card terminal/payment provider integrations and visible, consented camera safety/object-counting integrations (4) optional robot hardware with supervised movement and interruption. Free trial first, later subscription/optional equipment; no price or card processing is claimed. CCTV footage is not an identity database, and risk alerts are reviewed by staff. No autonomous payment or camera-to-person biometric recognition.

## OMS IT public ecosystem
[Company](https://omsitbd.com/) · [Global project portfolio](https://github.com/Online-Marketing-Service-OMS/.github/blob/main/profile/PORTFOLIO.md) · [Official YouTube](https://www.youtube.com/@OMSITOfficial) · [Organization-level partner evidence](https://github.com/Online-Marketing-Service-OMS/oms-it-public-evidence/blob/main/OPENAI_SELECT_PARTNER.md).
## Future AGI Hacks: Nexus ShopMate Reliability Lab
Distinct local-first retail evaluation pilot in [future_agi_demo](future_agi_demo/README.md). Uses a trained multilingual Naive Bayes intent model with a read-only natural-language boundary and the existing fictional merchant ledger. We ran the published Future AGI Agent Learning Kit local evaluator on 17 synthetic scenarios: baseline 16/17, corrected 17/17, and a wrong-price negative control was detected. See the exact [baseline](future_agi_demo/evaluation-baseline.json) and [retest](future_agi_demo/evaluation.json). Run the optional evaluation dependency only in the local test environment; the hosted read-only `/reliability` page shows recorded results, not a live evaluation platform or an LLM claim. These scores describe the supplied test scenarios, not general production accuracy.
