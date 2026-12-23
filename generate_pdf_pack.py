#!/usr/bin/env python3
"""
Genera:
1) Manuale_e_Kit_QR_Villa_Mezzanotte_<CODE>.pdf — Manuale completo Zero Spoiler (Intro, Come avviare, Come si gioca, Regole, Scaletta 3 Atti, Riepilogo Codici + Tutti i QR Code da ritagliare + QR Busta Sigillata).
2) Soluzione_Segreta_<CODE>_PROTETTA.pdf — PDF cifrato con password AES (password: MEZZANOTTE) con l'intero dossier della soluzione, i PIN completi e la matrice oraria.
3) docs/soluzione.html — Pagina web "Busta Sigillata" protetta da password (MEZZANOTTE) raggiungibile dal QR Code stampato sull'ultima pagina del manuale!
"""
import argparse, json, pathlib, shutil, subprocess

ROOT = pathlib.Path(__file__).resolve().parent
HTML2PDF = ROOT / 'src' / 'html2pdf'


def extract_game_bundle(code: str, base_url: str, include_secret: bool = False):
    js = f"""
    var VM = this.VM;
    var parsed = VM.parseCode({json.dumps(code)});
    var g = VM.generate({json.dumps(code)});
    var full = g.code + (parsed.room ? '-' + parsed.room : ''); // codice completo con la stanza live
    function mkQr(txt) {{ var q = qrcode(0, 'M'); q.addData(txt); q.make(); return q.createSvgTag({{cellSize:4, margin:2, scalable:true}}); }}
    var b = {json.dumps(base_url)};
    var solUrl = b + 'soluzione.html#g=' + full;
    var pub = {{
      code: full,
      live: !!parsed.room,
      n: g.n,
      appUrl: b,
      appQr: mkQr(b),
      entryUrl: b + '#g=' + full,
      entryQr: mkQr(b + '#g=' + full),
      solUrl: solUrl,
      solQr: mkQr(solUrl),
      roles: g.act.map(function(i, idx) {{
        var c = VM.CHARS[i];
        var u = b + '#g=' + full + '&r=' + i;
        return {{ idx: idx + 1, id: i, name: c.name, role: c.role, goal: c.goal, look: VM.look(g, i), url: u, svg: mkQr(u) }};
      }}),
      clues: VM.CLUES.map(function(c) {{
        var pubCode = g.codes[c.k];
        var u = b + '#g=' + full + '&k=' + pubCode;
        return {{ key: c.k, act: c.act, title: c.title, code: pubCode, hide: c.hide, url: u, svg: mkQr(u) }};
      }})
    }};
    if ({'true' if include_secret else 'false'}) {{
      var sol = VM.solution(g);
      pub.secret = {{
        lines: sol.lines,
        murderer: VM.CHARS[sol.M].name,
        accomplice: VM.CHARS[sol.A].name,
        framed: VM.CHARS[sol.F].name,
        motive: VM.MOT[sol.motive].label,
        cluesFull: VM.CLUES.map(function(c) {{
          var t = VM.clueText(g, c.k);
          var holders = [];
          g.act.forEach(function(i) {{
            g.pinHolders[i].forEach(function(h) {{
              if (h.k === c.k) holders.push(VM.CHARS[i].name + ' (' + (h.half === 0 ? 'prime 2: ' : 'ultime 2: ') + h.digits + ')');
            }});
          }});
          return {{ title: c.title, act: c.act, code: g.codes[c.k], pin: g.pins[c.k], holders: holders, l1: t.l1, l2: t.l2 }};
        }}),
        timeline: g.act.map(function(i) {{
          var tag = (i === g.M) ? 'ASSASSINO' : (i === g.A ? 'COMPLICE' : (i === g.F ? 'INCASTRATO (Pista Fredda)' : (i === g.W ? 'TESTIMONE CORRIDOIO' : 'Innocente')));
          return {{
            name: VM.CHARS[i].name,
            tag: tag,
            look: VM.look(g, i),
            motive: VM.MOT[g.mot[i]].label,
            p1: VM.LOC[g.pos1[i]].n,
            p2: VM.LOC[g.pos2[i]].n,
            dirtTarget: VM.CHARS[g.dirtOn[i]].name,
            bonusTitle: g.bonus[i].title
          }};
        }})
      }};
    }}
    """
    # Node se presente, altrimenti il JavaScript di macOS (osascript): lo stesso codice gira su entrambi
    libs = "\n".join((ROOT / 'src' / f).read_text(encoding='utf-8') for f in ('qrcode.js', 'engine.js'))
    if shutil.which('node'):
        src = "(function(){" + libs + js + "process.stdout.write(JSON.stringify(pub));}).call(globalThis);"
        res = subprocess.run(['node', '-'], input=src, capture_output=True, text=True, check=True)
    else:
        src = libs + js + "JSON.stringify(pub);"
        res = subprocess.run(['osascript', '-l', 'JavaScript', '-'], input=src, capture_output=True, text=True, check=True)
    return json.loads(res.stdout.strip())


COMMON_CSS = """
@page { size: A4; margin: 10mm; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
body { font-family: 'Georgia', 'Times New Roman', serif; color: #1b1111; background: #fff; margin: 0; font-size: 9.7pt; line-height: 1.38; }
h1, h2, h3, h4 { font-family: 'Georgia', serif; color: #5e070b; margin: 0.25em 0 0.2em; }
.page-break { page-break-before: always; break-before: page; }
.avoid-break { page-break-inside: avoid; break-inside: avoid; }

/* Cover */
.cover {
  background: radial-gradient(ellipse at top, #3b0d11 0%, #120607 70%);
  color: #f5ede3;
  border: 4px double #d4af5a;
  border-radius: 14px;
  padding: 28px 26px;
  text-align: center;
  position: relative;
}
.lights { letter-spacing: 8px; font-size: 14pt; margin-bottom: 8px; }
.cover-kicker { color: #d4af5a; text-transform: uppercase; letter-spacing: 3px; font-size: 9pt; font-family: system-ui, sans-serif; font-weight: 700; }
.cover h1 { color: #e0242f; font-size: 27pt; line-height: 1.08; margin: 10px 0 4px; text-shadow: 0 2px 10px #000; }
.cover-sub { color: #d4af5a; font-style: italic; font-size: 13pt; margin-bottom: 16px; }
.intro-box {
  background: rgba(15, 7, 8, 0.82);
  border: 1px solid #6b2025;
  border-left: 4px solid #c91c26;
  border-radius: 10px;
  padding: 14px 16px;
  text-align: left;
  color: #f3eae0;
  margin: 14px 0;
  font-size: 10.5pt;
}
.intro-box b { color: #ffd479; }
.meta-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin-top: 14px;
  font-family: system-ui, sans-serif;
}
.meta-pill {
  background: #1b0c0e;
  border: 1px solid #5a3820;
  border-radius: 8px;
  padding: 8px 6px;
}
.meta-pill .lbl { font-size: 7.5pt; color: #b8a598; text-transform: uppercase; letter-spacing: 1px; }
.meta-pill .val { font-size: 10.5pt; color: #ffd479; font-weight: 700; margin-top: 2px; }

/* Sections */
.sec-head {
  background: linear-gradient(90deg, #5e070b, #143d2d);
  color: #fff;
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 12pt;
  margin: 8px 0 7px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.sec-head span.tag { font-family: system-ui, sans-serif; font-size: 7.6pt; background: #d4af5a; color: #1b0c0e; padding: 2px 8px; border-radius: 99px; font-weight: 700; }

.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.box {
  border: 1.5px solid #d5c3b8;
  border-radius: 9px;
  padding: 8px 10px;
  background: #fcfaf8;
  margin-bottom: 8px;
}
.box.blood { border-color: #8b1a20; background: #fff7f7; }
.box.pine { border-color: #1b5e45; background: #f4fbf8; }
.box.gold { border-color: #b38b2d; background: #fffdf5; }
.box h3 { margin-top: 0; font-size: 10.8pt; }
ul, ol { margin: 4px 0 4px 16px; padding: 0; }
li { margin: 2px 0; }

/* Tables */
table { width: 100%; border-collapse: collapse; font-size: 8.6pt; margin: 4px 0 6px; font-family: system-ui, -apple-system, sans-serif; }
th { background: #5e070b; color: #fff; text-align: left; padding: 4.5px 6px; font-weight: 700; }
td { border-bottom: 1px solid #dfd3cb; padding: 4px 6px; vertical-align: top; }
tr:nth-child(even) td { background: #faf5f2; }
code, .mono { font-family: 'Menlo', 'Courier New', monospace; font-weight: 700; background: #f2e7e1; color: #5e070b; padding: 1px 5px; border-radius: 4px; font-size: 9.2pt; }

/* QR Cards */
.qr-grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.qr-grid-2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
.qr-card {
  background: #fff;
  border: 2.5px double #6d0b12;
  border-radius: 10px;
  padding: 9px 8px;
  text-align: center;
  page-break-inside: avoid;
  break-inside: avoid;
}
.qr-card svg { width: 100%; max-width: 142px; height: auto; display: block; margin: 2px auto; }
.qr-card.big svg { max-width: 185px; }
.qr-card h4 { font-size: 10.5pt; margin: 3px 0 1px; color: #5e070b; }
.qr-card .k { font-family: 'Menlo', monospace; font-weight: 700; font-size: 9.5pt; color: #111; letter-spacing: 0.8px; }
.qr-card .s { font-family: system-ui, sans-serif; font-size: 7.7pt; color: #333; line-height: 1.25; margin-top: 2px; }
.qr-card .cut { font-family: system-ui, sans-serif; font-size: 6.8pt; color: #7a1c1c; border-top: 1px dashed #c49a9a; margin-top: 5px; padding-top: 3px; text-transform: uppercase; letter-spacing: 0.4px; }
.badge { display: inline-block; background: #5e070b; color: #fff; font-family: system-ui, sans-serif; font-size: 6.8pt; padding: 1.5px 7px; border-radius: 99px; font-weight: 700; letter-spacing: 0.5px; }
.badge.pine { background: #144936; }
.badge.gold { background: #6b4e12; }
.footer-note { text-align: center; font-size: 8pt; color: #776860; margin-top: 8px; font-family: system-ui, sans-serif; }
"""


def build_manual_html(pub: dict) -> str:
    live = pub['live']
    vote_t = "Ognuno apre la scheda <b>⚱️ Urna</b> <b>sul proprio smartphone</b> e vota in segreto; poi si rompe il sigillo!" if live else "Su <b>un solo smartphone</b> si apre la scheda <b>⚱️ Urna</b>, lo si passa di mano per il voto segreto, e si rompe il sigillo!"
    vote_r = "dal proprio telefono" if live else "su un unico telefono"
    vote_q = "si vota <b>ciascuno dal proprio telefono</b>" if live else "si vota tutti su <b>un solo telefono</b>"
    net_t = "Tenete attivi i dati o il Wi-Fi per tutta la serata: indizi trovati, timer e voti arrivano in diretta su tutti i telefoni." if live else "Assicurati che tutti abbiano connessione dati o il Wi-Fi di casa attivo per aprire la pagina iniziale (una volta caricata funziona tutta in locale sul telefono!)."
    clue_t = "della prova <b>su tutti i telefoni</b>" if live else "della prova (visibile a chi lo scansiona o digita il codice)"
    test_t = "<li><b>Hai fatto una prova?</b> Nella scheda <b>🕯️ Caso</b> premi <b>🔄 Azzera partita</b> prima di cominciare davvero.</li>" if live else ""
    roman = ['I', 'II', 'III']
    clues_rows = "".join(
        f"<tr><td><b>Atto {roman[c['act']-1]}</b></td><td><b>{c['title']}</b></td>"
        f"<td><code>{c['code']}</code></td><td>📍 {c['hide']}</td></tr>"
        for c in pub['clues']
    )
    roles_rows = "".join(
        f"<tr><td><b>#{r['idx']}</b></td><td><b>{r['name']}</b></td><td>{r['role']}</td><td>{r['look']}</td></tr>"
        for r in pub['roles']
    )
    def render_role_card(r):
        return f"""<div class="qr-card">
          <span class="badge pine">SEGNAPOSTO #{r['idx']}</span>
          {r['svg']}
          <h4>{r['name']}</h4>
          <div class="s">{r['role']}</div>
          <div class="s"><b>Dress code:</b> {r['look']}</div>
          <div class="cut">✂ Piega e metti sul piatto</div>
        </div>"""
    roles_page1 = "".join(render_role_card(r) for r in pub['roles'][:6])
    roles_rest = pub['roles'][6:]
    roles_page2_block = ""
    if roles_rest:
        roles_page2 = "".join(render_role_card(r) for r in roles_rest)
        roles_page2_block = f"""
        <div class="page-break"></div>
        <div class="sec-head"><span>6B. Kit Ritaglio — Segnaposto degli Invitati (7–{pub['n']})</span><span class="tag">UNO PER PIATTO ✂</span></div>
        <div class="qr-grid-3">{roles_page2}</div>
        """
    clues_cards = "".join(
        f"""<div class="qr-card">
          <span class="badge">INDIZIO · ATTO {roman[c['act']-1]}</span>
          {c['svg']}
          <h4>{c['title']}</h4>
          <div class="k">{c['code']}</div>
          <div class="s">📍 {c['hide']}</div>
          <div class="cut">✂ Ritaglia e nascondi prima della cena</div>
        </div>"""
        for c in pub['clues']
    )

    offline_card = "" if live else f"""<div class="qr-card big" style="display:flex;flex-direction:column;justify-content:center;padding:16px">
      <span class="badge gold" style="align-self:center">OPZIONE B · PDF CIFRATO OFFLINE</span>
      <div style="font-size:34pt;margin:12px 0">📄🔐</div>
      <h4>Soluzione_Segreta_{pub['code']}_PROTETTA.pdf</h4>
      <div class="s" style="margin-top:6px">
        File PDF separato con <b>cifratura nativa macOS/Adobe</b>.<br><br>
        Non può essere aperto né visualizzato in anteprima senza digitare la password:
      </div>
      <div class="k" style="margin-top:10px;font-size:12pt;background:#f5e6e8;padding:6px;border-radius:6px">MEZZANOTTE</div>
    </div>"""

    return f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<title>Manuale & Kit Gioco — Villa Mezzanotte ({pub['code']})</title>
<style>{COMMON_CSS}</style>
</head><body>

<!-- ==================== PAGINA 1: COPERTINA & INTRO ==================== -->
<div class="cover avoid-break">
  <div class="lights">🔴 🟢 ⚫ 🔴 🟡 🟢 ⚫ 🔴 🟡 🟢</div>
  <div class="cover-kicker">Cena con Delitto Interattiva · Capodanno in Villa</div>
  <h1>L'ULTIMO BRINDISI<br>A VILLA MEZZANOTTE</h1>
  <div class="cover-sub">🎄 Edizione Natale di Sangue · Manuale Ufficiale & Kit QR Code (Zero Spoiler) 🩸</div>

  <div class="intro-box">
    <b>📖 INTRODUZIONE DA LEGGERE AD ALTA VOCE AGLI OSPITI (ALL'APERITIVO):</b><br><br>
    «È la notte del <b>31 dicembre</b>. Una bufera di neve ha isolato <b>Villa Mezzanotte</b>: i passi sono chiusi, le linee telefoniche sono cadute e in salone l'enorme albero di Natale è ancora acceso, carico di palline di vetro rosso che alla luce del camino sembrano gocce di sangue.<br><br>
    Il padrone di casa, <b>Lorenzo Conti</b> — ex enologo, PR potentissimo e collezionista dei segreti più sporchi di ciascuno di voi — vi ha convocati tutti qui per <i>"l'ultimo brindisi dell'anno"</i>. Una vecchia leggenda della valle racconta che chiunque muoia nella villa prima dell'Epifania resti intrappolato a fissare i vivi tra i rami dell'albero.<br><br>
    Alle <b>23:14</b> qualcuno stacca il quadro elettrico in <b>Lavanderia</b> e la casa sprofonda nel buio assoluto per due minuti, mentre nell'oscurità continua a suonare solo il vecchio carillon a molla dell'albero sulle note stonate di <i>Stille Nacht</i>. Quando alle <b>23:16</b> torna la luce, Lorenzo è riverso sul divano del <b>Salone</b>, con il calice ancora stretto in mano e le labbra livide.<br><br>
    Per tutta la sera vi siete mossi tra <b>Salone, Cucina, Bagno, Terrazzo e Lavanderia</b> — ed è proprio in queste cinque stanze che sono rimaste le prove. Tutti pensano che il veleno sia stato versato durante il blackout. <b>Sbagliano.</b> Tra voi a questa tavola siedono <b>un Assassino</b> e <b>un Complice consapevole</b>. Avete tempo fino a mezzanotte per smascherarli… prima del brindisi.»
  </div>

  <div class="meta-strip">
    <div class="meta-pill"><div class="lbl">Codice Partita</div><div class="val">{pub['code']}</div></div>
    <div class="meta-pill"><div class="lbl">Giocatori</div><div class="val">{pub['n']} Invitati</div></div>
    <div class="meta-pill"><div class="lbl">Durata</div><div class="val">90–120 min (3 Atti)</div></div>
    <div class="meta-pill"><div class="lbl">Modalità Master</div><div class="val">100% Cieca</div></div>
  </div>
</div>

<div class="box gold avoid-break" style="margin-top:10px">
  <h3>🛡️ Garanzia "Blind Mode" (Zero Spoiler per chi organizza!)</h3>
  Questo manuale <b>NON contiene la soluzione in chiaro</b>: puoi leggerlo tutto, stampare le pagine dei QR Code, ritagliare i talloncini e nasconderli per casa <b>senza rovinarti il gioco</b>. L'assassino, il complice, i PIN e la pista fredda sono calcolati matematicamente dal codice <code>{pub['code']}</code> sui telefoni dei giocatori. La soluzione è chiusa in una <b>Busta Sigillata con Password</b> ({'pagina 8' if live else 'ultima pagina + PDF separato cifrato'}).
</div>

<!-- ==================== PAGINA 2: COME AVVIARE IL GIOCO ==================== -->
<div class="page-break"></div>
<div class="sec-head"><span>1. Come preparare e avviare la serata</span><span class="tag">CHECKLIST ORGANIZZATORE</span></div>

<div class="two-col">
  <div class="box pine avoid-break">
    <h3>🎄 Prima che arrivino gli ospiti (15 minuti)</h3>
    <ol>
      <li><b>Stampa le pagine dei QR Code</b> che trovi in fondo a questo PDF (Cartello d'Ingresso, i {pub['n']} Segnaposto e i 5 Indizi).</li>
      <li><b>Ritaglia i {pub['n']} Segnaposto</b> e appoggiane uno su ogni piatto (compreso il tuo!). <i>Opzionale scenografico:</i> qualche giorno prima manda a ciascun amico il suo nome personaggio e il relativo <b>Dress code</b> dalla tabella qui sotto!</li>
      <li><b>Piazza i 5 QR Indizi nelle tue 5 stanze</b> (uno per stanza, senza scansionarli adesso!):
        <ul>
          <li><b>1. IN SALONE (Atto I):</b> <i>Il calice</i> → vicino all'albero di Natale o ai bicchieri.</li>
          <li><b>2. IN LAVANDERIA (Atto II):</b> <i>Il quadro</i> → sulla lavatrice o vicino agli interruttori.</li>
          <li><b>3. IN CUCINA (Atto II):</b> <i>Il telefono</i> → vicino ai fornelli, al frigo o a una presa.</li>
          <li><b>4. IN BAGNO (Atto II):</b> <i>La fiala</i> → vicino allo specchio o al lavandino.</li>
          <li><b>5. SUL TERRAZZO (Atto III):</b> <i>Il biglietto</i> → sotto un posacenere, un vaso o una sedia.</li>
        </ul>
      </li>
      <li><b>Audio d'atmosfera:</b> collega uno smartphone a una cassa Bluetooth, apri la web app e premi in alto <b>🔔 Carillon Horror</b>.</li>
      {test_t}
    </ol>
  </div>

  <div class="box blood avoid-break">
    <h3>📱 Come entrano in partita i giocatori</h3>
    <ol>
      <li>{net_t}</li>
      <li>Ogni ospite siede al proprio posto e <b>inquadra con la fotocamera del telefono il QR Code del proprio Segnaposto</b>.</li>
      <li>Lo smartphone aprirà automaticamente la Web App già sincronizzata sulla partita <code>{pub['code']}</code> e già impostata sul suo personaggio!</li>
      <li><i>Alternativa manuale (se un telefono non legge i QR):</i> basta aprire nel browser <b>{pub['appUrl']}</b>, scrivere il codice <code>{pub['code']}</code> e toccare il nome del proprio personaggio.</li>
      <li>Ogni giocatore va nella scheda <b>🎭 Ruolo</b> e, tenendo lo schermo coperto dagli sguardi dei vicini, tocca <b>«Scarta il pacco»</b> per leggere il proprio briefing segreto.</li>
    </ol>
  </div>
</div>

<div class="sec-head"><span>2. Come si gioca & Scaletta dei 3 Atti</span><span class="tag">FLUSSO DELLA CENA</span></div>

<div class="box avoid-break">
  <p style="margin:0 0 6px">La serata segue le portate della cena di Capodanno. Nella scheda <b>🕯️ Caso</b> dell'app trovate il <b>Timer integrato</b> per scandire i tre atti senza fretta:</p>
  <table>
    <thead><tr><th style="width:22%">Atto & Portata</th><th style="width:12%">Durata</th><th>Cosa succede a tavola</th></tr></thead>
    <tbody>
      <tr>
        <td><b>ATTO I</b><br>Aperitivo / Antipasti</td>
        <td><b>~25 min</b></td>
        <td>Lettura dell'introduzione in copertina. Ognuno scansiona il proprio QR Segnaposto sul piatto e legge il briefing segreto (scheda <b>🎭 Ruolo</b>). Si scansiona il 1° QR Indizio in <b>SALONE</b> (<b>Il calice</b>). Primo giro a tavola: ognuno ricostruisce dove era tra Salone, Cucina, Bagno, Terrazzo e Lavanderia alle <b>22:40–22:50</b> e alle <b>23:10–23:16</b>.</td>
      </tr>
      <tr>
        <td><b>ATTO II</b><br>Primi & Secondi</td>
        <td><b>~35 min</b></td>
        <td>Gli ospiti si alzano a cercare e scansionare i 3 QR dell'Atto II: in <b>LAVANDERIA</b> (<b>Il quadro</b>), in <b>CUCINA</b> (<b>Il telefono</b>) e in <b>BAGNO</b> (<b>La fiala</b>). Trattative private, ricatti e alleanze per unire le <b>metà dei PIN a 4 cifre</b> e aprire il <b>2° fondo</b> decisivo!</td>
      </tr>
      <tr>
        <td><b>ATTO III</b><br>Dolce & Pre-Mezzanotte</td>
        <td><b>~20 min</b></td>
        <td>Si esce sul <b>TERRAZZO</b> a scansionare l'ultimo QR (<b>Il biglietto</b>). Dibattito per smontare la <b>Pista Fredda</b>. Arringa finale da <b>60 secondi a testa</b>. {vote_t}</td>
      </tr>
    </tbody>
  </table>
</div>

<!-- ==================== PAGINA 3: REGOLAMENTO COMPLETO ==================== -->
<div class="page-break"></div>
<div class="sec-head"><span>3. Tutte le Regole della Villa (Edizione Esperti)</span><span class="tag">REGOLAMENTO UFFICIALE</span></div>

<div class="two-col">
  <div class="box blood avoid-break">
    <h3>🔪 Chi c'è intorno al tavolo</h3>
    <ul>
      <li><b>1 Assassino materiale:</b> ha somministrato una tossina a rilascio ritardato a Lorenzo prima del blackout e durante il buio ha manomesso la scena del crimine.</li>
      <li><b>1 Complice consapevole:</b> conosce l'assassino, ha provocato volontariamente il blackout delle 23:14 dal quadro elettrico in <b>Lavanderia</b> e ha piazzato una prova falsa sul <b>Terrazzo</b> per incastrare un innocente.</li>
      <li><b>{pub['n'] - 2} Innocenti (con scheletri nell'armadio):</b> nessuno di loro ha ucciso Lorenzo, ma <i>tutti</i> hanno un movente reale, un segreto imbarazzante e un obiettivo personale.</li>
    </ul>
  </div>

  <div class="box pine avoid-break">
    <h3>🗣️ Regola d'Oro su Bugie e Verità</h3>
    <ul>
      <li><b>Assassino e Complice</b> possono mentire su <b>tutto</b> (dove erano, chi hanno visto, movente, orari) e hanno concordato un falso alibi incrociato.</li>
      <li><b>Gli Innocenti</b> possono mentire sul proprio movente, sul proprio segreto personale e sui rapporti con Lorenzo, ma <b>NON possono mai mentire su dove si trovavano e su chi hanno visto</b> nelle due finestre orarie.</li>
      <li><b>Diritto al silenzio & Accusa Coordinata:</b> un innocente può omettere dove era, <i>a meno che due giocatori non lo incalzino insieme formalmente</i>: in quel caso è obbligato a dire la verità sulla propria posizione.</li>
    </ul>
  </div>
</div>

<div class="two-col">
  <div class="box gold avoid-break">
    <h3>🔐 Indizi a Doppio Fondo & Scambio PIN</h3>
    <ul>
      <li>Ogni QR Indizio apre sul telefono il <b>1° Livello</b> {clue_t}.</li>
      <li>Sotto ogni prova c'è un <b>2° Fondo protetto da un PIN numerico a 4 cifre</b> (es. <code>4829</code>) che contiene il dettaglio forense decisivo.</li>
      <li>Nessuno possiede un PIN intero! Nei briefing segreti degli innocenti sono nascoste le <b>metà dei PIN</b> (prime 2 cifre + ultime 2 cifre).</li>
      <li>Per aprire un 2° fondo dovete negoziare, scambiare informazioni o ricattare gli altri ospiti.</li>
      <li><b>Divieto di falsificazione:</b> puoi mostrare lo schermo del tuo telefono a un alleato in privato, ma <b>è vietato alterare il testo letterale</b> di un indizio (puoi solo omettere il 2° fondo se l'altro non l'ha sbloccato).</li>
      <li><b>👁️ Dossier Compromettente (Arma di Ricatto):</b> nel proprio briefing ogni ospite ha visto una scena scottante sul segreto di un altro giocatore. Usatela per metterlo sotto pressione o strappargli una metà di PIN!</li>
    </ul>
  </div>

  <div class="box avoid-break">
    <h3>❄️ Pista Fredda, Dress Code & Obiettivi Bonus</h3>
    <ul>
      <li><b>Attenzione alla Pista Fredda:</b> uno dei 5 indizi sembra inchiodare un colpevole "perfetto" su carta. Non fermatevi alle apparenze: incrociate l'orario della tossina a rilascio ritardato, gli alibi confermati e il secondo fondo della prova!</li>
      <li><b>Il Dress Code conta davvero:</b> nella scheda <b>🎄 Ospiti</b> (e sui segnaposto) ogni personaggio ha un <i>accessorio</i> e un <i>colore dell'abito di velluto</i>. Osservateli bene: le tracce fisiche parlano!</li>
      <li><b>Voto finale & Punteggio (Scheda ⚱️ Urna):</b> a fine serata ogni giocatore vota in segreto {vote_r}:
        <ul>
          <li><b>Assassino esatto:</b> +3 pt &nbsp;·&nbsp; <b>Complice esatto:</b> +2 pt &nbsp;·&nbsp; <b>Movente:</b> +1 pt</li>
          <li><b>🎯 Obiettivo Segreto Bonus personale:</b> <b>+2 punti</b> extra automatici se completi la missione segreta scritta nel tuo briefing!</li>
        </ul>
        I punti investigatore valgono solo per gli innocenti: i colpevoli conoscono già la verità.<br>
        <b>Vittoria di squadra:</b> gli Innocenti vincono se almeno uno tra Assassino e Complice risulta il più votato; altrimenti i colpevoli la fanno franca!
      </li>
    </ul>
  </div>
</div>

<!-- ==================== PAGINA 4: RIEPILOGO CODICI, LINK E CAST ==================== -->
<div class="page-break"></div>
<div class="sec-head" style="margin:4px 0 5px"><span>4. Scheda Riepilogativa Codici, Stanze & Cast</span><span class="tag">TUTTO QUELLO CHE SERVE</span></div>

<div class="two-col" style="gap:8px">
  <div class="box blood avoid-break" style="padding:6px 9px;margin-bottom:5px;font-size:9pt">
    <h3 style="font-size:10.2pt;margin-bottom:2px">🔑 Dati Tecnici & Codici d'Emergenza</h3>
    <ul>
      <li><b>Link Web App:</b> <span class="mono" style="font-size:8.2pt">{pub['appUrl']}</span></li>
      <li><b>Link Diretto Partita:</b><br><span class="mono" style="font-size:8.2pt">{pub['entryUrl']}</span></li>
      <li><b>Codice Partita manuale:</b> <code>{pub['code']}</code></li>
      <li><b>Parola Sigillo nell'Urna (fine partita):</b> <code>MEZZANOTTE</code></li>
      <li><b>Password Busta Soluzione (PDF / Web):</b> <code>MEZZANOTTE</code></li>
    </ul>
  </div>

  <div class="box gold avoid-break" style="padding:6px 9px;margin-bottom:5px">
    <h3 style="font-size:10.2pt;margin-bottom:2px">🔍 I 5 Indizi nelle 5 Stanze ({pub['code']})</h3>
    <table style="font-size:7.8pt;margin:2px 0">
      <thead><tr><th>Atto</th><th>Prova</th><th>Codice</th><th>Stanza & Nascondiglio</th></tr></thead>
      <tbody>{clues_rows}</tbody>
    </table>
  </div>
</div>

<div class="box avoid-break" style="margin-bottom:4px;padding:5px 8px">
  <h3 style="font-size:10.2pt;margin-bottom:2px">🎭 Cast degli Invitati ({pub['n']} Giocatori)</h3>
  <table style="font-size:7.8pt;margin:1px 0">
    <thead><tr><th style="width:5%">#</th><th style="width:20%">Personaggio</th><th style="width:33%">Ruolo / Legame con Lorenzo</th><th>Dress Code (Indizio pubblico di gioco)</th></tr></thead>
    <tbody>{roles_rows}</tbody>
  </table>
</div>

<div class="box pine avoid-break" style="padding:5px 8px;font-size:8.3pt;margin-bottom:0">
  <h3 style="font-size:9.6pt;margin-bottom:1px">🕰️ Mappa della Casa & Cronologia Pubblica Nota a Tutti</h3>
  <b>Stanze in gioco:</b> Salone · Cucina · Bagno · Terrazzo · Lavanderia &nbsp;|&nbsp;
  <b>22:30</b> Aperitivo tutti insieme in Salone &nbsp;·&nbsp;
  <b>22:40–22:50</b> Ospiti sparsi nelle 5 stanze (1ª finestra) &nbsp;·&nbsp;
  <b>23:12</b> Qualcuno entra in Lavanderia &nbsp;·&nbsp;
  <b>23:14</b> Blackout (2ª finestra: <b>23:10–23:16</b>) &nbsp;·&nbsp;
  <b>23:15</b> Lorenzo crolla in Salone &nbsp;·&nbsp;
  <b>23:16</b> Torna la luce.
</div>

<!-- ==================== PAGINA 5: CARTELLO INGRESSO + INDIZI DA RITAGLIARE ==================== -->
<div class="page-break"></div>
<div class="sec-head"><span>5. Kit Ritaglio — Cartello Centro Tavola & 5 QR Indizi</span><span class="tag">STAMPA E RITAGLIA ✂</span></div>

<div class="qr-grid-3">
  <div class="qr-card">
    <span class="badge gold">CENTRO TAVOLA / INGRESSO</span>
    {pub['entryQr']}
    <h4>Villa Mezzanotte</h4>
    <div class="k">{pub['code']}</div>
    <div class="s">Inquadra per entrare nella partita ({pub['n']} giocatori)</div>
    <div class="cut">✂ Appendi all'ingresso o a centro tavola</div>
  </div>
  {clues_cards}
</div>

<!-- ==================== PAGINA 6+: SEGNAPOSTO INVITATI ==================== -->
<div class="page-break"></div>
<div class="sec-head"><span>6A. Kit Ritaglio — Segnaposto degli Invitati (1–6)</span><span class="tag">UNO PER PIATTO ✂</span></div>
<p style="margin:0 0 8px;font-size:9pt">Ritaglia ogni scheda e posizionala sul piatto dell'ospite. Inquadrando il proprio QR Code con la fotocamera, il telefono entrerà nella partita <code>{pub['code']}</code> aprendo direttamente il personaggio assegnato!</p>
<div class="qr-grid-3">
  {roles_page1}
</div>
{roles_page2_block}

<!-- ==================== ULTIMA PAGINA: BUSTA SIGILLATA CON PASSWORD ==================== -->
<div class="page-break"></div>
<div class="sec-head"><span>7. Busta Sigillata della Soluzione (Protetta da Password)</span><span class="tag">APRIRE SOLO A MEZZANOTTE 🔒</span></div>

<div class="box blood avoid-break" style="text-align:center;padding:22px 18px">
  <div style="font-size:30pt">🩸🔒🎄</div>
  <h2 style="font-size:18pt;margin:6px 0">FERMATI! NON APRIRE PRIMA DELLA VOTAZIONE FINALE</h2>
  <p style="max-width:520px;margin:8px auto 16px">
    Per garantirti di giocare davvero al buio insieme ai tuoi amici, la soluzione completa della partita <code>{pub['code']}</code> (Assassino, Complice, Pista Fredda, tutti i PIN a 4 cifre e la spiegazione logica passo-passo) è <b>bloccata da password</b>{':' if live else ' in due formati:'}
  </p>

  <div class="{'' if live else 'qr-grid-2'}" style="max-width:{260 if live else 540}px;margin:0 auto">
    <div class="qr-card big">
      <span class="badge">{'' if live else 'OPZIONE A · '}QR BUSTA SIGILLATA WEB</span>
      {pub['solQr']}
      <h4>Dossier Soluzione Protetto</h4>
      <div class="k">Password: MEZZANOTTE</div>
      <div class="s">Inquadra a fine serata e inserisci la password per sbloccare l'intero dossier della verità</div>
    </div>

    {offline_card}
  </div>

  <p class="footer-note" style="margin-top:18px">
    💡 Durante la partita normale non avete nemmeno bisogno di questa busta: nella scheda <b>⚱️ Urna</b> dell'app, dopo che tutti hanno votato, scrivendo <code>MEZZANOTTE</code> l'app calcola già in automatico i punteggi e rivela il colpevole! Questa busta è il vostro paracadute d'emergenza per il Master.
  </p>
</div>

<!-- ==================== ULTIMA PAGINA: PROMEMORIA RAPIDO ORGANIZZATORE ==================== -->
<div class="page-break"></div>
<div class="sec-head"><span>8. Promemoria Rapido Organizzatore — Cosa dare agli ospiti & Cosa tenere</span><span class="tag">GUIDA STAMPA & USO 📋</span></div>

<div class="box gold avoid-break">
  <h3>🖨️ Hai appena stampato questo PDF: cosa fai con ciascuna pagina?</h3>
  <table>
    <thead><tr><th style="width:18%">Pagine del PDF</th><th style="width:24%">Chi può vederle?</th><th>Cosa devi farci concretamente</th></tr></thead>
    <tbody>
      <tr>
        <td><b>Pagine 1, 2 e 3</b><br><i>Intro, Flusso e Regole</i></td>
        <td><b style="color:#145a32">✅ TUTTI GLI OSPITI</b><br><i>(100% Pubbliche)</i></td>
        <td>Spillale insieme e <b>lasciale al centro del tavolo</b> per tutta la cena! Puoi anche inviare le foto delle Pagine 1–3 sul gruppo WhatsApp prima della serata così arrivano già preparati sulle regole.</td>
      </tr>
      <tr>
        <td><b>Pagina 5</b><br><i>Centro Tavola + 5 Indizi</i></td>
        <td><b style="color:#7a1c1c">✂ DA RITAGLIARE</b><br><i>(Prima della cena)</i></td>
        <td>Ritaglia i 6 riquadri prima che arrivino gli ospiti: metti il <b>Centro Tavola</b> tra i piatti e <b>nascondi i 5 QR Indizi</b> nelle 5 stanze (<i>Salone, Lavanderia, Cucina, Bagno, Terrazzo</i>) seguendo l'indicazione scritta su ogni talloncino. <b>Non scansionarli mentre li nascondi!</b></td>
      </tr>
      <tr>
        <td><b>Pagine 6 e 7</b><br><i>QR Segnaposto Ruoli</i></td>
        <td><b style="color:#145a32">✂ UNO PER PIATTO</b><br><i>(Prima della cena)</i></td>
        <td>Ritaglia tutti i Segnaposto e appoggiane <b>uno su ogni piatto</b> (compreso il tuo!). Ogni ospite scansionerà <b>solo il proprio</b> all'inizio dell'Atto I.</td>
      </tr>
      <tr>
        <td><b>Pagine 4, 8 e 9</b><br><i>Codici, Busta e Promemoria</i></td>
        <td><b style="color:#8b1a20">🔒 SOLO TU (MASTER)</b><br><i>(Tienile in un cassetto!)</i></td>
        <td>Non contengono il nome dell'assassino (quindi puoi leggerle senza spoiler!), <b>MA</b> a Pag. 4 ci sono i 5 codici scritti degli indizi e a Pag. 8 la password <code>MEZZANOTTE</code>. Piegale e <b>tienile in tasca o in un cassetto</b> come foglio di controllo/emergenza: non lasciarle sul tavolo!</td>
      </tr>
    </tbody>
  </table>
</div>

<div class="two-col">
  <div class="box pine avoid-break">
    <h3>⏱️ Quando si scansionano i QR? (In 4 mosse)</h3>
    <ol>
      <li><b>Prima che arrivino gli ospiti:</b> ritagli e piazzi tutto. <b>Zero scansioni!</b></li>
      <li><b>Inizio Cena (Atto I — Aperitivo):</b> leggi ad alta voce il riquadro di Pagina 1. Poi ognuno scansiona <b>il proprio QR Segnaposto sul piatto</b> (una volta sola!) e preme <i>«Scarta il pacco»</i>. Subito dopo fate scansionare il <b>1° QR Indizio in SALONE</b> (<i>Il calice</i>).</li>
      <li><b>Metà Cena (Atto II — Primi/Secondi):</b> dai il via alla ricerca dei <b>3 QR Indizi dell'Atto II</b> nascosti in <b>LAVANDERIA</b>, <b>CUCINA</b> e <b>BAGNO</b>. A tavola ci si scambia/ricatta per unire le metà dei <b>PIN a 4 cifre</b>!</li>
      <li><b>Dolce (Atto III — Pre-Mezzanotte):</b> si scansiona l'<b>ultimo QR sul TERRAZZO</b> (<i>Il biglietto</i>). Arringa finale da 60s a testa → {vote_q} nella scheda <b>⚱️ Urna</b> → si scrive <code>MEZZANOTTE</code> per svelare il colpevole!</li>
    </ol>
  </div>

  <div class="box blood avoid-break">
    <h3>🆘 Domande frequenti & Imprevisti a tavola</h3>
    <ul>
      <li><b>«Un telefono non riesce a leggere il QR Code!»</b><br>Nessun problema: per entrare basta aprire il link scritto a Pag. 4 e inserire il codice <code>{pub['code']}</code>; per sbloccare un indizio basta digitare nella scheda <b>🔍 Indizi</b> il codice scritto in grassetto sotto al QR (es. <code>CALICE-XX</code>).</li>
      <li><b>«Qualcuno chiude per sbaglio Safari/Chrome durante la cena!»</b><br>Riaprendo la pagina (o inquadrando il QR Centro Tavola), il telefono <b>ricorda tutto da solo</b> (personaggio, indizi già aperti e appunti del taccuino).</li>
      <li><b>«Qualcuno trova il QR del Terrazzo troppo presto!»</b><br>L'app riconosce che appartiene all'Atto III e mostra un avviso chiedendo conferma prima di aprirlo.</li>
      <li><b>«Come faccio anche io che ho organizzato a non spoilerarmi nulla?»</b><br>Ti basta non inserire la password <code>MEZZANOTTE</code> fino a dopo la votazione finale nell'Urna!</li>
    </ul>
  </div>
</div>

</body></html>"""


def build_secret_pdf_html(pub: dict) -> str:
    sec = pub['secret']
    roman = ['I', 'II', 'III']
    lines_html = "".join(f"<li>{l}</li>" for l in sec['lines'])
    clues_rows = "".join(
        f"""<tr>
          <td><b>Atto {roman[c['act']-1]}</b><br>{c['title']}</td>
          <td><code>{c['code']}</code></td>
          <td><code>{c['pin']}</code><br><span style="font-size:7.8pt;color:#555">{'<br>'.join(c['holders'])}</span></td>
          <td><b>1° Fondo:</b> {c['l1']}<br><b>2° Fondo:</b> {c['l2']}</td>
        </tr>"""
        for c in sec['cluesFull']
    )
    tl_rows = "".join(
        f"""<tr>
          <td><b>{t['name']}</b></td>
          <td><b>{t['tag']}</b><br><span style="font-size:7.5pt;color:#555">{t['bonusTitle']}</span></td>
          <td>{t['motive']}<br><span style="font-size:7.5pt;color:#7a1c1c">Ricatta: {t['dirtTarget']}</span></td>
          <td>{t['p1']}</td>
          <td>{t['p2']}</td>
          <td>{t['look']}</td>
        </tr>"""
        for t in sec['timeline']
    )
    return f"""<!DOCTYPE html>
<html lang="it"><head><meta charset="utf-8">
<title>SOLUZIONE SEGRETA — {pub['code']}</title>
<style>{COMMON_CSS}</style>
</head><body>
<div class="cover avoid-break" style="padding:18px 22px">
  <div class="cover-kicker">⚠️ DOCUMENTO RISERVATO · SPOILER TOTALE ⚠️</div>
  <h1 style="font-size:22pt">DOSSIER SOLUZIONE — {pub['code']}</h1>
  <div class="cover-sub">L'ultimo brindisi a Villa Mezzanotte ({pub['n']} giocatori)</div>
</div>

<div class="sec-head"><span>1. Il Verdetto Finale & La Catena Deduttiva</span><span class="tag">SOLUZIONE</span></div>
<div class="box blood avoid-break">
  <h3>🩸 Colpevoli & Dinamica del Delitto</h3>
  <ul>{lines_html}</ul>
</div>

<div class="sec-head"><span>2. Tabella Completa Codici, PIN a 4 Cifre & Testi Prove</span><span class="tag">EMERGENZA MASTER</span></div>
<table>
  <thead><tr><th style="width:16%">Indizio</th><th style="width:13%">Codice</th><th style="width:23%">PIN & Chi ha le metà</th><th>Contenuto Completo (1° e 2° Fondo)</th></tr></thead>
  <tbody>{clues_rows}</tbody>
</table>

<div class="page-break"></div>
<div class="sec-head"><span>3. Matrice Completa Posizioni Reali, Moventi & Dress Code</span><span class="tag">VERIFICA ALIBI</span></div>
<table>
  <thead><tr><th>Personaggio</th><th>Ruolo Segreto</th><th>Movente</th><th>22:40–22:50 (Veleno)</th><th>23:10–23:16 (Blackout)</th><th>Dress Code</th></tr></thead>
  <tbody>{tl_rows}</tbody>
</table>
</body></html>"""


def build_web_soluzione_html() -> str:
    engine_js = (ROOT / 'src' / 'engine.js').read_text(encoding='utf-8')
    return f"""<!DOCTYPE html>
<html lang="it"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Busta Sigillata — Villa Mezzanotte</title>
<style>
:root{{--bg:#0a0505;--card:#170b0c;--blood:#a10f16;--gold:#d4af5a;--snow:#f3ece4;--muted:#a99a8f;--line:#3a1f1f}}
*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(ellipse at top,#2a0c0e,#0a0505 60%) fixed;color:var(--snow);font-family:system-ui,sans-serif;padding:18px;line-height:1.5}}
main{{max-width:760px;margin:0 auto}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin:14px 0;box-shadow:0 6px 24px #0009}}
h1,h2,h3{{font-family:Georgia,serif;color:var(--gold);margin:.2em 0}}
input{{width:100%;background:#0c0606;border:1px solid var(--line);color:var(--snow);border-radius:10px;padding:12px;font-size:1rem;text-align:center;letter-spacing:2px;text-transform:uppercase;font-weight:700;margin:6px 0}}
button{{width:100%;background:var(--blood);color:#fff;border:0;border-radius:10px;padding:12px;font-size:1rem;font-weight:700;cursor:pointer;margin-top:6px}}
table{{width:100%;border-collapse:collapse;font-size:.88rem;margin-top:8px}}
th,td{{border-bottom:1px solid var(--line);padding:7px;text-align:left;vertical-align:top}}
th{{color:var(--gold)}}
code{{background:#2b1214;color:#ffd479;padding:2px 6px;border-radius:4px;font-weight:700}}
.warn{{border:1px dashed var(--blood);padding:12px;border-radius:10px;text-align:center;color:#ffb3b7}}
</style>
</head><body>
<main>
  <div class="card" id="gate">
    <h1>🔒 Busta Sigillata della Soluzione</h1>
    <p class="warn">⚠️ ATTENZIONE: inserendo la password vedrai Assassino, Complice, Pista Fredda e tutti i PIN a 4 cifre. Aprirla solo a fine serata o in caso di emergenza!</p>
    <label>Codice Partita</label>
    <input id="gcode" placeholder="VILLA-3112-10">
    <label>Password di sblocco</label>
    <input id="pw" type="password" placeholder="PASSWORD">
    <button id="unlock">🩸 Rompi il Sigillo e Mostra la Soluzione</button>
    <p id="err" style="color:#ff5c64;text-align:center"></p>
  </div>
  <div id="out"></div>
</main>
<script>{engine_js}</script>
<script>
(function(){{
  var h=location.hash.replace(/^#/,'');
  h.split('&').forEach(function(kv){{var a=kv.split('=');if(a[0]==='g')document.getElementById('gcode').value=decodeURIComponent(a[1]||'')}});
  document.getElementById('unlock').onclick=function(){{
    var code=VM.normCode(document.getElementById('gcode').value);
    var pw=VM.normCode(document.getElementById('pw').value);
    var err=document.getElementById('err');
    if(pw!=='MEZZANOTTE'){{err.textContent='❌ Password errata.';return}}
    try{{
      var g=VM.generate(code), s=VM.solution(g);
      var h='<div class="card"><h2>🩸 Soluzione Ufficiale — '+g.code+'</h2>'+s.lines.map(function(l){{return '<p>• '+l+'</p>'}}).join('')+'</div>';
      h+='<div class="card"><h2>🔑 Tutti i Codici e PIN a 4 Cifre</h2><table><tr><th>Prova</th><th>Codice</th><th>PIN</th><th>2° Fondo</th></tr>'+
        VM.CLUES.map(function(c){{return '<tr><td><b>'+c.title+'</b></td><td><code>'+g.codes[c.k]+'</code></td><td><code>'+g.pins[c.k]+'</code></td><td>'+VM.clueText(g,c.k).l2+'</td></tr>'}}).join('')+'</table></div>';
      document.getElementById('out').innerHTML=h;
      document.getElementById('gate').style.display='none';
    }}catch(e){{err.textContent='❌ '+e.message}}
  }};
}})();
</script>
</body></html>"""


def render_pdf(html_path: pathlib.Path, pdf_path: pathlib.Path, password: str = None):
    chrome = next((c for c in map(shutil.which, ('google-chrome', 'chromium', 'chrome')) if c), None)
    if not HTML2PDF.exists() and chrome and not password:
        subprocess.run([chrome, '--headless', '--no-sandbox', '--no-pdf-header-footer', f'--print-to-pdf={pdf_path}', html_path.as_uri()], capture_output=True, check=True)
        print('Creato', pdf_path.name)
        return
    cmd = [str(HTML2PDF), str(html_path), str(pdf_path)]
    if password:
        cmd.append(password)
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    print(res.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--code', default='VILLA-3112-10')
    ap.add_argument('--url', default='https://cucinaaaa-bit.github.io/villa-mezzanotte/')
    ap.add_argument('--password', default='MEZZANOTTE')
    args = ap.parse_args()

    base = args.url.strip()
    if not base.endswith('/'):
        base += '/'

    pdf_dir = ROOT / 'pdf'
    tmp_dir = ROOT / 'qr-kit' / '_build_html'
    pdf_dir.mkdir(exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1) Pagina web Busta Sigillata con password
    sol_web = build_web_soluzione_html()
    (ROOT / 'docs' / 'soluzione.html').write_text(sol_web, encoding='utf-8')
    (ROOT / 'soluzione.html').write_text(sol_web, encoding='utf-8')
    print("Creata pagina web protetta: docs/soluzione.html")

    # 2) Manuale Zero Spoiler PDF
    pub = extract_game_bundle(args.code, base, include_secret=False)
    manual_html = tmp_dir / f"manuale_{pub['code']}.html"
    manual_html.write_text(build_manual_html(pub), encoding='utf-8')
    manual_pdf = pdf_dir / f"Manuale_Villa_Mezzanotte_{pub['code']}.pdf"
    render_pdf(manual_html, manual_pdf)

    if pub['live']:
        print('Partita con stanza privata: NON pubblicare questo PDF nel repository.')
        return

    # 3) Soluzione Cifrata con Password PDF (generata in subprocess senza stampare alcuno spoiler!)
    full = extract_game_bundle(args.code, base, include_secret=True)
    sec_html = tmp_dir / f"secret_{full['code']}.html"
    sec_html.write_text(build_secret_pdf_html(full), encoding='utf-8')
    sec_pdf = pdf_dir / f"Soluzione_Segreta_{full['code']}_PROTETTA.pdf"
    render_pdf(sec_html, sec_pdf, password=args.password)
    # Rimuovi l'HTML temporaneo in chiaro così non restano file spoiler aperti in giro!
    sec_html.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
