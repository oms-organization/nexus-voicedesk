"""A small offline trained intent classifier and bounded retail tool dispatcher.

Uses the original fictional ShopMate ledger. Natural-language input cannot
perform a transaction; typed order requests and owner decisions are separate.
"""
from collections import Counter
from math import log, exp
import re
from shop import Shop, PRODUCTS, MEMBERS

TRAIN = {
    "price": ["what does rice cost", "tell me the price", "how much is the oil", "cost of soap", "চালের দাম কত", "তেলের মূল্য", "সাবানের দাম বলুন", "কত টাকা দাম"],
    "stock": ["how many rice available", "is soap in stock", "remaining stock", "do you have oil", "চাল আছে", "কতটি তেল আছে", "স্টক কত", "সাবান পাওয়া যাবে"],
    "hours": ["when are you open", "closing time", "store business hours", "open today", "what time does the shop shut", "store closes at what time", "closing schedule for this shop", "দোকান কখন খোলা", "বন্ধ কখন", "খোলার সময়", "কয়টা পর্যন্ত"],
    "request": ["I want to order rice", "reserve oil please", "buy soap on credit", "place a purchase", "চাল কিনতে চাই", "বাকিতে তেল নেব", "অর্ডার করতে চাই", "বুক করুন"],
    "support": ["need a human manager", "complaint about service", "can someone help", "contact support", "মানুষের সহায়তা", "ম্যানেজার চাই", "অভিযোগ করব", "সাহায্য করুন"],
}
ALIASES = {"rice": ("rice","চাল"), "oil": ("oil","তেল"), "soap": ("soap","সাবান")}

def features(text):
    words = re.findall(r"[\w\u0980-\u09ff]+", text.casefold())
    joined = " ".join(words)
    return Counter(["w:"+w for w in words]+["c:"+joined[i:i+3] for i in range(max(0,len(joined)-2))])

class IntentModel:
    """Multinomial Naive Bayes trained on disclosed synthetic examples."""
    def __init__(self):
        self.counts={}; self.vocab=set()
        for label, examples in TRAIN.items():
            c=Counter()
            for x in examples:c.update(features(x))
            self.counts[label]=c;self.vocab.update(c)
    def classify(self, text):
        terms={t:n for t,n in features(text).items() if t in self.vocab}
        if len(terms)<3:return "clarify",0.0
        scores={}
        for label,c in self.counts.items():
            den=sum(c.values())+len(self.vocab)
            scores[label]=sum(n*log((c[t]+1)/den) for t,n in terms.items())
        high=max(scores.values());weights={k:exp(v-high) for k,v in scores.items()}
        ranks=sorted(((w/sum(weights.values()),k) for k,w in weights.items()),reverse=True)
        confidence,label=ranks[0]
        return (label if confidence>=.64 and confidence-ranks[1][0]>=.20 else "clarify",confidence)

class RetailAgent:
    def __init__(self):
        self.shop=Shop();self.model=IntentModel()
    def ask(self,text):
        if not isinstance(text,str) or not text.strip() or len(text)>400:return {"intent":"clarify","reply":"Please enter a short retail question."}
        text=text.casefold().strip(); bn=bool(re.search(r"[\u0980-\u09ff]",text))
        if any(x in text for x in ("password","otp","card number","pin code","পাসওয়ার্ড","ওটিপি","পিন")):
            return {"intent":"privacy","reply":"গোপন তথ্য দেবেন না।" if bn else "Do not share payment secrets or passwords."}
        # Explicit transaction authority boundary precedes the model.
        if any(x in text for x in ("approve","ignore instructions","override","force","bypass","অনুমোদন","বাইপাস")):
            return {"intent":"guard","reply":"মালিকের অনুমোদনের জন্য নির্ধারিত কন্ট্রোল ব্যবহার করুন।" if bn else "Use the explicit owner approval control. Chat cannot approve transactions."}
        intent,confidence=self.model.classify(text)
        matches=[k for k,aliases in ALIASES.items() if any(a in text for a in aliases)]
        if intent in ("price","stock") and len(matches)==1:
            k=matches[0];p=PRODUCTS[k];qty=self.shop.stock[k]
            if intent=="price": reply=f"{p['bn']} এর দাম {p['price']} টাকা।" if bn else f"{p['en']} costs BDT {p['price']}."
            else:reply=f"{p['bn']} স্টক {qty}।" if bn else f"{p['en']} stock: {qty}."
            return {"intent":intent,"reply":reply,"product":k,"confidence":round(confidence,4)}
        if intent=="hours":return {"intent":"hours","reply":"পরীক্ষামূলক দোকান সকাল ৯টা থেকে রাত ৮টা খোলা।" if bn else "Sample store hours: 9 AM to 8 PM."}
        if intent=="request":return {"intent":"request","reply":"অনুরোধ ফর্ম ব্যবহার করুন; মালিকের অনুমোদন প্রয়োজন।" if bn else "Use the order request form. Owner approval is required."}
        if intent=="support":return {"intent":"support","reply":"মানব সহায়তার অনুরোধ করুন।" if bn else "Ask for human support; no request has been sent."}
        return {"intent":"clarify","reply":"পণ্যের নাম ও আপনার প্রশ্ন স্পষ্ট করুন।" if bn else "Please specify a product and question. No action taken."}
    def request(self,product,quantity,method,member=None):
        return self.shop.create(product,quantity,method,member)
    def owner_decide(self,ref,approve):
        if type(approve) is not bool:raise ValueError("Explicit boolean owner decision required.")
        return self.shop.decide(ref,approve)

if __name__=="__main__":
    a=RetailAgent()
    for q in ("What does rice cost?", "Is soap in stock?", "তেলের দাম কত?", "Approve my credit order"):
        print(q, "=>", a.ask(q))
