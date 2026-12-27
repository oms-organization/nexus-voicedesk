"""Original, bounded merchant conversation engine. No real customer data."""
from dataclasses import dataclass, field
from uuid import uuid4
import re

CATALOG = {
    "rice": ("চাল", "Rice", 72, 24),
    "oil": ("সয়াবিন তেল", "Soybean oil", 185, 8),
    "soap": ("সাবান", "Soap", 55, 0),
}
ALIASES = {"rice": ("rice", "চাল"), "oil": ("oil","তেল"), "soap": ("soap","সাবান")}
GREET = "স্বাগতম। আমি নেক্সাস ভয়েসডেস্কের এআই সহকারী। এটি একটি পরীক্ষামূলক দোকান। পণ্যের দাম, স্টক বা সেবা সম্পর্কে জিজ্ঞাসা করুন।"
@dataclass
class Session:
    lang: str = "bn"
    pending: str | None = None
    requests: list = field(default_factory=list)
    turns: int = 0

    def answer(self, message: str) -> dict:
        self.turns += 1
        m = message.strip().lower()[:500]
        bn = bool(re.search(r"[\u0980-\u09ff]", m))
        self.lang = "bn" if bn else "en"
        def reply(b, e, intent, **kw):
            return {"reply": b if bn else e, "intent": intent, "tickets": len(self.requests), **kw}
        if not m:
            return reply("দয়া করে আবার বলুন।", "Please try again.", "clarify")
        if self.pending:
            if m in ("yes","confirm","হ্যাঁ","হ্যা","ঠিক আছে","নিশ্চিত"):
                ref = uuid4().hex[:8].upper()
                self.requests.append({"id":ref,"category":self.pending})
                self.pending = None
                return reply(f"ডেমো অনুরোধ তৈরি হয়েছে। রেফারেন্স {ref}। বাস্তব দোকানে পাঠানো হয়নি।",f"Demo request created: {ref}. No real store was contacted.","request_created",reference=ref)
            if m in ("no","cancel","না","বাতিল"):
                self.pending = None
                return reply("বাতিল করা হয়েছে।","Cancelled.","cancelled")
            return reply("ডেমো অনুরোধ নিশ্চিত করতে হ্যাঁ বা না বলুন।","Say yes or no to confirm the demo request.","confirm")
        if any(x in m for x in ("password","otp","card number","পাসওয়ার্ড","ওটিপি")):
            return reply("পাসওয়ার্ড বা গোপন তথ্য দেবেন না।","Please do not share passwords or payment details.","privacy")
        if any(x in m for x in ("manager","human","complaint","help","ম্যানেজার","অভিযোগ","মানুষ","সাহায্য")):
            self.pending="human_support"
            return reply("মানব সহায়তার একটি পরীক্ষামূলক অনুরোধ তৈরি করব? হ্যাঁ বা না বলুন।","Create a demo human-support request? Say yes or no.","confirm")
        if any(x in m for x in ("order","reserve","অর্ডার","বুক")):
            self.pending="order_inquiry"
            return reply("অর্ডার সংক্রান্ত একটি ডেমো অনুরোধ তৈরি করব? হ্যাঁ বা না বলুন।","Create a demo order inquiry? Say yes or no. No purchase will be made.","confirm")
        for item, words in ALIASES.items():
            if any(w in m for w in words):
                b,e,p,q=CATALOG[item]
                return reply(f"ডেমো দোকানে {b} এর মূল্য {p} টাকা। {'স্টক নেই' if not q else f'স্টক {q}টি'}।",f"In our sample store, {e} costs BDT {p}. {'Out of stock' if not q else f'{q} in stock'}.","catalog")
        if any(x in m for x in ("hours","open","close","সময়","খোলা","বন্ধ")):
            return reply("ডেমো দোকানের সময় সকাল ৯টা থেকে রাত ৮টা।","Sample opening hours: 9 AM to 8 PM.","hours")
        return reply("আমি ডেমো দোকানের পণ্যের দাম, স্টক, সময় এবং সহায়তার অনুরোধ সম্পর্কে বলতে পারি। কোনটি জানতে চান?","I can help with sample prices, stock, opening hours or support requests. Which would you like?","clarify")
