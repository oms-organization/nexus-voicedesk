"""Nexus ShopMate isolated, fictional merchant workflow (neither market nor payment)."""
from dataclasses import dataclass, field
from threading import RLock
from uuid import uuid4
from collections import OrderedDict
from pathlib import Path
from typing import Literal
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from pydantic import BaseModel, Field
from agent import CATALOG

router=APIRouter()
MEMBERS={"DEMO-001":"গ্রাহক ১","DEMO-002":"গ্রাহক ২"}
PRODUCTS={k:{"bn":v[0],"en":v[1],"price":v[2],"stock":v[3]} for k,v in CATALOG.items()}
@dataclass
class Shop:
    stock:dict=field(default_factory=lambda:{k:v["stock"] for k,v in PRODUCTS.items()})
    orders:dict=field(default_factory=dict)
    due:dict=field(default_factory=lambda:{k:0 for k in MEMBERS})
    cash:int=0
    expense:int=0
    notes:list=field(default_factory=list)
    def notice(self,message):
        self.notes.append(message); self.notes=self.notes[-30:]
    def snapshot(self):
        return {"products":[{"id":k,**v,"stock":self.stock[k]} for k,v in PRODUCTS.items()],
                "orders":list(reversed(list(self.orders.values()))),"due":self.due.copy(),
                "cash":self.cash,"expense":self.expense,"members":MEMBERS,"notices":list(reversed(self.notes)),
                "low_stock":[k for k,n in self.stock.items() if n<=3],"mode":"fictional-demo"}
    def create(self,product,quantity,method,member):
        if len(self.orders)>=100: raise ValueError("Demo limit reached; reset session.")
        if product not in PRODUCTS or type(quantity) is not int or not 1<=quantity<=20:raise ValueError("Invalid product or quantity.")
        if method not in ("cash","credit"):raise ValueError("Invalid payment method.")
        if method=="credit" and member not in MEMBERS:raise ValueError("Select a fictional member ID for credit.")
        if quantity>self.stock[product]:raise ValueError("Insufficient stock.")
        # Pending requests reserve stock, not final sales.
        self.stock[product]-=quantity
        ref=uuid4().hex[:8].upper()
        item={"id":ref,"product":product,"quantity":quantity,"total":PRODUCTS[product]["price"]*quantity,
              "method":method,"member":member if method=="credit" else None,"status":"pending"}
        self.orders[ref]=item
        self.notice(f"নতুন {'বাকির' if method=='credit' else 'নগদ'} অনুরোধ {ref}: ৳{item['total']} — মালিকের অনুমোদন প্রয়োজন।")
        return item.copy()
    def decide(self,ref,approve):
        item=self.orders.get(ref)
        if not item or item["status"]!="pending":raise ValueError("Request already resolved or unknown.")
        item["status"]="approved" if approve else "declined"
        if approve:
            if item["method"]=="credit":self.due[item["member"]]+=item["total"]
            else:self.cash+=item["total"]
        else:self.stock[item["product"]]+=item["quantity"]
        self.notice(f"{ref}: {'অনুমোদিত' if approve else 'বাতিল'}।")
        if approve and self.stock[item["product"]]<=3:self.notice(f"স্টক সতর্কতা: {PRODUCTS[item['product']]['bn']} — {self.stock[item['product']]} অবশিষ্ট।")
        return item.copy()
    def restock(self,product,quantity):
        if product not in PRODUCTS or type(quantity) is not int or not 1<=quantity<=100:raise ValueError("Invalid restock.")
        self.stock[product]+=quantity
        self.notice(f"স্টক যোগ: {PRODUCTS[product]['bn']} +{quantity}।")
    def collect(self,member,amount):
        if member not in MEMBERS or type(amount) is not int or not 1<=amount<=self.due[member]:raise ValueError("Amount must not exceed outstanding demo balance.")
        self.due[member]-=amount;self.cash+=amount
        self.notice(f"{member}: বাকি আদায় ৳{amount}।")
    def add_expense(self,amount):
        if type(amount) is not int or not 1<=amount<=100000:raise ValueError("Invalid expense.")
        self.expense+=amount;self.notice(f"খরচ নথিভুক্ত: ৳{amount}।")
SHOP_SESSIONS=OrderedDict()
LOCK=RLock()
COOKIE="shopmate_demo"
def get_shop(request):
    sid=request.cookies.get(COOKIE)
    if sid not in SHOP_SESSIONS:
        sid=uuid4().hex
        if len(SHOP_SESSIONS)>=200:SHOP_SESSIONS.popitem(last=False)
        SHOP_SESSIONS[sid]=Shop()
    SHOP_SESSIONS.move_to_end(sid)
    return sid,SHOP_SESSIONS[sid]
def reply(request,sid,data):
    r=JSONResponse(data,headers={"Cache-Control":"no-store"})
    r.set_cookie(COOKIE,sid,httponly=True,secure=request.url.scheme=="https",samesite="strict",max_age=1800,path="/api/shop")
    return r
@router.get("/shop",response_class=HTMLResponse)
def page():
    return (Path(__file__).parent/"static"/"shop.html").read_text()
@router.get("/api/shop")
def state(request:Request):
    with LOCK:
        sid,shop=get_shop(request)
        return reply(request,sid,shop.snapshot())
class Order(BaseModel):
    product:str
    quantity:int=Field(strict=True,ge=1,le=20)
    method:Literal["cash","credit"]
    member:str|None=None
class Decision(BaseModel):
    ref:str
    approve:bool=Field(strict=True)
class Restock(BaseModel):
    product:str
    quantity:int=Field(strict=True,ge=1,le=100)
class Collection(BaseModel):
    member:str
    amount:int=Field(strict=True,ge=1,le=100000)
class Expense(BaseModel):
    amount:int=Field(strict=True,ge=1,le=100000)
def mutate(request,action):
    with LOCK:
        sid,shop=get_shop(request)
        try: result=action(shop)
        except ValueError as e: raise HTTPException(400,str(e))
        return reply(request,sid,{"result":result,"state":shop.snapshot()})
@router.post("/api/shop/order")
def order(request:Request,b:Order):
    return mutate(request,lambda s:s.create(b.product,b.quantity,b.method,b.member))
@router.post("/api/shop/decision")
def decide(request:Request,b:Decision):
    return mutate(request,lambda s:s.decide(b.ref,b.approve))
@router.post("/api/shop/restock")
def restock(request:Request,b:Restock):
    return mutate(request,lambda s:s.restock(b.product,b.quantity))
@router.post("/api/shop/collect")
def collect(request:Request,b:Collection):
    return mutate(request,lambda s:s.collect(b.member,b.amount))
@router.post("/api/shop/expense")
def expense(request:Request,b:Expense):
    return mutate(request,lambda s:s.add_expense(b.amount))

@router.get("/shop.webmanifest")
def manifest():
    return FileResponse(Path(__file__).parent/"static"/"shop.webmanifest",media_type="application/manifest+json")
@router.get("/shop-sw.js")
def service_worker():
    return FileResponse(Path(__file__).parent/"static"/"shop-sw.js",media_type="application/javascript",headers={"Cache-Control":"no-cache","Service-Worker-Allowed":"/shop"})
@router.get("/shop-icon-{size}.png")
def icon(size:int):
    if size not in (192,512):raise HTTPException(404)
    return FileResponse(Path(__file__).parent/"static"/f"shop-icon-{size}.png",media_type="image/png")
