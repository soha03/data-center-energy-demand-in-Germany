"""Day-ahead workload shifting using published delivery-day prices."""
from __future__ import annotations
import csv, math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
INPUT=ROOT/"data"/"processed"/"smard_germany_hourly_system_context_2024_2025.csv"
OUTPUT=ROOT/"outputs"/"tables"
ANNUAL_DEMAND_TWH={2024:20.0,2025:21.3}
PATTERNS={"flat":{"night":1.0,"shoulder":1.0,"day":1.0},
          "moderate":{"night":0.9,"shoulder":1.0,"day":1.1},
          "pronounced":{"night":0.75,"shoulder":1.0,"day":1.25}}
FLEX=(0.05,0.10,0.20,0.30)
HEADROOM=(0.05,0.10,0.20,0.30)
DEADLINES=(2,4,8,12)

def read_rows():
    if not INPUT.exists(): raise FileNotFoundError(f"Missing {INPUT}; retrieve SMARD data first.")
    rows=[]
    with INPUT.open(newline="",encoding="utf-8-sig") as f:
        for raw in csv.DictReader(f):
            try: price=float(raw["day_ahead_price"]); stamp=datetime.fromisoformat(raw["timestamp_germany"])
            except (KeyError,TypeError,ValueError): continue
            if math.isfinite(price):
                rows.append({"timestamp":stamp,"date":stamp.date().isoformat(),
                             "year":stamp.year,"hour":stamp.hour,"price":price})
    return rows

def make_profile(rows,pattern,annual_twh):
    weights=[]
    for r in rows:
        h=r["hour"]
        weights.append(pattern["night"] if h<=6 else pattern["day"] if 8<=h<=19 else pattern["shoulder"])
    total=sum(weights)
    if total<=0: raise ValueError("Invalid profile weights")
    target=annual_twh*1_000_000
    return [w*target/total for w in weights]

def schedule(rows,base,flex_share,headroom_pct,deadline_hours):
    """Schedule jobs using published day-ahead prices known before delivery."""
    n=len(rows)
    if len(base)!=n: raise ValueError("Input lengths differ")
    if not 0<=flex_share<=1 or headroom_pct<0 or deadline_hours<0: raise ValueError("Invalid parameter")
    additions=[0.0]*n; result=list(base); requested=moved=0.0; covered=0
    for release in range(n):
        job=base[release]*flex_share
        if job<=0: continue
        candidates=[]; end=min(n-1,release+deadline_hours)
        for target in range(release+1,end+1):
            if rows[target]["date"]!=rows[release]["date"]: break
            target_price = rows[target]["price"]
            # Never defer work into an hour with an equal or higher price.
            if target_price < rows[release]["price"]:
                candidates.append((target, target_price))
        if not candidates: continue
        covered += 1
        requested += job
        candidates.sort(key=lambda item:(item[1],item[0]))
        remaining=job
        for target,_known_price in candidates:
            room=max(0.0,base[target]*headroom_pct-additions[target])
            allocation=min(room,remaining)
            additions[target]+=allocation; remaining-=allocation
            if remaining<=1e-8: break
        moved+=job-remaining
        result[release]-=job-remaining
    return [result[i]+additions[i] for i in range(n)],requested,moved,covered

def summarise(rows,loads,requested,moved,year,pattern,flex,cap,deadline,covered):
    total=sum(loads); avg=total/len(loads); peak=max(loads)
    weighted=sum(x*r["price"] for x,r in zip(loads,rows))/total
    cutoff=sorted(r["price"] for r in rows)[math.floor(.9*(len(rows)-1))]
    top=100*sum(x for x,r in zip(loads,rows) if r["price"]>=cutoff)/total
    return {"year":year,"diurnal_pattern":pattern,"flexible_share_of_hourly_load_pct":100*flex,
      "receiver_headroom_above_base_profile_pct":100*cap,"maximum_workload_delay_hours":deadline,
      "annual_demand_twh":total/1_000_000,"mean_load_mw":avg,"maximum_hourly_load_mw":peak,
      "load_factor":avg/peak if peak else None,"load_weighted_day_ahead_price_eur_mwh":weighted,
      "energy_share_top_decile_price_hours_pct":top,"requested_deferrable_energy_mwh":requested,
      "actually_deferred_energy_mwh":moved,
      "share_of_requested_deferrable_energy_scheduled_pct":100*moved/requested if requested else 0,
      "hours_with_eligible_future_delivery_hours":covered,
      "scheduling_information":"published day-ahead prices for the delivery day; assumed known before delivery starts",
      "status":"analyst scenario; not observed data-centre load"}

def run(rows):
    by_year=defaultdict(list)
    for r in rows: by_year[r["year"]].append(r)
    out=[]
    for year,yr in sorted(by_year.items()):
        if year not in ANNUAL_DEMAND_TWH: continue
        for name,pattern in PATTERNS.items():
            base=make_profile(yr,pattern,ANNUAL_DEMAND_TWH[year])
            for flex in FLEX:
                for cap in HEADROOM:
                    for deadline in DEADLINES:
                        loads,req,moved,covered=schedule(yr,base,flex,cap,deadline)
                        out.append(summarise(yr,loads,req,moved,year,name,flex,cap,deadline,covered))
    return out

def main():
    rows=read_rows(); output=run(rows); OUTPUT.mkdir(parents=True,exist_ok=True)
    path=OUTPUT/"data_centre_operational_flexibility.csv"
    with path.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(output[0])); writer.writeheader(); writer.writerows(output)
    print(f"Generated {len(output)} operational scenarios from {len(rows)} hours.")
    print(f"Output: {path}")
    print("Scheduling uses published day-ahead prices assumed available before the delivery day.")

if __name__=="__main__": main()
