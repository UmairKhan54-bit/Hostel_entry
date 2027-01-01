#!/usr/bin/env python3
"""Download, validate and prepare UCI Occupancy Detection data (dataset 357)."""
import csv, io, urllib.request, zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/357/occupancy+detection.zip"
OUT = Path("data"); OUT.mkdir(exist_ok=True)
NUMERIC = ("Temperature","Humidity","Light","CO2","HumidityRatio")

def main():
    archive = urllib.request.urlopen(URL, timeout=45).read()
    with zipfile.ZipFile(io.BytesIO(archive)) as zf:
        names = [n for n in zf.namelist() if n.lower().endswith(".txt")]
        if not names: raise RuntimeError("No .txt data files found in UCI archive.")
        source = next((n for n in names if n.lower().endswith("datatraining.txt")), names[0])
        raw = io.TextIOWrapper(zf.open(source), encoding="utf-8-sig")
        reader = csv.DictReader(raw)
        required = {"date","Temperature","Humidity","Light","CO2","HumidityRatio","Occupancy"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Unexpected columns: {reader.fieldnames}")
        rows=[]; seen=set(); dropped=0
        for row in reader:
            try:
                item={k:float(row[k]) for k in NUMERIC}
                occupancy=int(row["Occupancy"])
                date=row["date"].strip()
                if occupancy not in (0,1) or not date or item["CO2"] < 0: raise ValueError()
                key=(date,occupancy,tuple(item.values()))
                if key in seen: dropped+=1; continue
                seen.add(key)
                rows.append({"date":date,**{k:item[k] for k in NUMERIC},"Occupancy":occupancy,
                             "CROWDED":int(occupancy == 1 and item["CO2"] > 1000)})
            except (ValueError,TypeError,KeyError): dropped+=1
    target=OUT/"prepared_occupancy.csv"
    with target.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    occupied=sum(r["Occupancy"] for r in rows); crowded=sum(r["CROWDED"] for r in rows)
    summary=(f"Source: UCI Occupancy Detection (ID 357)\nArchive: {URL}\nFile used: {source}\n"
             f"Rows kept: {len(rows)}\nRows dropped: {dropped}\nOccupied rows: {occupied}\n"
             f"CROWDED rows (Occupancy=1 AND CO2>1000 ppm): {crowded}\n")
    (OUT/"dataset_summary.txt").write_text(summary,encoding="utf-8")
    print(summary); print(f"Prepared data: {target}")

if __name__ == "__main__": main()
