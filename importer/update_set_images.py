"""Aktualisiert die Bild-URLs aller Sets aus der Rebrickable-API.

Rebrickable vergibt eine neue Bild-URL, wenn ein Set-Bild ersetzt wird. Alte
URLs können dann ins Leere zeigen. Dieses Skript holt für jedes Set in
``set_list.py`` die aktuelle ``set_img_url`` und schreibt sie in:

- ``importer/raw/<id>_info.json`` (Quelle für ``create_database.py``)
- ``frontend/public/database/info/<id>.json``
- ``frontend/public/database/sets.json``

Aufruf aus dem ``importer``-Verzeichnis::

    uv run python update_set_images.py --dry-run   # nur anzeigen
    uv run python update_set_images.py             # schreiben

Benötigt ``REBRICKABLE_AUTH_TOKEN`` (über ``.env`` oder Umgebungsvariable).
"""

import argparse
import json
import os
import sys
import time

import requests
from dotenv import load_dotenv

from file_handling import (
    get_database_set_info_filepath,
    get_database_sets_filepath,
    get_set_id,
    get_set_info_filepath,
)
from set_list import set_list

load_dotenv()

API_URL = "https://rebrickable.com/api/v3/lego/sets/{set_id}/"
# Rebrickable begrenzt API-Aufrufe; 1 s Abstand vermeidet 429-Antworten.
REQUEST_DELAY_SECONDS = 1.0
REQUEST_TIMEOUT_SECONDS = 30
MAX_RETRIES = 3


class ApiError(Exception):
    pass


def get_auth_token():
    token = os.getenv("REBRICKABLE_AUTH_TOKEN")
    if not token:
        raise SystemExit(
            "Die Umgebungsvariable 'REBRICKABLE_AUTH_TOKEN' ist nicht gesetzt."
        )
    return token


def read_json(filepath):
    with open(filepath, "r", encoding="utf-8") as file:
        return json.load(file)


def write_json(filepath, data, *, indent=None):
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=indent,
            ensure_ascii=False,
            separators=(",", ":") if indent is None else None,
        )


def fetch_set_info(session, token, set_id):
    """Holt die Set-Infos und wiederholt bei Rate-Limits/Serverfehlern."""
    headers = {"Authorization": f"key {token}"}

    for attempt in range(1, MAX_RETRIES + 1):
        response = session.get(
            API_URL.format(set_id=set_id),
            headers=headers,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        if response.status_code == 200:
            return response.json()

        retryable = response.status_code == 429 or response.status_code >= 500
        if retryable and attempt < MAX_RETRIES:
            retry_after = response.headers.get("Retry-After")
            delay = float(retry_after) if retry_after else attempt * 2.0
            print(
                f"  {response.status_code} für {set_id}, "
                f"neuer Versuch in {delay:.1f}s …"
            )
            time.sleep(delay)
            continue

        raise ApiError(
            f"{set_id}: HTTP {response.status_code} – {response.text.strip()}"
        )

    raise ApiError(f"{set_id}: Anfrage fehlgeschlagen")


def update_raw_info(short_id, set_info, *, dry_run):
    """Aktualisiert die Rohdaten eines Sets und meldet die alte URL."""
    filepath = get_set_info_filepath(short_id)
    new_url = set_info.get("set_img_url")

    if not new_url:
        return None, "keine Bild-URL in der API-Antwort"

    if not os.path.exists(filepath):
        if not dry_run:
            write_json(filepath, set_info, indent=2)
        return None, "Rohdaten fehlten (werden vollständig angelegt)"

    raw_info = read_json(filepath)
    old_url = raw_info.get("set_img_url")
    if old_url == new_url:
        return old_url, None

    raw_info["set_img_url"] = new_url
    if not dry_run:
        write_json(filepath, raw_info, indent=2)
    return old_url, None


def update_database_info(short_id, new_url, *, dry_run):
    filepath = get_database_set_info_filepath(short_id)
    if not os.path.exists(filepath):
        return "Datenbank-Info fehlt (create_database.py ausführen)", False

    info = read_json(filepath)
    if info.get("imageUrl") == new_url:
        return None, False

    info["imageUrl"] = new_url
    if not dry_run:
        write_json(filepath, info)
    return None, True


def update_sets_overview(image_urls, *, dry_run):
    """Schreibt alle neuen URLs gebündelt in sets.json."""
    filepath = get_database_sets_filepath()
    if not os.path.exists(filepath):
        return 0

    sets = read_json(filepath)
    changed = 0
    for lego_set in sets:
        new_url = image_urls.get(lego_set.get("id"))
        if new_url and lego_set.get("imageUrl") != new_url:
            lego_set["imageUrl"] = new_url
            changed += 1

    if changed and not dry_run:
        write_json(filepath, sets, indent=4)
    return changed


def main():
    parser = argparse.ArgumentParser(
        description="Set-Bild-URLs aus der Rebrickable-API aktualisieren."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Änderungen nur anzeigen, nichts schreiben.",
    )
    args = parser.parse_args()

    token = get_auth_token()
    session = requests.Session()

    image_urls = {}
    failures = []
    changed_raw = 0
    changed_db = 0
    warnings = []

    print(
        f"{len(set_list)} Sets werden geprüft"
        f"{' (Dry-Run)' if args.dry_run else ''} …"
    )

    for index, lego_set in enumerate(set_list, start=1):
        short_id = lego_set["id"]
        set_id = get_set_id(short_id)
        try:
            set_info = fetch_set_info(session, token, set_id)
        except (ApiError, requests.RequestException) as error:
            failures.append(str(error))
            print(f"[{index}/{len(set_list)}] {short_id}: FEHLER – {error}")
            continue

        new_url = set_info.get("set_img_url")
        if not new_url:
            warnings.append(f"{short_id}: API liefert keine Bild-URL")
            print(f"[{index}/{len(set_list)}] {short_id}: übersprungen (keine URL)")
            continue

        old_url, raw_warning = update_raw_info(
            short_id, set_info, dry_run=args.dry_run
        )
        if raw_warning:
            warnings.append(f"{short_id}: {raw_warning}")

        db_warning, db_changed = update_database_info(
            short_id, new_url, dry_run=args.dry_run
        )
        if db_warning:
            warnings.append(f"{short_id}: {db_warning}")
        if db_changed:
            changed_db += 1

        if old_url != new_url:
            image_urls[short_id] = new_url
            changed_raw += 1
            print(f"[{index}/{len(set_list)}] {short_id}: {old_url} -> {new_url}")
        else:
            print(f"[{index}/{len(set_list)}] {short_id}: aktuell")

        if index < len(set_list):
            time.sleep(REQUEST_DELAY_SECONDS)

    # sets.json enthält numerische IDs; im Mapping stehen sie als Strings.
    changed_overview = update_sets_overview(
        {int(short_id): url for short_id, url in image_urls.items()},
        dry_run=args.dry_run,
    )

    print()
    verb = "würden aktualisiert" if args.dry_run else "aktualisiert"
    print(
        f"Fertig: {changed_raw} Rohdaten und {changed_db} Info-Dateien {verb}, "
        f"{changed_overview} Einträge in sets.json {verb}."
    )
    for warning in warnings:
        print(f"Warnung: {warning}")
    if failures:
        print(f"{len(failures)} Set(s) konnten nicht abgerufen werden:", file=sys.stderr)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
