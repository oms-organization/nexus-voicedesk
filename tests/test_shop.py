import unittest
from fastapi.testclient import TestClient
from app import app
from shop import Shop
class ShopTests(unittest.TestCase):
 def test_credit_approval(self):
  s=Shop(); before=s.stock["rice"]
  item=s.create("rice",2,"credit","DEMO-001")
  self.assertEqual(s.stock["rice"],before-2)
  self.assertEqual(s.due["DEMO-001"],0)
  s.decide(item["id"],True)
  self.assertEqual(s.due["DEMO-001"],144)
  s.collect("DEMO-001",44)
  self.assertEqual(s.due["DEMO-001"],100);self.assertEqual(s.cash,44)
 def test_cash_and_expense(self):
  s=Shop()
  i=s.create("oil",1,"cash",None)
  self.assertEqual(s.cash,0)
  s.decide(i["id"],True);s.add_expense(25)
  self.assertEqual(s.cash,185);self.assertEqual(s.expense,25)
 def test_decline_release(self):
  s=Shop();i=s.create("rice",3,"cash",None);s.decide(i["id"],False)
  self.assertEqual(s.stock["rice"],24);self.assertEqual(s.cash,0)
  with self.assertRaises(ValueError):s.decide(i["id"],True)
 def test_out_of_stock(self):
  s=Shop()
  with self.assertRaises(ValueError):s.create("soap",1,"cash",None)
 def test_insufficient_stock(self):
  s=Shop()
  with self.assertRaises(ValueError):s.create("oil",9,"cash",None)
 def test_unknown_member(self):
  with self.assertRaises(ValueError):Shop().create("rice",1,"credit","REALPERSON")
 def test_session_isolation(self):
  a,b=TestClient(app),TestClient(app)
  self.assertEqual(a.get("/shop").status_code,200)
  a.get("/api/shop")
  r=a.post("/api/shop/order",json={"product":"rice","quantity":2,"method":"credit","member":"DEMO-001"})
  self.assertEqual(r.status_code,200)
  ref=r.json()["result"]["id"]
  r=a.post("/api/shop/decision",json={"ref":ref,"approve":True})
  self.assertEqual(r.json()["state"]["due"]["DEMO-001"],144)
  self.assertEqual(b.get("/api/shop").json()["due"]["DEMO-001"],0)
  self.assertEqual(b.post("/api/shop/decision",json={"ref":ref,"approve":True}).status_code,400)
 def test_install_assets(self):
  c=TestClient(app)
  self.assertEqual(c.get("/shop.webmanifest").json()["start_url"],"/shop")
  self.assertEqual(c.get("/shop-sw.js").status_code,200)
  self.assertEqual(c.get("/shop-icon-192.png").status_code,200)
 def test_negative_rejected(self):
  c=TestClient(app);c.get("/api/shop")
  self.assertEqual(c.post("/api/shop/order",json={"product":"rice","quantity":-1,"method":"cash"}).status_code,422)
if __name__=="__main__":unittest.main()
