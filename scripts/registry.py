"""Audit the dated registry ledger. Optionally verify archived external evidence."""
import csv
from hashlib import sha256
import html
import json
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

LEDGER = Path(__file__).resolve().parents[1] / "data" / "registry.csv"
DIGEST = "c2cd0dbdcbb9556331498f36e0105bc94e93dc8db80366c36a9740a04a83e196"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def validate(table):
    rows = list(csv.DictReader(table.decode().splitlines()))
    obs = {r["file"]: r["observation"] for r in rows}
    check(len(obs) == len(rows) == 64, "snapshot filenames")
    for r in rows:
        check(Path(r["file"]).name == r["file"] and r["accessed_utc"] == "2026-12-26"
              and int(r["bytes"]) > 0 and r["url"].startswith("https://")
              and re.fullmatch("[a-f0-9]{64}", r["sha256"]), r["file"])
    hits = {i for f, v in obs.items() if f.startswith("ct") for i in v.split() if v != "No hits"}
    check(len(hits) == 25 and all(re.fullmatch("NCT[0-9]{8}", h) for h in hits), "unique candidates")
    check(obs["ct.gov"] == "NCT03568318" and obs["ct-0.json"] == "No hits", "ID and title")
    check(obs["who-test.html"] == "No results were found"
          and obs["who-alt.html"].startswith("NCT05219474 refreshed"), "search sensitivity")
    check({v for f, v in obs.items() if f.startswith("osf-")} == {"No hits", "gydnm"}, "OSF")
    check(sha256(table).hexdigest() == DIGEST, "dated ledger fingerprint")
    return rows


def external(rows, directory):
    def read(name):
        return (directory / name).read_bytes()

    def obj(name):
        return json.loads(read(name))

    def pdf(name, page):
        text = subprocess.check_output(["pdftotext", "-layout", "-f", str(page), "-l",
                                        str(page), str(directory / name), "-"])
        return " ".join(text.decode().split())

    for r in rows:
        f, expected = r["file"], r["observation"]
        b = read(f)
        check(sha256(b).hexdigest() == r["sha256"] and len(b) == int(r["bytes"]), f)
        if f.startswith("ct"):
            x = obj(f)
            ids = sorted(a["protocolSection"]["identificationModule"]["nctId"] for a in x["studies"])
            check(len(ids) == x["totalCount"] and (" ".join(ids) or "No hits") == expected, f)
        if f.startswith("who-"):
            text = " ".join(html.unescape(re.sub("<[^>]+>", " ", b.decode())).split())
            if " refreshed " in expected:
                trial, date = expected.split(" refreshed ")
                check(f"Last refreshed on: {date} Main ID: {trial}" in text, f)
            else:
                check(expected + " for:" in text, f)
        if f.startswith("osf-"):
            x = obj(f)
            ids = [a["id"] for a in x["data"]]
            check(len(ids) == x["links"]["meta"]["total"] and (" ".join(ids) or "No hits") == expected, f)
    a = obj("osf-registrations-0.json")["data"][0]["attributes"]
    check(a["date_registered"].startswith("2024-07-22") and
          "Birmingham" in a["registration_responses"]["q10.question"], "OSF candidate")
    check("8/15" in pdf("acia17.pdf", 10) and "6/8" in pdf("acia17.pdf", 10), "ACIA")
    check("Thirteen out of 19" in pdf("ciap17.pdf", 232), "CIAP")
    check("36. Kennett" in pdf("cv.pdf", 44), "dissertation index")
    check("Optimizing CI programming" in read("memphis.html").decode(), "presentation index")
    check(obj("crossmark.json")["message"]["total-results"] == 0 and
          not obj("openalex.json")["is_retracted"] and
          ET.fromstring(read("pubmed.xml")).find(".//CommentsCorrections") is None, "updates")
    check(obj("figshare.json") == [] and obj("zenodo.json")["hits"]["total"] == 0 and
          obj("github.json")["total_count"] == 0 and
          all(obj(f)["meta"]["total"] == 0 for f in
              ("datacite.json", "datacite-title.json", "datacite-thesis.json")), "repository searches")
    check(len(obj("citing-alex.json")["results"]) == 9 and
          len(obj("citations.json")["citationList"]["citation"]) == 7, "citation snapshots")
    print("Registry | 64 external snapshots verified, selected fields and conference pages checked")


if __name__ == "__main__":
    data = LEDGER.read_bytes()
    manifest = validate(data)
    for token in (b"NCT03568318", b"gydnm", b"refreshed", b"2026-12-26"):
        try:
            validate(data.replace(token, b"changed", 1))
        except ValueError:
            continue
        raise RuntimeError("mutated ledger passed")
    print("Registry | 64 dated records, 25 distinct NCT candidates, 4 mutations rejected")
    if len(sys.argv) > 1:
        external(manifest, Path(sys.argv[1]))
