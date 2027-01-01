#!/usr/bin/env python3
"""Fetch and validate Arkansas Forestry Division county burn bans."""
import datetime as dt
import html
import json
import re
import sys
import urllib.request
from zoneinfo import ZoneInfo

SRC = "https://mip.agri.arkansas.gov/agtools/Forestry/Fire_Info/Burn_Bans?show_districts=False"
COUNTIES = set("""Arkansas|Ashley|Baxter|Benton|Boone|Bradley|Calhoun|Carroll|Chicot|Clark|Clay|Cleburne|Cleveland|Columbia|Conway|Craighead|Crawford|Crittenden|Cross|Dallas|Desha|Drew|Faulkner|Franklin|Fulton|Garland|Grant|Greene|Hempstead|Hot Spring|Howard|Independence|Izard|Jackson|Jefferson|Johnson|Lafayette|Lawrence|Lee|Lincoln|Little River|Logan|Lonoke|Madison|Marion|Miller|Mississippi|Monroe|Montgomery|Nevada|Newton|Ouachita|Perry|Phillips|Pike|Poinsett|Polk|Pope|Prairie|Pulaski|Randolph|St. Francis|Saline|Scott|Searcy|Sebastian|Sevier|Sharp|Stone|Union|Van Buren|Washington|White|Woodruff|Yell""".split("|"))

def parse(raw, now):
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw))).strip()
    m = re.search(r"Burn Bans as of\s+([0-9/]+ [0-9:]+ [AP]M)", t, re.I)
    c = re.search(r"Burn Ban Counties\s*\(\s*(\d+)\s*\)\s*(.*?)\s*Privacy Policy", t, re.I)
    if not m or not c:
        raise ValueError("Missing official report timestamp or explicit county count/list")
    count = int(c.group(1))
    if not 0 <= count <= 75:
        raise ValueError("County count outside 0–75")
    body = c.group(2).strip()
    if count == 0 and body.casefold().rstrip(".") in ("", "none", "no counties", "no burn bans", "no counties under burn ban", "no counties under burn bans"):
        names = []
    else:
        names = [re.sub(r"^(?:Saint|St\.?)\s+Francis$", "St. Francis", n.strip(), flags=re.I) for n in body.split(",") if n.strip()]
    if len(names) != count or len(set(names)) != count or not set(names) <= COUNTIES:
        raise ValueError("County count/name validation failed")
    report = dt.datetime.strptime(m.group(1).upper(), "%m/%d/%Y %I:%M %p").replace(tzinfo=ZoneInfo("America/Chicago"))
    if report > now + dt.timedelta(minutes=10):
        raise ValueError("Report timestamp is in the future")
    return {"schema_version": 2, "source": "Arkansas Department of Agriculture, Forestry Division",
            "source_url": SRC, "as_of": m.group(1), "report_utc": report.astimezone(dt.timezone.utc).isoformat(),
            "fetched_utc": now.isoformat(), "reported_count": count, "counties_under_ban": names}

def main():
    req = urllib.request.Request(SRC, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=30) as response:
        raw = response.read().decode("utf-8", "replace")
    result = parse(raw, dt.datetime.now(dt.timezone.utc))
    with open(sys.argv[1] if len(sys.argv) > 1 else "burnbans.json", "w", encoding="utf-8") as output:
        json.dump(result, output, indent=2)
        output.write("\n")
    print(result["reported_count"], "counties", result["as_of"])

if __name__ == "__main__":
    main()
