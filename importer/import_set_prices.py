import os
import requests
import json
from file_handling import get_database_prices_filepath, get_set_id
from set_list import set_list

api_key = os.getenv("BRICKOWL_API_KEY")
boid_url = "https://api.brickowl.com/v1/catalog/id_lookup"
price_url = "https://api.brickowl.com/v1/catalog/price_history"


def get_boid(set_number):
    params = {
        "key": api_key,
        "id": set_number,
        "type": "Set",
    }
    response = requests.get(boid_url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    boid = data.get("boids", [None])[0]
    if boid is None:
        raise ValueError(f"BOID für Set-Nummer {set_number} nicht gefunden.")
    return boid


def get_price(boid: str, used_discount: float = 0.65) -> float:
    params_price = {
        "key": api_key,
        "boid": boid,
        "currency": "EUR",
    }
    response_price = requests.get(price_url, params=params_price, timeout=10)
    response_price.raise_for_status()
    data_price = response_price.json()

    def val(key: str) -> float:
        return float(data_price.get(key) or 0)

    # 1. Gebraucht-Verkäufe der letzten 6 Monate
    if (p := val("6months_qty_average_used")) > 0:
        return round(p, 2)

    # 2. Gebraucht-Verkäufe der letzten 2 Jahre
    if (p := val("2year_qty_average_used")) > 0:
        return round(p, 2)

    # 3. Günstigstes aktuelles gebrauchtes Angebot
    if (p := val("current_min_used")) > 0:
        return round(p, 2)

    # 4. Fallback auf Neupreis mit Abschlag, falls gar keine Gebraucht-Daten existieren
    if (p := val("6months_qty_average_new")) > 0:
        return round(p * used_discount, 2)
    if (p := val("current_min_new")) > 0:
        return round(p * used_discount, 2)

    return 0.0


def main():
    set_prices = {}
    for set_number in [lego_set["id"] for lego_set in set_list]:
        try:
            set_number = get_set_id(set_number)
            boid = get_boid(set_number)
            price = get_price(boid)
            set_prices[set_number] = {"boid": boid, "price": price}
            print(f"Set-Nummer: {set_number}, BOID: {boid}, Preis: {price} EUR")

        except Exception as e:
            print(f"Fehler beim Abrufen von Daten für Set-Nummer {set_number}: {e}")

    with open(get_database_prices_filepath(), "w", encoding="utf-8") as f:
        json.dump(set_prices, f, indent=4)


if __name__ == "__main__":
    # print(get_price(248506))
    main()
