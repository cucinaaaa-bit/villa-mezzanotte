# 🎄🩸 L'ultimo brindisi a Villa Mezzanotte — *Edizione Natale di Sangue*

Cena con delitto interattiva per **8–10 giocatori** a tema **Capodanno / Natale Horror**, progettata per essere giocata con gli **smartphone** e **QR Code fisici** sparsi per casa, in modalità **100% Blind Mode (Zero Spoiler)**: anche chi organizza, stampa i QR e nasconde gli indizi **non conosce l'assassino né il complice** e può giocare insieme agli altri!

**🌐 Gioca subito online:** https://cucinaaaa-bit.github.io/villa-mezzanotte/

## 📄 Manuali PDF pronti da stampare + Busta Soluzione con Password

Nella cartella [`pdf/`](pdf/) (e anche pubblicati online su GitHub Pages) trovi tutto già impaginato in A4:

- **Manuale Ufficiale & Kit QR Code (Zero Spoiler — 8 pagine A4)**:
  - [Manuale_Villa_Mezzanotte_VILLA-3112-10.pdf](pdf/Manuale_Villa_Mezzanotte_VILLA-3112-10.pdf) (10 giocatori)
  - [Manuale_Villa_Mezzanotte_VILLA-3112-9.pdf](pdf/Manuale_Villa_Mezzanotte_VILLA-3112-9.pdf) (9 giocatori)
  - [Manuale_Villa_Mezzanotte_VILLA-3112-8.pdf](pdf/Manuale_Villa_Mezzanotte_VILLA-3112-8.pdf) (8 giocatori)
- **Dossier Soluzione Cifrato con Password (`MEZZANOTTE`)**:
  - [Soluzione_Segreta_VILLA-3112-10_PROTETTA.pdf](pdf/Soluzione_Segreta_VILLA-3112-10_PROTETTA.pdf)
  - [Soluzione_Segreta_VILLA-3112-9_PROTETTA.pdf](pdf/Soluzione_Segreta_VILLA-3112-9_PROTETTA.pdf)
  - [Soluzione_Segreta_VILLA-3112-8_PROTETTA.pdf](pdf/Soluzione_Segreta_VILLA-3112-8_PROTETTA.pdf)
  - Busta Sigillata Web (protetta da password): https://cucinaaaa-bit.github.io/villa-mezzanotte/soluzione.html

---

## ✨ Caratteristiche principali

- **🕯️ Blind Mode Deterministico**: inserendo lo stesso Codice Partita (es. `VILLA-3112-10`), ogni telefono genera localmente lo stesso identico mistero matematicamente risolvibile (1 Assassino + 1 Complice consapevole + 1 Pista Fredda + rete di alibi a finestra + dress code incrociati).
- **🎄🩸 Estetica & Audio Natale Horror**: lucine di Natale tremolanti con lampadine bruciate, neve che cade, rosso sangue & verde abete, e **Carillon Horror sintetizzato** (*Stille Nacht* leggermente stonata in Web Audio API, zero file esterni).
- **▦ Kit completo QR Code integrato (16 QR Code per 10 giocatori)**:
  - **1 QR Cartello d'Ingresso** (centro tavola)
  - **8–10 QR Segnaposto** (aprono direttamente il telefono dell'ospite sul suo personaggio + dress code)
  - **5 QR Indizi** da ritagliare e nascondere per casa (quadro elettrico, bottiglie di vino, cappotti, bicchieri, caricabatterie)
- **🔐 Prove a Doppio Fondo + Economia dei PIN**: ogni QR sblocca il 1° livello della prova; il 2° fondo decisivo richiede un **PIN a 4 cifre** le cui due metà (`XX` + `YY`) sono distribuite nei briefing segreti degli innocenti, costringendo a scambi, alleanze e ricatti.
- **🎁 Scudo Privacy & Taccuino**: il briefing segreto resta coperto finché non premi *"Scarta il pacco"* e si richiude da solo dopo 3 minuti; ogni giocatore ha anche un taccuino privato salvato in locale.
- **⚱️ Urna & Rottura del Sigillo a Mezzanotte**: votazione segreta a passaggio di telefono (Assassino + Complice + Movente) e sblocco finale con parola d'ordine `MEZZANOTTE`.

---

## 📡 Collegamento tra i telefoni

- Il mistero è calcolato su ogni telefono. Indizi trovati, timer e voti passano invece da un **Firebase Realtime Database** gratuito (piano Spark): serve quindi internet. L'indirizzo è `DB_URL` in `src/app.html`; le Regole consigliate sono in `firebase-rules.json`.
- Ogni nuova partita ha una **stanza privata** nel codice (es. `VILLA-4821-10-K7QM2R`). Chi lo digita a mano deve scriverlo tutto.
- I codici dei PDF pubblici (`VILLA-3112-…`) sono uguali per tutti, quindi restano **solo locali**: ogni telefono apre i propri indizi e si vota da un unico telefono.
- Se il telefono perde la rete, i voti restano in coda e partono da soli.
- **Dopo una prova**: scheda 🕯️ Caso → **🔄 Azzera partita**. I QR stampati restano validi.

## 🚀 Come preparare la serata (senza spoilerarti nulla!)

1. **Apri la Web App pubblicata su GitHub Pages** dal tuo computer o smartphone.
2. Nella schermata iniziale scegli il numero di invitati (**8, 9 o 10**) e premi **"🩸 Crea partita & Genera tutti i QR Code"**.
3. L'app ti porta direttamente nella scheda **▦ QR**:
   - Se la stai aprendo dal link `https://<tuo-username>.github.io/villa-mezzanotte/`, l'URL pubblico è **già rilevato in automatico**!
   - Premi **🖨️ Stampa / Salva PDF** (oppure **📦 Scarica Kit QR (.html)**).
4. **Ritaglia i talloncini** (nessuno di essi contiene spoiler!):
   - Metti il **Cartello d'Ingresso** al centro del tavolo.
   - Metti i **Segnaposto** sui piatti (se volete, comunicate prima agli ospiti il **Dress code** scritto sul loro segnaposto!).
   - Piazza i **5 QR Indizi** nelle **5 stanze della casa** (uno per stanza!):
     - **1. IN SALONE (Atto I)** → *Il calice in Salone* (vicino all'albero di Natale o ai bicchieri)
     - **2. IN LAVANDERIA (Atto II)** → *Il quadro in Lavanderia* (sulla lavatrice o vicino agli interruttori)
     - **3. IN CUCINA (Atto II)** → *Il telefono in Cucina* (vicino ai fornelli, al frigo o a una presa)
     - **4. IN BAGNO (Atto II)** → *La fiala in Bagno* (vicino allo specchio o al lavandino)
     - **5. SUL TERRAZZO (Atto III)** → *Il biglietto sul Terrazzo* (sotto un posacenere, un vaso o una sedia)

---

## 🛠️ Sviluppo locale & Script inclusi

Il progetto è auto-contenuto e non richiede `npm` o dipendenze esterne:

- `src/engine.js` — Generatore deterministico del caso e verificatore formale di risolvibilità (`VM.verify`).
- `src/app.html` — Interfaccia mobile-first Natale Horror, scanner QR, carillon Web Audio e layout di stampa `@media print`.
- `src/qrcode.js` — Libreria QR SVG offline.
- `src/jsQR.js` — Lettore QR di riserva per iPhone ([jsQR](https://github.com/cozmo/jsQR) 1.4.0, licenza Apache 2.0).
- `build.py` — Assembla tutto in un singolo file autonomo `index.html` e `docs/index.html`.
- `generate_qr_kit.py` — Genera da riga di comando il foglio QR stampabile + tutti i file `.svg` singoli:

```bash
python3 build.py
python3 generate_qr_kit.py --code VILLA-3112-10 --url "https://TUO-USERNAME.github.io/villa-mezzanotte/"
```
