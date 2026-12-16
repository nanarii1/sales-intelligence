"""Generate synthetic sales opportunities, with no real people or customers."""
import csv
from datetime import date,timedelta
from pathlib import Path
import random
rng=random.Random(19)
channels=["Inbound","Outbound","Partner"]
products=["Analytics","Automation","Cloud"]
start=date(2026,1,1)
rows=[]
for i in range(240):
    channel=rng.choice(channels); product=rng.choice(products)
    stage=rng.choices(["Won","Lost","Open"],weights=[45,30,25])[0]
    value=rng.randint(8,160)*10000
    rows.append([f"OP-{i+1:04}",(start+timedelta(days=rng.randrange(181))).isoformat(),channel,product,stage,value])
with (Path(__file__).parent/"opportunities.csv").open("w",newline="",encoding="utf-8") as f:
    writer=csv.writer(f); writer.writerow(["id","date","channel","product","stage","value_cents"]);writer.writerows(rows)
