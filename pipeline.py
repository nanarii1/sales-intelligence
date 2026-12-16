"""Validate synthetic CRM exports, aggregate via SQL and build a portable dashboard."""
import argparse
import csv
from datetime import date
import json
from pathlib import Path
import sqlite3
BASE=Path(__file__).parent

SCHEMA = """
CREATE TABLE opportunity(id TEXT PRIMARY KEY, occurred_on TEXT NOT NULL,
channel TEXT NOT NULL, product TEXT NOT NULL, stage TEXT NOT NULL,
value_cents INTEGER NOT NULL CHECK(value_cents>0));
"""
def summarize(path):
    rejected=0
    with sqlite3.connect(":memory:") as db:
        db.executescript(SCHEMA)
        with open(path,encoding="utf-8",newline="") as file:
            for row in csv.DictReader(file):
                try:
                    d=date.fromisoformat(row["date"]).isoformat()
                    cents=int(row["value_cents"])
                    if (not row["id"].strip() or row["channel"] not in {"Inbound","Outbound","Partner"}
                        or row["product"] not in {"Analytics","Automation","Cloud"}
                        or row["stage"] not in {"Won","Lost","Open"} or not 0<cents<=1_000_000_000):
                        raise ValueError("Invalid opportunity")
                    db.execute("INSERT INTO opportunity VALUES(?,?,?,?,?,?)",(row["id"],d,row["channel"],row["product"],row["stage"],cents))
                except (AttributeError,ValueError,KeyError,TypeError,sqlite3.IntegrityError):
                    rejected+=1
        db.commit()
        db.row_factory=sqlite3.Row
        records=[dict(r) for r in db.execute("""
            SELECT substr(occurred_on,1,7) month, channel, product, stage,
                   COUNT(*) deals,SUM(value_cents) value_cents
              FROM opportunity GROUP BY 1,2,3,4 ORDER BY 1,2,3,4
        """)]
        return {"accepted":db.execute("SELECT COUNT(*) FROM opportunity").fetchone()[0],"rejected":rejected,"rows":records}

def build(source,output):
    report=summarize(source)
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    data=json.dumps(report,indent=2)
    (output/"report.json").write_text(data+"\n",encoding="utf-8")
    template=(BASE/"dashboard.template.html").read_text(encoding="utf-8")
    safe_data=data.replace("<","\\u003c")
    (output/"index.html").write_text(template.replace("__REPORT_JSON__",safe_data),encoding="utf-8")
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",default=str(BASE/"data/opportunities.csv"))
    p.add_argument("--output",default=str(BASE/"docs"))
    a=p.parse_args()
    result=build(a.input,a.output)
    print(f"{result['accepted']} accepted; {result['rejected']} rejected. Dashboard generated.")
if __name__=="__main__": main()
