import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_name="daten.db"):
        self.db_name = db_name
        self.init_database()

    def _get_connection(self):
        return sqlite3.connect(self.db_name)

    def init_database(self):
        """Erstellt die benötigten Tabellen, falls sie noch nicht existieren"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Tabelle 1: Börsenstrompreise
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS marktplatz_preise (
                    timestamp INTEGER PRIMARY KEY,
                    uhrzeit TEXT,
                    preis REAL
                )
            """)
            # Tabelle 2: Geräte und simulierter Verbrauch
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS geraete_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    geraet_name TEXT,
                    leistung REAL,
                    laufzeit REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def save_market_prices(self, price_list):
        """Speichert die abgerufenen Preise in der Datenbank"""
        if not price_list:
            return
        with self._get_connection() as conn:
            cursor = conn.cursor()
            for item in price_list:
                cursor.execute("""
                    INSERT OR REPLACE INTO marktplatz_preise (timestamp, uhrzeit, preis)
                    VALUES (?, ?, ?)
                """, (item["timestamp"], item["uhrzeit"], item["preis"]))
            conn.commit()

    def insert_device(self, name, leistung, laufzeit):
        """Protokolliert eine Geräte-Berechnung in der Datenbank"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO geraete_log (geraet_name, leistung, laufzeit)
                VALUES (?, ?, ?)
            """, (name, leistung, laufzeit))
            conn.commit()