"""Bricht eine Pipeline ab, wenn ein OpenTofu-Plan etwas zerstört.

Eingabe erzeugen:  tofu plan -out plan.bin
                   tofu show -json plan.bin | Out-File plan.json -Encoding utf8
Aufruf:            python plan_pruefer.py plan.json [--erlaube ADRESSE ...]
"""

import sys
import json

def lade_plan(pfad):
    """Liest die JSON-Datei und gibt sie als dict zurück.

    Mit encoding="utf-8-sig" öffnen: Windows PowerShell setzt ein unsichtbares BOM davor.
    """
    with open(pfad, encoding="utf-8-sig") as datei:
        daten = json.load(datei)
    return daten


def finde_zerstoerungen(plan):
    """Gibt eine Liste von (adresse, art) zurück.

    art ist "ersetzen" oder "zerstören".
    Tipp: plan["resource_changes"][i]["change"]["actions"]
    """
    funde = []
    for resource_change in plan.get("resource_changes", []):
        change = resource_change["change"]["actions"]
        if "delete" in change:
            if "create" in change:
                art = "ersetzen"
            else:
                art = "zerstören"
            funde.append((resource_change["address"], art))
    return funde


def main(argumente):
    """Gibt 0 zurück, wenn der Plan harmlos ist, 1 bei Zerstörung, 2 bei Bedienfehler.

    Bedienfehler ist auch: kaputtes JSON oder JSON ohne "planned_values" (kein Plan).
    """
    
    exceptions = []
    if "--erlaube" in argumente:
        index = argumente.index("--erlaube")
        exceptions = argumente[index + 1:]
            
    try:
        plaene = lade_plan(argumente[0])
    except (OSError, ValueError) as fehler:
        print(f"Nicht lesbar: {fehler}")
        return 2
    if "planned_values" not in plaene:
        print("Das ist kein Plan")
        return 2        
    zerstoerungen = finde_zerstoerungen(plaene)
    
    rest = []   
    for address, art in zerstoerungen:
        print(f"{address}: {art}")
        if address not in exceptions:
            rest.append(address)
    if rest:
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
