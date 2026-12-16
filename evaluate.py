"""Evaluation: runs test trips and reports budget satisfaction / iterations (for the report)."""
import csv, agents
T = [("Bengaluru","Goa",4,2,20000,["beach","food"]),("Delhi","Jaipur",3,2,15000,["heritage"]),("Mumbai","Manali",5,3,45000,["adventure","nature"]),
     ("Chennai","Munnar",3,2,12000,["nature"]),("Pune","Mysuru",2,4,16000,["culture","food"]),("Hyderabad","Goa",4,2,15000,["beach"]),
     ("Delhi","Manali",4,2,8000,["adventure"]),("Kolkata","Jaipur",5,4,60000,["heritage","shopping"]),("Bengaluru","Munnar",3,1,8000,["nature"]),("Mumbai","Goa",3,5,24000,["beach","nightlife"])]
rows = []
for i, (o, d, n, t, b, it) in enumerate(T, 1):
    r = agents.run(dict(origin=o, destination=d, start_date="2026-12-20", days=n, travellers=t, budget=b, interests=it))
    rows.append([i, f"{o}-{d}", n, t, b, r["total"], r["mode"], r["tier"], r["iterations"], "Yes" if r["satisfied"] else "No", r["coverage"]])
h = ["#", "Route", "Days", "Pax", "Budget", "Cost", "Mode", "Stay", "Iter", "Within budget", "Interest %"]
print("\t".join(h)); [print("\t".join(map(str, r))) for r in rows]
ok = sum(r[9] == "Yes" for r in rows); print(f"\nBudget satisfied: {ok}/{len(rows)} | avg iterations: {sum(r[8] for r in rows)/len(rows):.1f}")
csv.writer(open("evaluation_results.csv", "w", newline="")).writerows([h] + rows)
