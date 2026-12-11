import streamlit as st
import os
import sys

# Sicherstellen, dass das core-Paket beim Start über Streamlit gefunden wird
aktueller_pfad = os.path.dirname(os.path.abspath(__file__))
if aktueller_pfad not in sys.path:
    sys.path.insert(0, aktueller_pfad)

from core.api_client import AwattarApiClient
from core.database import DatabaseManager
from core.analyzer import StrompreisAnalyzer

def main():
    # Objekte der Kern-Logik erstellen
    api_client = AwattarApiClient()
    db_manager = DatabaseManager()
    analyzer = StrompreisAnalyzer()

    # Seiteneinstellungen
    st.set_page_config(page_title="Strompreis-Assistent", page_icon="⚡", layout="centered")

    # Kopfbereich
    st.title("⚡ Strompreis-Assistent")
    st.write("Willkommen! Diese Anwendung hilft Ihnen, Stromkosten im Haushalt zu sparen.")
    
    st.divider()

    # Bereich 1: Daten abrufen
    st.header("🔄 Daten-Synchronisation")
    st.write("Verbindet sich mit der aWATTar-API, um die aktuellen Preise abzurufen.")
    
    if st.button("Aktuelle Strompreise abrufen", type="primary"):
        with st.spinner("Daten werden geladen..."):
            api_daten = api_client.fetch_current_prices()
            if api_daten:
                db_manager.save_market_prices(api_daten)
                st.success("✅ Erfolgreich: Die aktuellen Strompreise wurden gespeichert!")
            else:
                st.error("❌ Fehler: Es konnten keine Daten abgerufen werden.")

    st.divider()

    # Bereich 2: Berechnung pro Gerät (Dropdown)
    st.header("🔌 Günstigste Startzeit berechnen")
    st.write("Wählen Sie ein Haushaltsgerät aus, um die beste Startzeit zu ermitteln.")

    # Geräteliste mit Standard-Leistung (kW) und Standard-Laufzeit (h)
    geraete_daten = {
        "Waschmaschine": {"leistung": 2.0, "laufzeit": 2.0},
        "Geschirrspüler": {"leistung": 1.5, "laufzeit": 3.0},
        "Wäschetrockner": {"leistung": 2.5, "laufzeit": 2.0},
        "Backofen": {"leistung": 3.0, "laufzeit": 1.0},
        "Elektroauto": {"leistung": 11.0, "laufzeit": 4.0},
        "Wärmepumpe": {"leistung": 5.0, "laufzeit": 5.0},
        "Staubsauger": {"leistung": 0.8, "laufzeit": 1.0}
    }

    # 1. Dropdown zur Geräteauswahl
    auswahl_geraet = st.selectbox(
        "Wählen Sie ein Gerät aus:",
        options=list(geraete_daten.keys())
    )

    # Standardwerte des gewählten Geräts
    standard_leistung = geraete_daten[auswahl_geraet]["leistung"]
    standard_laufzeit = geraete_daten[auswahl_geraet]["laufzeit"]

    # 2. Eingabefeld, dessen Standardwert vom gewählten Gerät abhängt
    laufzeit = st.number_input(
        "Benoetigte Laufzeit (in Stunden):",
        min_value=1.0, 
        max_value=24.0, 
        value=standard_laufzeit, 
        step=1.0
    )
    
    # Leistung des Geräts zur Info anzeigen
    st.caption(f"ℹ️ Geschätzte Leistung für dieses Gerät: {standard_leistung} kW")

    if st.button("Beste Startzeit ermitteln"):
        with st.spinner("Berechnung läuft..."):
            api_daten = api_client.fetch_current_prices()
            
            if api_daten:
                empfehlung = analyzer.finde_beste_startzeit(api_daten, laufzeit)
                
                if "fehler" in empfehlung:
                    st.error(empfehlung["fehler"])
                else:
                    st.success(f"💡 Empfehlung für Ihre {auswahl_geraet}:")
                    
                    # Ergebnisse als Metrik-Karten anzeigen
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric(label="Beste Startzeit", value=f"Ab {empfehlung['start_time']} Uhr")
                    with col2:
                        st.metric(label="Durchschnittlicher Preis", value=f"{empfehlung['durchschnitt_preis']} Cent/kWh")
                    
                    # Geschätzte Kosten für diesen Lauf
                    gesamtkosten = round((standard_leistung * laufzeit * empfehlung['durchschnitt_preis']) / 100, 2)
                    st.info(f"💰 Geschätzte Gesamtkosten für diesen Lauf: ca. {gesamtkosten} €")
                    
                    # Berechnung in der Historie speichern
                    db_manager.insert_device(auswahl_geraet, standard_leistung, laufzeit)
            else:
                st.error("❌ Keine Preisdaten vorhanden. Bitte zuerst Preise abrufen!")

if __name__ == "__main__":
    main()