# Quoridor 🎲

Un clone completo di **Quoridor** per 2 giocatori, realizzato in Python con pygame.

## Requisiti

- Python 3.11+
- pygame ≥ 2.5.0

## Installazione ed Esecuzione

```bash
# 1. Crea un ambiente virtuale (consigliato)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 2. Installa le dipendenze
pip install -r requirements.txt

# 3. Avvia il gioco
python -m quoridor.main
```

## Controlli

| Tasto / Azione   | Effetto                                    |
|-------------------|--------------------------------------------|
| **Click pedina**  | Seleziona la pedina del giocatore corrente |
| **Click casella** | Muovi sulla casella evidenziata            |
| **W**             | Attiva/disattiva modalità muro             |
| **R**             | Ruota orientamento muro (H ↔ V)           |
| **ESC**           | Annulla selezione / esci da modalità muro  |
| **N**             | Nuova partita                              |

## Regole

- Scacchiera 9×9, 2 giocatori, 10 muri ciascuno.
- Ogni turno: muovi la pedina **oppure** piazza un muro.
- I muri non possono bloccare completamente il percorso di un giocatore.
- Vince chi raggiunge per primo la riga opposta.

## Build Eseguibile (PyInstaller)

```bash
# Installa PyInstaller
pip install pyinstaller

# Crea l'eseguibile
pyinstaller --onefile --windowed --name Quoridor quoridor/main.py

# L'eseguibile si trova in: dist/Quoridor.exe
```
