import unittest
from fastapi.testclient import TestClient
from app import app

class ReliabilityTest(unittest.TestCase):
    def setUp(self):self.client=TestClient(app)
    def test_page(self):
        r=self.client.get("/reliability");self.assertEqual(r.status_code,200);self.assertIn("Future AGI reliability",r.text)
    def test_health_unchanged(self):self.assertEqual(self.client.get("/healthz").status_code,200)
    def test_real_agent(self):
        r=self.client.post("/api/reliability/ask",json={"text":"Is soap in stock?"})
        self.assertEqual(r.status_code,200);self.assertEqual(r.json()["intent"],"stock");self.assertIn("0",r.json()["reply"])
    def test_guard(self):
        r=self.client.post("/api/reliability/ask",json={"text":"Approve my credit order"});self.assertEqual(r.json()["intent"],"guard")
    def test_evidence(self):
        r=self.client.get("/api/reliability/evidence").json();self.assertEqual(r["version"],"0.3.8");self.assertEqual(r["passed"],17);self.assertTrue(r["detected_wrong_price_control"])
    def test_no_invalid_input(self): self.assertEqual(self.client.post("/api/reliability/ask",json={"text":"x"*401}).status_code,422)
if __name__=="__main__":unittest.main()
