import unittest
from fastapi.testclient import TestClient
import app
from agent import Session
class Tests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app.app)
    def test_home(self):
        r=self.client.get("/")
        self.assertEqual(r.status_code,200)
        self.assertIn("Every shop deserves a voice",r.text)
    def test_price(self):
        r=self.client.post("/api/demo",json={"message":"চালের দাম কত?"})
        self.assertEqual(r.status_code,200)
        self.assertIn("72",r.json()["reply"])
    def test_stock(self):
        self.assertIn("Out of stock",Session().answer("soap")["reply"])
    def test_confirm(self):
        s=Session()
        self.assertEqual(s.answer("ম্যানেজার")["intent"],"confirm")
        self.assertEqual(s.answer("হ্যাঁ")["intent"],"request_created")
        self.assertEqual(len(s.requests),1)
        self.assertEqual(s.answer("হ্যাঁ")["intent"],"clarify")
    def test_cancel(self):
        s=Session()
        s.answer("order")
        self.assertEqual(s.answer("no")["intent"],"cancelled")
        self.assertEqual(s.requests,[])
    def test_privacy(self):
        self.assertEqual(Session().answer("password")["intent"],"privacy")
    def test_invalid_category(self):
        self.assertEqual(self.client.post("/api/demo",json={"message":"yes","pending":"pay"}).status_code,400)
    def test_relay_off(self):
        self.assertEqual(self.client.post("/voice").status_code,503)
    def test_signed_inbound_and_ws(self):
        old=[app.base,app.auth,app.relay_lang,app.stt,app.speech_model,app.tts,app.voice]
        try:
            app.base="https://example.test";app.auth="test-token";app.relay_lang="en-US";app.stt="Google";app.speech_model="telephony";app.tts="Google";app.voice="test-voice"
            self.assertEqual(self.client.post("/voice",data={"CallSid":"CA_test"}).status_code,403)
            signed=app.signature(app.base+"/voice",[("CallSid","CA_test")])
            r=self.client.post("/voice",data={"CallSid":"CA_test"},headers={"X-Twilio-Signature":signed})
            self.assertIn("wss://example.test/relay",r.text)
            with self.client.websocket_connect("/relay",headers={"X-Twilio-Signature":app.signature("wss://example.test/relay")}) as ws:
                ws.send_json({"type":"setup"})
                ws.send_json({"type":"prompt","last":True,"voicePrompt":"rice"})
                response=ws.receive_json()
                self.assertEqual(response["type"],"text")
                self.assertIn("BDT 72",response["token"])
        finally:
            app.base,app.auth,app.relay_lang,app.stt,app.speech_model,app.tts,app.voice=old
if __name__=="__main__":unittest.main()
