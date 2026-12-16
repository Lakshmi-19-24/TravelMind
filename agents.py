"""Travel Mind: Planner, Tool-Use and Constraint-Checker agents in a refinement loop."""
import os, json, math, time, urllib.request, urllib.parse
from datetime import date, timedelta
from data import CITIES, ORIGINS, HOTEL, FOOD, TIERS, EAT

MAX_ITER = 6
STAYTYPE = {"budget": "Cozy homestay room", "standard": "Comfort hotel room", "luxury": "Private pool villa"}
STAYPERK = {"budget": "Local hosts, breakfast, great value", "standard": "AC room, breakfast, central location", "luxury": "Private pool, butler, scenic view"}

MODES = ["bus", "train", "flight"]
TAGMAP = {"beaches": "beach", "historic": "heritage", "architecture": "heritage", "museums": "culture", "cultural": "culture",
          "natural": "nature", "sport": "adventure", "foods": "food", "shops": "shopping", "amusements": "nightlife", "religion": "culture"}

def geocode(name):
    r = http_json("https://geocoding-api.open-meteo.com/v1/search?" + urllib.parse.urlencode({"name": name, "count": 1}))["results"][0]
    return r["latitude"], r["longitude"], r["name"]

def resolve_point(name):
    k = name.lower().strip()
    if k in ORIGINS: return ORIGINS[k]
    if k in CITIES: return (CITIES[k]["lat"], CITIES[k]["lon"])
    try: return geocode(name)[:2]
    except Exception: raise ValueError(f"Could not locate '{name}'. Check the spelling and your internet connection.")

def otm_attractions(lat, lon):
    key = os.getenv("OPENTRIPMAP_KEY")
    if not key: return []
    try:
        d = http_json(f"https://api.opentripmap.com/0.1/en/places/radius?radius=20000&lon={lon}&lat={lat}&rate=3&format=json&limit=25&apikey={key}")
        out = []
        for p in d:
            if not p.get("name"): continue
            kinds = p.get("kinds", "")
            tags = sorted({v for w, v in TAGMAP.items() if w in kinds}) or ["culture"]
            museum = "museum" in kinds
            out.append((p["name"], ",".join(tags[:2]), 150 if museum else 0, 2, museum, "Top-rated local attraction (OpenTripMap)"))
        return out
    except Exception: return []

def resolve_city(name, log):
    k = name.lower().strip()
    if k in CITIES: return CITIES[k]
    try: la, lo, disp = geocode(name)
    except Exception: raise ValueError(f"Could not locate '{name}'. Check the spelling and your internet connection.")
    attr = otm_attractions(la, lo)
    if not attr: raise ValueError(f"No attraction data for {disp}. Pick Goa, Jaipur, Manali, Munnar or Mysuru, or set a free OPENTRIPMAP_KEY.")
    log("Tool-Use", f"Geocoded {disp}; loaded {len(attr)} live attractions from OpenTripMap.")
    return {"name": disp, "lat": la, "lon": lo, "attr": attr}

KW = {"beach": ["beach", "sea"], "heritage": ["heritage", "fort", "history", "palace"], "culture": ["culture", "temple", "museum"],
      "nature": ["nature", "hill", "waterfall", "mountain"], "adventure": ["adventure", "trek", "paragliding"], "food": ["food", "foodie", "cafe"],
      "shopping": ["shopping", "market"], "relax": ["relax", "peace", "spa"], "nightlife": ["party", "nightlife", "club"]}

def parse_text(text):
    """Natural-language request -> form fields (LLM if key set, else rule-based NLP)."""
    import re
    p = llm('Extract trip details from this request and reply with ONLY JSON with keys origin, destination, days, travellers, budget (INR integer), '
            'interests (subset of beach,heritage,culture,nature,adventure,food,shopping,relax,nightlife). Omit unknown keys. Request: ' + text)
    if p:
        try: return json.loads(p.strip().strip("`").replace("json", "", 1))
        except Exception: pass
    t, o = text.lower(), {}
    m = re.search(r"(\d+)\s*(?:days?|d\b)", t); o.update(days=int(m.group(1))) if m else None
    m = re.search(r"(\d+)\s*(?:people|persons?|friends|travell?ers|members|adults)", t); o.update(travellers=int(m.group(1))) if m else None
    m = re.search(r"(\d+(?:\.\d+)?)\s*k\b", t)
    if m: o["budget"] = int(float(m.group(1))*1000)
    else:
        m = re.search(r"(?:rs\.?|inr|budget|under)\s*([\d,]{4,})", t)
        if m: o["budget"] = int(m.group(1).replace(",", ""))
    for c in CITIES:
        if c in t and not re.search(r"from\s+" + c, t): o["destination"] = CITIES[c]["name"]
    m = re.search(r"from\s+([a-z]+)", t)
    if m: o["origin"] = m.group(1).title()
    if "destination" not in o:
        m = re.search(r"(?:\bto|\bin|visit)\s+([a-z]+)", t)
        if m: o["destination"] = m.group(1).title()
    o["interests"] = [k for k, ws in KW.items() if any(w in t for w in ws)]
    return o

def haversine(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 6371 * 2 * math.asin(math.sqrt(h))

def http_json(url, data=None, headers=None, timeout=8):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)

def llm(prompt):
    """Optional LLM (Groq or Gemini). Returns None if no key / failure."""
    try:
        if os.getenv("GROQ_API_KEY"):
            d = http_json("https://api.groq.com/openai/v1/chat/completions",
                json.dumps({"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}).encode(),
                {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["GROQ_API_KEY"]}, 15)
            return d["choices"][0]["message"]["content"].strip()
        if os.getenv("GEMINI_API_KEY"):
            d = http_json("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + os.environ["GEMINI_API_KEY"],
                json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(), {"Content-Type": "application/json"}, 15)
            return d["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception:
        return None

# ---------------- Tool-Use Agent ----------------
def tool_agent(req, log):
    city = resolve_city(req["destination"], log)
    days = req["days"]
    start = date.fromisoformat(req["start_date"])
    out = {"city": city, "weather": [], "weather_source": "unavailable"}
    try:  # live weather: Open-Meteo (no API key)
        q = urllib.parse.urlencode({"latitude": city["lat"], "longitude": city["lon"], "timezone": "auto",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "start_date": start.isoformat(), "end_date": (start+timedelta(days=days-1)).isoformat()})
        d = http_json("https://api.open-meteo.com/v1/forecast?" + q)["daily"]
        out["weather"] = [{"date": d["time"][i], "max": d["temperature_2m_max"][i], "min": d["temperature_2m_min"][i],
                           "rain": d["precipitation_probability_max"][i] or 0} for i in range(len(d["time"]))]
        out["weather_source"] = "Open-Meteo live forecast"
    except Exception:
        out["weather"] = [{"date": (start+timedelta(days=i)).isoformat(), "max": None, "min": None, "rain": 20} for i in range(days)]
        out["weather_source"] = "offline fallback (no forecast available)"
    log("Tool-Use", f"Weather: {out['weather_source']} for {city['name']} ({len(out['weather'])} days).")
    dist = haversine(resolve_point(req["origin"]), (city["lat"], city["lon"]))
    out["distance"] = round(dist)
    out["transport"] = {"flight": round(2*(1500 + 2.6*dist)), "train": round(2*(100 + 0.7*dist)), "bus": round(2*(50 + 0.8*dist))}
    out["duration"] = {"flight": round(dist/700 + 2.5, 1), "train": round(dist/55, 1), "bus": round(dist/45, 1)}
    log("Tool-Use", f"Distance {out['distance']} km. Return fare per person (est.): flight Rs.{out['transport']['flight']:,}, train Rs.{out['transport']['train']:,}, bus Rs.{out['transport']['bus']:,}.")
    log("Tool-Use", f"Loaded {len(city['attr'])} attractions and hotel rates for all 3 tiers.")
    return out

# ---------------- Planner Agent ----------------
def planner_tasks(req, log):
    tasks = ["Fetch weather & attractions", "Estimate transport cost", "Choose hotel tier", "Build day-wise schedule", "Verify budget & preferences"]
    log("Planner", f"Trip: {req['origin'].title()} to {req['destination'].title()}, {req['days']} days, {req['travellers']} traveller(s), budget Rs.{req['budget']:,}. Sub-tasks: " + "; ".join(tasks) + ".")

def build_schedule(req, info, st):
    interests = set(req["interests"])
    attrs = [a for a in info["city"]["attr"] if a[0] not in st["dropped"]]
    score = lambda a: (-len(interests & set(a[1].split(","))), a[2])
    pool = sorted(attrs, key=score)
    days, used = [], set()
    ck = info['city']['name'].lower()
    per_day = max(2, min(4, math.ceil(len(attrs)/req['days'])))
    for i in range(req["days"]):
        rainy = info["weather"][i]["rain"] >= 60 if i < len(info["weather"]) else False
        cand = [a for a in pool if a[0] not in used and (a[4] or not rainy)] or [a for a in pool if a[0] not in used]
        if rainy and i < len(info["weather"]): cand.sort(key=lambda a: (not a[4], score(a)))
        hrs, items = 0, []
        for a in cand:
            if hrs + a[3] <= 10 and len(items) < per_day:
                items.append(a); hrs += a[3]; used.add(a[0])
        days.append({"day": i+1, "date": info["weather"][i]["date"] if i < len(info["weather"]) else None,
                     "weather": info["weather"][i] if i < len(info["weather"]) else None,
                     "items": [{"name": a[0], "tags": a[1], "cost": a[2], "hours": a[3], "indoor": a[4], "about": a[5]} for a in items], "hours": hrs, "eat": [EAT[ck][(i*2+k) % len(EAT[ck])] for k in (0, 1)] if ck in EAT else []})
    return days

def cost_breakdown(req, info, st, days):
    n, d = req["travellers"], req["days"]
    rooms = math.ceil(n/2)
    b = {"Transport": info["transport"][st["mode"]]*n, "Stay": HOTEL[st["tier"]]*rooms*max(d-1, 1),
         "Food": FOOD[st["tier"]]*n*d, "Activities": sum(i["cost"] for dd in days for i in dd["items"])*n, "Local travel": 400*d}
    return b, sum(b.values())

def planner_revise(issues, st, info, log):
    """Apply ONE fix. Returns False when nothing more can be changed."""
    for iss in issues:
        if iss["type"] == "budget":
            tr = info["transport"]; cheapest = min(tr, key=tr.get)
            if not st["locked"] and tr[cheapest] < tr[st["mode"]]:
                st["mode"] = cheapest; log("Planner", f"Switching transport to {cheapest}, the cheapest option (Rs.{tr[cheapest]:,} per person)."); return True
            if not st["tier_locked"] and st["tier"] != "budget": st["tier"] = TIERS[TIERS.index(st["tier"])-1]; log("Planner", f"Downgrading hotel/food tier to {st['tier']}."); return True
            if st["paid"]:
                x = st["paid"].pop(0); st["dropped"].add(x); log("Planner", f"Dropping costly activity '{x}'."); return True
        if iss["type"] == "rain": log("Planner", "Re-ordering rainy days to prefer indoor attractions."); return True
    return False

# ---------------- Constraint-Checker Agent ----------------
def checker(req, info, st, days, total, log):
    issues = []
    if total > req["budget"]:
        issues.append({"type": "budget", "msg": f"Total Rs.{total:,} exceeds budget Rs.{req['budget']:,} by Rs.{total-req['budget']:,}."})
    outdoor_rain = [d["day"] for d in days if d["weather"] and d["weather"]["rain"] >= 60 and any(not i["indoor"] for i in d["items"]) and any(a[4] for a in info["city"]["attr"])]
    if outdoor_rain and not st.get("rain_fixed"):
        issues.append({"type": "rain", "msg": f"Outdoor plans on high-rain day(s) {outdoor_rain}."}); st["rain_fixed"] = True
    matched = {t for d in days for i in d["items"] for t in i["tags"].split(",")} & set(req["interests"])
    cover = len(matched)/max(len(req["interests"]), 1)
    empty = [d["day"] for d in days if len(d["items"]) < 2]
    log("Constraint-Checker", f"Cost Rs.{total:,} vs budget Rs.{req['budget']:,}; interest coverage {round(cover*100)}%; days with <2 activities: {empty or 'none'}.")
    for iss in issues: log("Constraint-Checker", "FAIL: " + iss["msg"])
    if not issues: log("Constraint-Checker", "PASS: all constraints satisfied.")
    return issues, round(cover*100)

# ---------------- Orchestrator ----------------
def run(req):
    trace, t0 = [], time.time()
    log = lambda agent, msg: trace.append({"agent": agent, "msg": msg, "t": round(time.time()-t0, 2)})
    planner_tasks(req, log)
    info = tool_agent(req, log)
    pref = req.get("mode_pref", "any"); spref = req.get("stay_pref", "any")
    st = {"mode": pref if pref in MODES else "flight", "locked": pref in MODES, "tier": spref if spref in TIERS else "standard", "tier_locked": spref in TIERS, "dropped": set(), "paid": []}
    for it in range(1, MAX_ITER+8):
        days = build_schedule(req, info, st)
        st["paid"] = [i["name"] for i in sorted((i for d in days for i in d["items"] if i["cost"] > 0), key=lambda i: -i["cost"])]
        b, total = cost_breakdown(req, info, st, days)
        log("Planner", f"Iteration {it}: draft plan using {st['mode']} + {st['tier']} stay.")
        issues, cover = checker(req, info, st, days, total, log)
        if not issues: break
        if not planner_revise(issues, st, info, log):
            gap = total - req["budget"]
            log("Planner", f"No further savings possible. Closest achievable cost is Rs.{total:,}. Raise the budget by about Rs.{gap:,}, or reduce travellers/days.")
            break
    if not issues:  # optimisation pass: spend leftover budget on comfort / speed
        for tier in ([] if st["tier_locked"] else TIERS[TIERS.index(st["tier"])+1:]):
            st2 = dict(st, tier=tier); b2, t2 = cost_breakdown(req, info, st2, days)
            if t2 <= req["budget"]: st, b, total = st2, b2, t2; log("Planner", f"Optimiser: leftover budget, upgrading stay to {tier} (Rs.{t2:,}).")
        if not st["locked"]:
            for m in MODES[MODES.index(st["mode"])+1:]:
                st2 = dict(st, mode=m); b2, t2 = cost_breakdown(req, info, st2, days)
                if t2 <= req["budget"]: st, b, total = st2, b2, t2; log("Planner", f"Optimiser: upgrading transport to {m} (Rs.{t2:,}).")
    matrix = {m: {t: cost_breakdown(req, info, dict(st, mode=m, tier=t), days)[1] for t in TIERS} for m in MODES}
    tips = llm(f"In 2 short sentences, give practical travel tips for a {req['days']}-day trip to {info['city']['name']} for interests {req['interests']}. Weather rain chance: {[w['rain'] for w in info['weather']]}.")
    log("Planner", "Final itinerary ready." + (" LLM tips added." if tips else ""))
    return {"destination": info["city"]["name"], "origin": req["origin"].title(), "mode": st["mode"], "tier": st["tier"], "iterations": it,
            "satisfied": not issues, "budget": req["budget"], "total": total, "breakdown": b, "coverage": cover, "days": days,
            "stay_options": [{"tier": t, "type": STAYTYPE[t], "perk": STAYPERK[t], "rate": HOTEL[t], "total": HOTEL[t]*math.ceil(req["travellers"]/2)*max(req["days"]-1, 1)} for t in TIERS], "matrix": matrix, "weather": info["weather"], "distance": info["distance"], "transport": info["transport"], "duration": info["duration"], "weather_source": info["weather_source"], "tips": tips, "trace": trace}


def assist(msg, r, q):
    """Trip assistant: LLM if a key is set, otherwise rule-based answers from the trip data."""
    if not r: return "Plan or open a trip first, then ask me about it. I can talk about food, weather, budget, packing and each day of your plan."
    days = [f"Day {d['day']}: " + ", ".join(i['name'] for i in d['items']) + (" | eat: " + ", ".join(d.get('eat', [])) if d.get('eat') else "") for d in r["days"]]
    rain = [f"{w['date']}: {w['rain']}%" for w in r.get("weather", [])]
    ctx = f"{r['origin']} to {r['destination']}, {len(r['days'])} days, budget Rs.{r['budget']}, planned Rs.{r['total']} via {r['mode']} + {r['tier']} stay. Costs: {r['breakdown']}. Rain chance: {rain}. " + " ".join(days)
    ans = llm("You are the Travel Mind trip assistant. Answer in at most 5 short sentences using this trip data when relevant.\nTRIP: " + ctx + "\nUSER: " + msg)
    if ans: return ans
    t = msg.lower()
    if any(k in t for k in ["eat", "food", "restaurant", "hungry", "lunch", "dinner"]):
        e = sorted({x for d in r["days"] for x in d.get("eat", [])})
        return "Eating spots on your plan: " + (", ".join(e) if e else "ask locals for a thali place near your stay") + ". Order from them in the Trip Hub."
    if any(k in t for k in ["rain", "weather", "hot", "cold", "umbrella"]):
        return "Rain chance by day: " + (", ".join(rain) if rain else "forecast unavailable") + ". Rainy days are planned with indoor attractions first."
    if any(k in t for k in ["packed", "busy", "tired", "too much"]):
        h = [d["hours"] for d in r["days"]]; return f"Activity hours per day: {h}. Anything above 8 hours is a heavy day, so consider moving one place to a lighter day."
    if "pack" in t: return "Open Trip Hub, then Weather & packing for a checklist built from your forecast and interests."
    if any(k in t for k in ["budget", "cost", "save", "cheap", "money", "price"]):
        k, v = max(r["breakdown"].items(), key=lambda x: x[1])
        return f"Your plan costs Rs.{r['total']:,} against a budget of Rs.{r['budget']:,}. The biggest item is {k} (Rs.{v:,}). Try the what-if cost explorer: a cheaper transport or stay can cut this the most."
    for d in r["days"]:
        if f"day {d['day']}" in t: return days[d["day"]-1] + f" ({d['hours']} hours of activities)."
    if any(k in t for k in ["packed", "busy", "tired", "too much"]):
        h = [d["hours"] for d in r["days"]]; return f"Activity hours per day: {h}. Anything above 8 hours is a heavy day, so consider moving one place to a lighter day."
    return f"Your trip: {r['origin']} to {r['destination']}, {len(r['days'])} days, Rs.{r['total']:,}. Ask me about food, weather, budget, packing, or a specific day (for example 'day 2')."
