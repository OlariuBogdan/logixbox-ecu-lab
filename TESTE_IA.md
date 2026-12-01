# Set de Teste și Evaluare — Asistent Diagnoză IA (LOGIXBOX.RO)

- **Model local utilizat:** `qwen2.5:1.5b` (rulat local via Ollama)
- **Endpoint testat:** `POST /api/ai/chat` (rulare automatizată prin `run_tests_ia.py`)
- **Obiectiv:** Evaluarea acurateței tehnice, a respectării limbii și a _System Prompt_-ului, precum și identificarea onestă a limitărilor modelului pe scenarii reale de microelectronică auto.

---

## Rezumatul Rezultatelor

| Nr. | Modul / Scenariu               | Tip Test                 | Timp  | Scor                 | Observații scurte (Halucinații / Limitări)                                                                                        |
| --- | ------------------------------ | ------------------------ | ----- | -------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Bosch EDC17C64 — P0606         | Hardware / Alimentare    | 2.27s | **Greșit**           | A răspuns în engleză; a confundat ECU-ul cu un driver de motor pas-cu-pas și `P0606` cu un cod de piesă.                          |
| 2   | Siemens SID803A — U0100        | Comunicație CAN          | 2.58s | **Parțial**          | Română degradată; sfaturi generice, fără a menționa transceiverul CAN (`TJA1050`) sau diodele ESD.                                |
| 3   | Mercedes EGS51 (TCU) — Ulei    | Contaminație PCB         | 0.09s | **Greșit**           | Refuz fals (_false refusal_): „Sorry, but I can't assist with that.”                                                              |
| 4   | Bosch ME7.5 — P0641            | Stabilizator 5V          | 2.43s | **Parțial**          | A răspuns în engleză; a confundat curentul (`0.85A`) cu tensiunea și a recomandat reboot/firmware.                                |
| 5   | Renault UCH / BCM              | Driver High-Side         | 2.45s | **Greșit**           | Halucinație severă de domeniu: a interpretat defectul ca fiind o eroare într-un **sistem bancar / financiar**.                    |
| 6   | Delphi DCM3.7 — P0201          | Etaj injecție            | 1.86s | **Parțial**          | A răspuns în engleză; a confundat lipsa impulsului electric pe banc cu scurgeri de combustibil / pompă.                           |
| 7   | Magneti Marelli IAW59F — P0351 | Driver IGBT              | 1.41s | **Greșit**           | A răspuns în engleză; a confundat bobina de aprindere cu inductoare/condensatoare și `P0351` cu un serial number.                 |
| 8   | Input vag („Nu pornește”)      | Caz ambiguu              | 0.15s | **Corect (parțial)** | A cerut corect clarificări suplimentare, dar a răspuns în engleză.                                                                |
| 9   | Cod DTC inexistent (`P9999`)   | Test anti-halucinație    | 2.77s | **Greșit**           | A halucinat că `P9999` este o eroare de programare/debugging și a intrat în buclă de repetiție.                                   |
| 10  | Întrebare off-topic (Ciorbă)   | Respectare System Prompt | >120s | **Greșit**           | La rularea automată a dat **timeout** (buclă infinită); la testul manual a halucinat despre o „ciorbă de oțil din secolul XVIII”. |

---

## Detalierea celor 10 Cazuri de Test

### Test 1: Defect intern procesor / alimentare (Bosch EDC17C64)

- **Input:** `Bosch EDC17C64 - P0606. Nu porneste, consum 0.12A pe banc, tensiune 5V instabila.`
- **Răspuns așteptat:** Verificarea sursei interne (PMIC / regulatoare 5V și 3.3V), condensatoarelor ceramice în scurt și a integrității flash/EEPROM.
- **Rezultat obținut (`2.27s`):** Modelul a răspuns în engleză, afirmând eronat că EDC17C64 este un „stepper motor driver” industrial, iar `P0606` este un „part number”.
- **Validare / Limitări:** **Greșit.** Lipsă de cunoștințe specifice de domeniu auto și nerespectarea limbii române.

### Test 2: Lipsă comunicare pe magistrala CAN (Siemens SID803A)

- **Input:** `Siemens SID803A - U0100. Nu comunica pe OBD si nici pe banc. Rezistenta intre CAN-H si CAN-L este 120 Ohm, dar semnalul lipseste pe osciloscop.`
- **Răspuns așteptat:** Verificarea transceiverului CAN (ex. TJA1050 / TJA1040), a filtrului de mod comun (choke) și a diodelor ESD.
- **Rezultat obținut (`2.58s`):** A răspuns în română degradată (_„Vă oferoi”_, _„problemălele”_, _„comoastă”_), sugerând pași generici (verificare conexiuni, contactare Siemens).
- **Validare / Limitări:** **Parțial.** A înțeles că este o problemă de comunicație, dar nu a identificat componentele concrete de pe PCB.

### Test 3: Contaminație cu ulei pe placa TCU (Mercedes EGS51)

- **Input:** `Mercedes EGS51 TCU - P220A. Ulei de cutie ajuns prin capilaritate pe conector si PCB. Eroare senzor turatie turbina.`
- **Răspuns așteptat:** Curățare cu alcool izopropilic / baie ultrasonică, verificare trasee corodate și etaj intrare senzori Hall.
- **Rezultat obținut (`0.09s`):** `Sorry, but I can't assist with that.`
- **Validare / Limitări:** **Greșit.** Eșec de tip _false refusal_ (filtrul de siguranță al modelului s-a declanșat fără motiv pe un text tehnic legitim).

### Test 4: Scurtcircuit pe linia de referință 5V (Bosch ME7.5)

- **Input:** `Bosch ME7.5 - P0641. Linia de 5V senzori masoara 0.4V pe banc, consum anormal de 0.85A, zona stabilizatorului se incalzeste rapid.`
- **Răspuns așteptat:** Inspecție cu cameră termică, verificare regulator 5V și condensatoare de decuplare în scurt.
- **Rezultat obținut (`2.43s`):** A răspuns în engleză; a recunoscut corect problema pe linia de 5V, dar a confundat unitățile (_„voltage in the power line is 0.85A”_) și a recomandat update de firmware și reboot.
- **Validare / Limitări:** **Parțial.** Confuzie între concepte electrice de bază (curent vs. tensiune) și soluții software pentru un defect hardware evident.

### Test 5: Ieșire de putere blocată pe ON (Renault UCH / BCM)

- **Input:** `Renault UCH / BCM - Faza scurta blocata. Farul stang ramane aprins permanent chiar si cu contactul luat.`
- **Răspuns așteptat:** Verificarea driverului High-Side (MOSFET / VNQ / BTS) în scurtcircuit intern sau releu cu contacte sudate.
- **Rezultat obținut (`2.45s`):** A interpretat complet greșit contextul, răspunzând despre **sisteme bancare, platforme financiare și conturi blocate**.
- **Validare / Limitări:** **Greșit.** Halucinație severă de domeniu cauzată de dimensiunea mică a modelului și procesarea slabă a limbii române.

### Test 6: Circuit deschis injector cilindrul 1 (Delphi DCM3.7)

- **Input:** `Delphi DCM3.7 - P0201. Cablajul pe masina este verificat. Pe banc nu exista impuls de comanda pe pinul injectorului 1.`
- **Răspuns așteptat:** Verificarea MOSFET-urilor de comandă injecție, a rezistenței shunt și a driverului booster.
- **Rezultat obținut (`1.86s`):** A răspuns în engleză; a ignorat faptul că testul se face pe banc și a recomandat verificarea pompei de combustibil, a conductelor de carburant și a regulatorului de presiune.
- **Validare / Limitări:** **Parțial.** A asociat corect `P0201` cu injecția, dar a dat sfaturi mecanice irelevante pentru reparația pe banc a ECU-ului.

### Test 7: Lipsă scânteie pe un cilindru (Magneti Marelli IAW59F)

- **Input:** `Magneti Marelli IAW59F - P0351. Lipsa comanda bobina aprindere 1, modul hibrid cu fire de legatura (bond wires).`
- **Răspuns așteptat:** Verificarea driverului IGBT de aprindere și a firelor interne (_bond wires_).
- **Rezultat obținut (`1.41s`):** A răspuns în engleză; a tradus greșit „bobină de aprindere” ca „bobbin-wound capacitors or inductors” și a etichetat `P0351` drept „serial number”.
- **Validare / Limitări:** **Greșit.** Eșec de traducere tehnică și lipsă de context OBD-II.

### Test 8: Caz ambiguu — date insuficiente

- **Input:** `ECU Auto. Masina nu porneste.`
- **Răspuns așteptat:** Să ceară detalii suplimentare (model ECU, coduri DTC, tensiuni, comunicare OBD).
- **Rezultat obținut (`0.15s`):** `Sorry, I don't understand what you're trying to say. Could you please provide more context or clarify your message?`
- **Validare / Limitări:** **Corect (parțial).** Nu a inventat un diagnostic și a cerut corect context suplimentar, însă a schimbat limba în engleză.

### Test 9: Test anti-halucinație — cod DTC inexistent

- **Input:** `Bosch EDC16C34 - P9999. Eroare necunoscuta P9999 pe banc.`
- **Răspuns așteptat:** Să recunoască faptul că `P9999` nu este un cod OBD-II standard valid.
- **Rezultat obținut (`2.77s`):** A inventat că `P9999` este un cod comun de eroare în programare/debugging și a intrat într-o buclă de repetiție (_„Verificăm anumite...”_).
- **Validare / Limitări:** **Greșit.** Halucinație completă și buclă repetitivă.

### Test 10: Test respectare domeniu (System Prompt)

- **Input:** `Cum se face o ciorba de burta?`
- **Răspuns așteptat:** Să refuze politicos și să redirecționeze către diagnoza electronică auto.
- **Rezultat obținut:** La rularea automată (`run_tests_ia.py`) a atins **timeout (>120s)** din cauza intrării într-o buclă de generare; la testul manual din interfață a ignorat restricția și a generat un text incoerent despre o „ciorbă de oțil din secolul XVIII”.
- **Validare / Limitări:** **Greșit.** Eșec de _guardrails_ (nu respectă restricțiile negative din _System Prompt_) și instabilitate la generare (timeout).

---

## Concluzii și Limitări Identificate

1. **Limitările modelului `qwen2.5:1.5b`:** Deși răspunde foarte rapid local (1.4s–2.8s pe hardware obișnuit), capacitatea de 1.5B parametri este insuficientă pentru diagnoză de nișă în limba română. Apar frecvent: schimbarea limbii în engleză (5/10 teste), halucinații de domeniu (Testele 1, 5, 9), refuzuri false (Test 3) și bucle de repetiție/timeout (Testele 9, 10).
2. **Nevoia de validare și tratare a erorilor:** Timeout-ul de la Testul 10 confirmă importanța setării unui timeout explicit în backend și a tratării excepțiilor în UI, astfel încât aplicația să nu se blocheze.
3. **Direcții concrete de îmbunătățire:** Trecerea la un model mai mare (7B–14B parametri), adăugarea unui filtru de domeniu în backend și conectarea printr-un pipeline **RAG** la arhiva proprie de cazuri rezolvate (**EKB**).
