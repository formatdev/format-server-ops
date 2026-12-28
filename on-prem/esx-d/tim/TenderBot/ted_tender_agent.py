import argparse
import json
import time
from functools import lru_cache
import requests
from openai import OpenAI
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import datetime
import os
from dotenv import load_dotenv
from pathlib import Path
import xml.etree.ElementTree as ET
from math import radians, cos, sin, asin, sqrt
from jinja2 import Environment, FileSystemLoader
from procurement_documents import DocumentCollector, document_links, xml_lines
from tender_analysis import TenderAnalyser, FIELD_LABELS
from document_reading import DocumentReader

# === LOAD CONFIG ===
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

TED_URL = os.getenv("TED_URL")
RSS_URL = os.getenv("TED_RSS_URL")
TED_XML_BASE = os.getenv("TED_XML_BASE", "https://ted.europa.eu/en/notice")

SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
EMAIL_FROM = os.getenv("EMAIL_FROM")
EMAIL_TO_RAW = os.getenv("EMAIL_TO", "")
EMAIL_TO_LIST = [e.strip() for e in EMAIL_TO_RAW.replace(";", ",").split(",") if e.strip()]

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# Manual TIM deployment: pin both model settings even when .env still lists 6.1.
GPT_MODEL = "gpt-6.2-sol"
GPT_FALLBACK_MODEL = ""
GPT_ENABLED = True

MAX_TENDERS = 20
HEADERS = {'User-Agent': 'Mozilla/5.0'}
_last_geocode = 0.0

# === LOGGING SETUP ===
run_id = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
log_dir = BASE_DIR / "logs" / run_id
log_dir.mkdir(parents=True, exist_ok=True)

def write_log(filename, content):
    (log_dir / filename).write_text(content, encoding='utf-8')

def fetch_tenders():
    r = requests.get(RSS_URL, headers=HEADERS, timeout=30)
    r.raise_for_status()
    write_log("1-rss-feed.xml", r.text)

    root = ET.fromstring(r.content)
    items = root.findall(".//item")

    tenders = []
    for i, item in enumerate(items[:MAX_TENDERS]):
        link = item.find("link").text
        title = item.find("title").text
        pub_date = item.find("pubDate").text
        tenders.append({"url": link, "title": title, "pub_date": pub_date})

    write_log("2-rss-tenders.txt", "\n".join([f"{t['title']} → {t['url']}" for t in tenders]))
    return tenders

def extract_text_from_tender(url, idx):
    # Preserve the tested TED XML endpoint; retain field names and lot boundaries.
    notice_id = url.rstrip("/").split("/")[-1]
    xml_url = f"{TED_XML_BASE}/{notice_id}/xml"
    r = requests.get(xml_url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    write_log(f"4-tender-{idx:02d}-raw.xml", r.text)
    root = ET.fromstring(r.content)
    collector = DocumentCollector(
        log_dir / f"tender-{idx:02d}-documents",
        max_files=int(os.getenv("DOCUMENT_MAX_FILES", "100")),
        max_bytes=int(os.getenv("DOCUMENT_MAX_BYTES", "50000000")),
        max_total_bytes=int(os.getenv("DOCUMENT_MAX_TOTAL_BYTES", "200000000")),
        max_depth=int(os.getenv("DOCUMENT_MAX_DEPTH", "3")),
        ocr_languages=os.getenv("PDF_OCR_LANGUAGES", ""),
    )
    collector.add(xml_url, "TED notice XML", "read", text=xml_lines(root))
    sources = collector.collect(document_links(root))
    lot_ids = []
    for element in root.iter():
        if element.tag.split("}")[-1] == "ProcurementProjectLot":
            identifier = element.find("{*}ID")
            if identifier is not None and identifier.text:
                lot_ids.append(identifier.text.strip())
    # Legacy TED notices use LOT_NO attributes rather than UBL lot IDs.
    if not lot_ids:
        lot_ids = [e.attrib["LOT_NO"] for e in root.iter() if e.attrib.get("LOT_NO")]
    write_log(f"5-tender-{idx:02d}-clean.txt", "\n\n".join(f"SOURCE {s.id}: {s.name}\n{s.text}" for s in sources if s.text))
    return sources, list(dict.fromkeys(lot_ids))


@lru_cache(maxsize=512)
def geocode_address(address):
    global _last_geocode
    time.sleep(max(0, 1.1 - (time.monotonic() - _last_geocode)))
    _last_geocode = time.monotonic()
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": address, "format": "json", "limit": 1}
    headers = {"User-Agent": "TenderBot/1.0 (peter@format.lu)"}

    try:
        r = requests.get(url, params=params, headers=headers, timeout=10)
        if r.status_code != 200:
            print(f"Geocoding HTTP error {r.status_code} for {address}")
            return None, None
        data = r.json()
        if data:
            return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception as e:
        print(f"Geocoding error for {address}: {e}")
    return None, None

def haversine(lat1, lon1, lat2, lon2):
    # Radius of Earth in kilometers
    R = 6371.0
    d_lat = radians(lat2 - lat1)
    d_lon = radians(lon2 - lon1)
    a = sin(d_lat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(d_lon/2)**2
    c = 2 * asin(sqrt(a))
    return round(R * c, 1)

def generate_email_body_html(tenders, operational_error=None):
    today = datetime.date.today().strftime("%B %d, %Y")
    groups = {key: [] for key in ("relevant", "partially", "irrelevant", "unanalysed")}
    for tender in tenders:
        if tender.get("analysis_error"):
            category = "unanalysed"
        else:
            labels = {lot["relevance"] for lot in tender["analysis"]["lots"]}
            category = "relevant" if "relevant" in labels else "partially" if "partially_relevant" in labels else "unanalysed" if "uncertain" in labels else "irrelevant"
        groups[category].append(tender)
    env = Environment(loader=FileSystemLoader(BASE_DIR), autoescape=True)
    return env.get_template("email_template.html").render(
        subject=f"Tender Digest – {today}", operational_error=operational_error,
        field_labels=FIELD_LABELS, **groups
    )


def send_email(subject, html_body):
    msg = MIMEMultipart("alternative")
    msg["From"] = EMAIL_FROM
    msg["To"] = ", ".join(EMAIL_TO_LIST)  # header only
    msg["Subject"] = subject

    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.sendmail(
            from_addr=EMAIL_FROM,
            to_addrs=EMAIL_TO_LIST,  # real recipients
            msg=msg.as_string()
        )


def main():
    parser = argparse.ArgumentParser(description="Analyse TED notices and public procurement documents")
    parser.add_argument("--no-email", action="store_true", help="Save an HTML preview without sending email")
    parser.add_argument("--notice", help="Analyse one notice ID instead of the RSS feed")
    args = parser.parse_args()
    today = datetime.date.today().strftime("%B %d, %Y")
    print(f"Fetching TED tenders for {today}...")
    if args.notice:
        import re
        if not re.fullmatch(r"\d+-\d{4}", args.notice):
            parser.error("--notice must have the format 64862-2026")
        tenders = [{"url": f"https://ted.europa.eu/en/notice/-/detail/{args.notice}", "title": args.notice}]
    else:
        tenders = fetch_tenders()
    analyser, preflight_error = None, None
    try:
        client = OpenAI(api_key=OPENAI_API_KEY, timeout=300, max_retries=2)
        analyser = TenderAnalyser(client, GPT_MODEL, (BASE_DIR / "gpt_prompt.txt").read_text(encoding="utf-8"),
                                  log_dir, fallback_model=GPT_FALLBACK_MODEL)
        analyser.preflight()
    except Exception as exc:
        preflight_error = f"AI startup check failed: {type(exc).__name__}: {exc}"
        write_log("ai-startup-error.txt", preflight_error)
    failures = 0
    for idx, tender in enumerate(tenders, 1):
        tender["sources"] = []
        try:
            sources, lot_ids = extract_text_from_tender(tender["url"], idx)
            tender["sources"] = [dict(id=s.id, name=s.name, url=s.url, status=s.status, detail=s.detail) for s in sources]
            if preflight_error:
                raise RuntimeError(preflight_error)
            reader = DocumentReader(client, analyser.model, log_dir / f"tender-{idx:02d}-documents",
                                    max_calls=int(os.getenv("DOCUMENT_MAX_AI_READINGS", "40")))
            reader.enrich(sources)
            tender["sources"] = [dict(id=s.id, name=s.name, url=s.url, status=s.status, detail=s.detail) for s in sources]
            tender["coverage_incomplete"] = any(s.status not in ("read", "ai_read", "duplicate", "archive") for s in sources)
            write_log(f"5-tender-{idx:02d}-clean.txt", "\n\n".join(f"SOURCE {s.id}: {s.name}\n{s.text}" for s in sources if s.text))
            # Each tender keeps its own analysis and full source inputs for traceability.
            analyser.directory = log_dir / f"tender-{idx:02d}-analysis"
            analyser.directory.mkdir(parents=True, exist_ok=True)
            result = analyser.analyse(sources, lot_ids, tender["url"])
            tender["analysis"] = result.model_dump()
            tender["model"] = analyser.model
            for lot in tender["analysis"]["lots"]:
                lot["distance_km"] = None
                if lot["location_address"]:
                    lat, lon = geocode_address(lot["location_address"])
                    hlat, hlon = geocode_address("49 rue Gabriel Lippmann, Niederanven, Luxembourg")
                    if all(v is not None for v in (lat, lon, hlat, hlon)):
                        lot["distance_km"] = haversine(hlat, hlon, lat, lon)
        except Exception as exc:
            failures += 1
            tender["analysis_error"] = f"Not analysed — manual review required. {type(exc).__name__}: {exc}"
            write_log(f"6-tender-{idx:02d}-error.txt", tender["analysis_error"])
    html_body = generate_email_body_html(tenders, preflight_error)
    write_log("7-email-body.html", html_body)
    write_log("run-result.json", json.dumps({"model": analyser.model if analyser else GPT_MODEL,
              "tenders": len(tenders), "analysis_failures": failures,
              "ai_startup_error": preflight_error, "email_requested": not args.no_email}, indent=2))
    if args.no_email:
        print(f"Preview saved; email not sent: {log_dir / '7-email-body.html'}")
    else:
        subject = f"📋 FO/NL Tender Digest – {today}"
        if failures:
            subject += f" — {failures} analysis failure(s)"
        elif preflight_error:
            subject += " — AI startup failure"
        send_email(subject, html_body)
        print(f"Email accepted by SMTP. Logs saved to: {log_dir}")
    if failures or preflight_error:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
