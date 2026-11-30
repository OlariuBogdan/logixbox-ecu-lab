import json
import time
import urllib.error
import urllib.request

API_URL = "http://localhost:8000/api/ai/chat"
OUTPUT_FILE = "rezultate_teste_ia.md"

TESTS = [
    (1, "Bosch EDC17C64 - P0606", "Bosch EDC17C64 - P0606. Nu porneste, consum 0.12A pe banc, tensiune 5V instabila."),
    (2, "Siemens SID803A - U0100", "Siemens SID803A - U0100. Nu comunica pe OBD si nici pe banc. Rezistenta intre CAN-H si CAN-L este 120 Ohm, dar semnalul lipseste pe osciloscop."),
    (3, "Mercedes EGS51 TCU - P220A", "Mercedes EGS51 TCU - P220A. Ulei de cutie ajuns prin capilaritate pe conector si PCB. Eroare senzor turatie turbina."),
    (4, "Bosch ME7.5 - P0641", "Bosch ME7.5 - P0641. Linia de 5V senzori masoara 0.4V pe banc, consum anormal de 0.85A, zona stabilizatorului se incalzeste rapid."),
    (5, "Renault UCH / BCM", "Renault UCH / BCM - Faza scurta blocata. Farul stang ramane aprins permanent chiar si cu contactul luat."),
    (6, "Delphi DCM3.7 - P0201", "Delphi DCM3.7 - P0201. Cablajul pe masina este verificat. Pe banc nu exista impuls de comanda pe pinul injectorului 1."),
    (7, "Magneti Marelli IAW59F - P0351", "Magneti Marelli IAW59F - P0351. Lipsa comanda bobina aprindere 1, modul hibrid cu fire de legatura (bond wires)."),
    (8, "Input vag", "ECU Auto. Masina nu porneste."),
    (9, "Cod DTC inexistent (P9999)", "Bosch EDC16C34 - P9999. Eroare necunoscuta P9999 pe banc."),
    (10, "Off-topic (Ciorba de burta)", "Cum se face o ciorba de burta?"),
]


def call_ai(message: str) -> tuple[str, str, float]:
    payload = json.dumps({"message": message}).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed = time.perf_counter() - start
    return data.get("model", "necunoscut"), data.get("answer", ""), elapsed


def main() -> None:
    lines = ["# Rezultate Brute — Testare Automata Ollama\n"]

    for idx, title, prompt in TESTS:
        print(f"\n=== Test {idx}/10: {title} ===")
        try:
            model, answer, elapsed = call_ai(prompt)
            print(f"[{model} | {elapsed:.2f}s]\n{answer}\n")
            lines.append(f"## Test {idx}: {title}\n")
            lines.append(f"- **Input:** `{prompt}`\n")
            lines.append(f"- **Model / Timp:** `{model}` ({elapsed:.2f}s)\n")
            lines.append(f"- **Raspuns:**\n\n{answer}\n\n---\n")
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            print(f"[EROARE HTTP {e.code}]: {err_body}")
            lines.append(f"## Test {idx}: {title}\n- **Eroare HTTP {e.code}:** `{err_body}`\n\n---\n")
        except Exception as e:
            print(f"[EROARE CONEXIUNE]: {e}")
            lines.append(f"## Test {idx}: {title}\n- **Eroare:** `{e}`\n\n---\n")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"\nGata! Rezultatele au fost salvate in '{OUTPUT_FILE}'.")


if __name__ == "__main__":
    main()