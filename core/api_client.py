import requests
from datetime import datetime

class AwattarApiClient:
    def __init__(self):
        # Offizielle aWATTar-API für Börsenstrompreise
        self.url = "https://api.awattar.de/v1/marketdata"

    def fetch_current_prices(self):
        """Ruft die Strompreise von der API ab und bereitet sie auf"""
        try:
            # Anfrage mit maximal 10 Sekunden Timeout
            response = requests.get(self.url, timeout=10)
            response.raise_for_status() # Wirft bei HTTP-Fehlern eine Exception
            
            raw_data = response.json()
            market_prices = []
            
            # Rohdaten der API umwandeln
            for item in raw_data.get("data", []):
                # Unix-Timestamp (ms) in lesbare Uhrzeit umwandeln
                start_dt = datetime.fromtimestamp(item["start_timestamp"] / 1000)
                start_hour = start_dt.strftime("%H:00")
                
                # Umrechnung von EUR/MWh in Cent/kWh
                # Formel: Rohpreis / 10
                price_eur_mwh = item["marketprice"]
                price_cent_kwh = round(price_eur_mwh / 10, 2)
                
                market_prices.append({
                    "timestamp": item["start_timestamp"],
                    "uhrzeit": start_hour,
                    "preis": price_cent_kwh
                })
                
            return market_prices
            
        except Exception as e:
            print(f"Fehler beim API-Abruf: {e}")
            return None