/* Villa Mezzanotte — motore di generazione deterministica del caso (Blind Mode).
   Stesso Codice Partita => stesso identico caso su ogni telefono. Nessun server. */
(function (root) {
  'use strict';

  var CHARS = [
    { name: 'Elena Conti', ini: 'E.C.', g: 'f', role: 'Sorella di Lorenzo, erede parziale', goal: "Far emergere un ammanco nei conti di Lorenzo prima del brindisi di mezzanotte.", secret: "Hai venduto di nascosto due quadri di famiglia per coprire un debito di gioco." },
    { name: 'Matteo Riva', ini: 'M.R.', g: 'm', role: "Socio d'affari di Lorenzo", goal: "Impedire che qualcuno legga il registro dei conferimenti della società.", secret: "Tieni una seconda contabilità della società che hai con Lorenzo." },
    { name: 'Chiara Ferretti', ini: 'C.F.', g: 'f', role: 'Avvocata di Lorenzo', goal: "Proteggere il nome del cliente che ha interessi sulla villa.", secret: "Hai retrodatato un atto di compravendita della villa per favorire un cliente." },
    { name: 'Davide Gallo', ini: 'D.G.', g: 'm', role: 'Sommelier e consulente della cantina', goal: "Nascondere l'origine della bottiglia «fuori lista» servita stasera.", secret: "Rivendi bottiglie della cantina di Lorenzo come «riserva privata» ai tuoi clienti." },
    { name: 'Sofia Marchetti', ini: 'S.M.', g: 'f', role: "Giornalista d'inchiesta", goal: "Uscire dalla villa con una prova che incrimini almeno due invitati.", secret: "Il tuo ultimo scoop si basava su una fonte che non esiste." },
    { name: 'Luca Bernardi', ini: 'L.B.', g: 'm', role: 'Ex compagno di Lorenzo, PR', goal: "Far cadere l'alibi di chi dice di essere stato in corridoio.", secret: "Hai ancora una copia delle chiavi di casa di Lorenzo e ci sei entrato a sua insaputa." },
    { name: 'Giulia Neri', ini: 'G.N.', g: 'f', role: 'Responsabile eventi della serata', goal: "Dimostrare che il blackout delle 23:14 non è stato un guasto.", secret: "Hai gonfiato del 40% le fatture dell'evento di stasera." },
    { name: 'Marco De Santis', ini: 'M.D.S.', g: 'm', role: 'Medico, amico di vecchia data', goal: "Stabilire l'ora reale in cui Lorenzo ha assunto il veleno.", secret: "Prescrivevi a Lorenzo farmaci senza visita, pagato in nero." },
    { name: 'Federica Lombardi', ini: 'F.L.', g: 'f', role: "Curatrice d'arte (ruolo ponte)", goal: "Far sparire un oggetto dal salotto prima che qualcuno perquisisca le stanze.", secret: "Il quadro in salotto che Lorenzo crede autentico è un falso che gli hai venduto tu." },
    { name: 'Andrea Vitale', ini: 'A.V.', g: 'm', role: 'Investitore «anonimo» (ruolo ponte)', goal: "Far ricadere i sospetti su chi ha insabbiato le prove dopo il malore.", secret: "Non sei un investitore: sei qui per conto di un creditore di Lorenzo." }
  ];

  var LOC = {
    bancone: { n: 'Bancone del bar', at: 'al bancone del bar' },
    cantina: { n: 'Cantina', at: 'in cantina' },
    sala: { n: 'Sala da pranzo', at: 'in sala da pranzo' },
    studio: { n: 'Studio', at: 'nello studio' },
    veranda: { n: 'Veranda', at: 'in veranda' },
    terrazza: { n: 'Terrazza', at: 'in terrazza' },
    giardino: { n: 'Giardino', at: 'in giardino' },
    biblioteca: { n: 'Biblioteca', at: 'in biblioteca' },
    cucina: { n: 'Cucina', at: 'in cucina' },
    tecnico: { n: 'Locale tecnico', at: 'nel locale tecnico' },
    corridoio: { n: 'Corridoio ovest', at: 'nel corridoio ovest (bagno di servizio)' }
  };
  var VEC_LOCS = ['bancone', 'cantina', 'sala', 'studio', 'veranda'];
  var LOCS1 = ['bancone', 'cantina', 'sala', 'studio', 'veranda', 'terrazza', 'giardino', 'biblioteca'];
  var LOCS2 = ['terrazza', 'giardino', 'biblioteca', 'cucina', 'veranda', 'cantina', 'studio'];
  var VECTOR = {
    bancone: { v: 'il calice di riserva che Lorenzo si era fatto preparare al bancone', rem: 'il calice di riserva' },
    cantina: { v: 'il bicchiere di Barolo «fuori lista» che Lorenzo ha assaggiato in cantina', rem: 'il bicchiere di Barolo' },
    sala: { v: 'un omino di pan di zenzero dal vassoio personale di Lorenzo in sala da pranzo', rem: "le briciole dell'omino di pan di zenzero" },
    studio: { v: 'le gocce digestive che Lorenzo prendeva dal cassetto dello studio', rem: 'il flacone delle gocce' },
    veranda: { v: 'la tazza di vin brulé servita a Lorenzo in veranda, davanti alla neve', rem: 'la tazza di vin brulé' }
  };

  var MOT = {
    eredita: { label: 'Eredità', you: "Lorenzo stava per riscrivere il testamento e tagliarti fuori: il notaio era fissato per il 2 gennaio.", them: "rischiava di perdere un'eredità per colpa di Lorenzo", chat: "«Se tocchi quel testamento, al 2 gennaio non ci arrivi.»" },
    debito: { label: 'Debito', you: "Devi a Lorenzo 180.000 € e lui pretendeva tutto entro gennaio, davanti a testimoni.", them: "aveva un grosso debito con Lorenzo, in scadenza a gennaio", chat: "«Smettila di umiliarmi davanti a tutti per quei soldi. Stanotte chiudiamo la questione.»" },
    ricatto: { label: 'Ricatto', you: "Lorenzo ti ricattava: conosceva un tuo segreto e ogni mese pretendeva qualcosa.", them: "era ricattat{o} da Lorenzo da mesi", chat: "«Questo è l'ultimo pagamento. Dopo stanotte non avrai più niente su di me.»" },
    tradimento: { label: 'Tradimento', you: "Hai scoperto che Lorenzo ti ha ingannat{o} sul piano sentimentale, con una persona presente stasera.", them: "aveva scoperto di essere stat{o} tradit{o} da Lorenzo", chat: "«Credevi che non l'avrei mai scoperto? Stanotte ne parliamo, solo noi due.»" },
    frode: { label: 'Frode', you: "Lorenzo aveva le prove di una tua frode e voleva consegnarle alla Guardia di Finanza dopo le feste.", them: "rischiava una denuncia per frode da parte di Lorenzo", chat: "«Quella cartella non la consegnerai a nessuno. Te lo giuro.»" },
    plagio: { label: 'Furto di un progetto', you: "Lorenzo si è preso merito e guadagni di un tuo progetto, e a mezzanotte voleva annunciarlo come suo.", them: "si era vist{o} rubare un progetto da Lorenzo", chat: "«A mezzanotte non annuncerai niente che porti il mio lavoro.»" }
  };
  var MOTK = Object.keys(MOT);

  var ACC = {
    anello: { label: 'Anello con sigillo', trace: "Nella ceralacca del tappo della fiala è impresso un piccolo stemma: compatibile solo con un anello con sigillo." },
    guanti: { label: 'Guanti di raso', trace: "Nessuna impronta digitale sulla fiala, ma fibre di raso lucido incastrate nel tappo: chi l'ha maneggiata indossava guanti di raso." },
    orologio: { label: 'Orologio da taschino', trace: "Sul fondo della cassa c'è un anellino di catenella dorata, staccato di netto: viene da un orologio da taschino." },
    spilla: { label: "Spilla d'oro", trace: "Il tovagliolo natalizio che avvolgeva la fiala è forato da due buchini paralleli: è stato chiuso con lo spillo di una spilla." },
    gemelli: { label: 'Gemelli smaltati', trace: "Tra la paglia della cassa: un gemello smaltato con la chiusura rotta." }
  };
  var ACCK = Object.keys(ACC);
  var COLK = ['nero', 'bordeaux', 'blu notte', 'verde smeraldo', 'oro champagne'];

  var CLUES = [
    { k: 'calice', pre: 'CALICE', title: 'Il calice', act: 1, hide: 'Ben visibile vicino ai bicchieri / al bar' },
    { k: 'luce', pre: 'LUCE', title: 'Il quadro elettrico', act: 2, hide: 'Vicino al quadro elettrico o a un interruttore' },
    { k: 'chat', pre: 'CHAT', title: 'La chat cancellata', act: 2, hide: 'Vicino a un caricatore o a un telefono' },
    { k: 'cantina', pre: 'CANTINA', title: 'La cassa in cantina', act: 2, hide: 'Tra le bottiglie di vino' },
    { k: 'biglietto', pre: 'BIGLIETTO', title: 'Il biglietto', act: 3, hide: "Nella tasca di un cappotto all'ingresso" }
  ];

  // ---------- RNG ----------
  function xmur3(str) {
    var h = 1779033703 ^ str.length;
    for (var i = 0; i < str.length; i++) { h = Math.imul(h ^ str.charCodeAt(i), 3432918353); h = (h << 13) | (h >>> 19); }
    return function () { h = Math.imul(h ^ (h >>> 16), 2246822507); h = Math.imul(h ^ (h >>> 13), 3266489909); return (h ^= h >>> 16) >>> 0; };
  }
  function mulberry32(a) {
    return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; var t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  function pick(a, r) { return a[Math.floor(r() * a.length)]; }
  function shuffle(a, r) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(r() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  function normCode(c) { return String(c || '').toUpperCase().replace(/\s+/g, ''); }
  function parseCode(c) {
    c = normCode(c);
    var m = c.match(/^VILLA-(\d{4})-(8|9|10)$/);
    return m ? { code: c, n: +m[2] } : null;
  }
  function newCode(n) {
    var d;
    if (root.crypto && root.crypto.getRandomValues) { var u = new Uint32Array(1); root.crypto.getRandomValues(u); d = u[0] % 10000; }
    else d = Math.floor(Math.random() * 10000);
    return 'VILLA-' + ('000' + d).slice(-4) + '-' + n;
  }

  // ---------- Generazione ----------
  function tryBuild(p, r) {
    var n = p.n, act = [], i;
    for (i = 0; i < n; i++) act.push(i);
    var sh = shuffle(act, r);
    var M = sh[0], A = sh[1], F = sh[2];
    var inn = act.filter(function (x) { return x !== M && x !== A; });
    var L = pick(VEC_LOCS, r);
    var cand = shuffle(inn.filter(function (x) { return x !== F; }), r);
    var I1 = cand[0], I2 = cand[1];
    var pos1 = {}; pos1[M] = L; pos1[I1] = L; pos1[I2] = L;
    var other1 = LOCS1.filter(function (l) { return l !== L; });
    var rest = shuffle(inn.filter(function (x) { return [F, I1, I2].indexOf(x) < 0; }), r);
    if (!rest.length) return null;
    var FB = rest[0], lf = pick(other1, r);
    pos1[F] = lf; pos1[FB] = lf;
    pos1[A] = pick(other1, r);
    rest.slice(1).forEach(function (x) { pos1[x] = pick(other1, r); });

    var mot = {}; act.forEach(function (x) { mot[x] = pick(MOTK, r); });
    mot[I1] = mot[M];
    if (mot[I2] === mot[M]) return null;
    var S2 = act.filter(function (x) { return mot[x] === mot[M]; });
    if (S2.length > 4) return null;

    var acc = {}; act.forEach(function (x) { acc[x] = pick(ACCK, r); });
    if (acc[I1] === acc[M]) return null;
    var S3 = act.filter(function (x) { return acc[x] === acc[M]; });
    if (S3.length < 2 || S3.length > 4) return null;

    var col = {}; act.forEach(function (x) { col[x] = pick(COLK, r); });
    if (col[M] === col[A]) return null;
    var T1 = act.filter(function (x) { return col[x] === col[A]; });
    if (T1.length < 2 || T1.length > 3) return null;

    var pos2 = {}; pos2[M] = 'sala'; pos2[A] = 'tecnico';
    var inn2 = shuffle(inn, r), W = null, Q = null;
    for (i = 0; i < inn2.length; i++) if (col[inn2[i]] !== col[A]) { W = inn2[i]; break; }
    if (W === null) return null;
    pos2[W] = 'corridoio';
    var Y = pick(LOCS2, r);
    for (i = 0; i < inn2.length; i++) if (inn2[i] !== W) { Q = inn2[i]; break; }
    pos2[Q] = Y;
    inn2.forEach(function (x) { if (pos2[x] === undefined) pos2[x] = pick(LOCS2, r); });

    var g = { code: p.code, n: n, act: act, M: M, A: A, F: F, FB: FB, I1: I1, I2: I2, W: W, Q: Q, L: L, Y: Y,
      pos1: pos1, pos2: pos2, mot: mot, acc: acc, col: col, inn: inn };

    // codici pubblici e PIN
    g.codes = {}; g.pins = {};
    CLUES.forEach(function (c) {
      g.codes[c.k] = c.pre + '-' + (10 + Math.floor(r() * 90));
      g.pins[c.k] = ('000' + Math.floor(r() * 10000)).slice(-4);
    });
    // metà dei PIN distribuite solo agli innocenti (garantisce la risolvibilità)
    g.pinHolders = {}; act.forEach(function (x) { g.pinHolders[x] = []; });
    var hs = shuffle(inn, r), k = 0;
    CLUES.forEach(function (c) {
      [0, 1].forEach(function (h) {
        var who = hs[k % hs.length]; k++;
        g.pinHolders[who].push({ k: c.k, half: h, digits: h === 0 ? g.pins[c.k].slice(0, 2) : g.pins[c.k].slice(2) });
      });
    });
    // pettegolezzi (veri) sui moventi: garantiti quelli di M, I1, I2
    g.gossip = {};
    var need = shuffle([M, I1, I2], r), hs2 = shuffle(inn, r);
    hs2.forEach(function (x) {
      var t = null;
      for (var j = 0; j < need.length; j++) if (need[j] !== x) { t = need.splice(j, 1)[0]; break; }
      if (t === null) { var opts = act.filter(function (y) { return y !== x; }); t = pick(opts, r); }
      g.gossip[x] = t;
    });
    if (need.length) return null;
    return g;
  }

  function companions(g, who, posKey) {
    var loc = g[posKey][who];
    return g.act.filter(function (x) { return x !== who && g[posKey][x] === loc; });
  }

  // Verifica formale della risolvibilità
  function verify(g) {
    var S1 = g.act.filter(function (x) { return g.pos1[x] === g.L; });
    var S2 = g.act.filter(function (x) { return g.mot[x] === g.mot[g.M]; });
    var S3 = g.act.filter(function (x) { return g.acc[x] === g.acc[g.M]; });
    var all3 = S1.filter(function (x) { return S2.indexOf(x) >= 0 && S3.indexOf(x) >= 0; });
    if (all3.length !== 1 || all3[0] !== g.M) return false;
    var s12 = S1.filter(function (x) { return S2.indexOf(x) >= 0; });
    if (s12.length < 2) return false; // servono tutti e tre gli indizi
    if (S1.length !== 3) return false;
    // ogni innocente nel luogo del delitto può testimoniare la presenza di M
    if (S1.filter(function (x) { return x !== g.M && g.inn.indexOf(x) >= 0; }).length < 2) return false;
    // F ha un testimone innocente
    if (companions(g, g.F, 'pos1').filter(function (x) { return g.inn.indexOf(x) >= 0; }).length < 1) return false;
    // T1 (colore del complice): ogni innocente ha un alibi confermato da un altro innocente
    var T1 = g.act.filter(function (x) { return g.col[x] === g.col[g.A]; });
    for (var i = 0; i < T1.length; i++) {
      var x = T1[i]; if (x === g.A) continue;
      if (g.pos2[x] === 'corridoio') return false;
      if (companions(g, x, 'pos2').filter(function (y) { return g.inn.indexOf(y) >= 0; }).length < 1) return false;
    }
    if (g.col[g.M] === g.col[g.A]) return false;
    // l'alibi falso (M+A in Y) è smentito da almeno un innocente presente in Y
    if (g.act.filter(function (x) { return g.inn.indexOf(x) >= 0 && g.pos2[x] === g.Y; }).length < 1) return false;
    // ogni metà PIN in mano a un innocente
    for (var c = 0; c < CLUES.length; c++) {
      var halves = 0;
      g.inn.forEach(function (y) { g.pinHolders[y].forEach(function (h) { if (h.k === CLUES[c].k) halves++; }); });
      if (halves < 2) return false;
    }
    return true;
  }

  function generate(code) {
    var p = parseCode(code);
    if (!p) throw new Error('Codice partita non valido (formato VILLA-1234-10)');
    var r = mulberry32(xmur3(p.code)());
    for (var t = 0; t < 3000; t++) { var g = tryBuild(p, r); if (g && verify(g)) return g; }
    throw new Error('Generazione fallita per questo codice: generane un altro.');
  }

  // ---------- Testi ----------
  function G(i, s) { return s.replace(/\{o\}/g, CHARS[i].g === 'f' ? 'a' : 'o'); }
  function nm(i) { return CHARS[i].name; }
  function names(list) {
    var a = list.map(nm);
    if (!a.length) return 'nessuno';
    return a.length === 1 ? a[0] : a.slice(0, -1).join(', ') + ' e ' + a[a.length - 1];
  }
  function withWhom(list, i) { return list.length ? 'Con te c\'erano: ' + names(list) + '.' : 'Eri da sol' + (CHARS[i].g === 'f' ? 'a' : 'o') + ': nessun testimone.'; }
  function look(g, i) { return ACC[g.acc[i]].label + ' · abito di velluto ' + g.col[i]; }

  function briefing(g, i) {
    var c = CHARS[i], S = [], t;
    var com1 = companions(g, i, 'pos1'), com2 = companions(g, i, 'pos2');
    var head = { title: c.name, sub: c.role, look: look(g, i), goal: c.goal };

    if (i === g.M) {
      t = { cls: 'guilty', title: "🔪 Sei l'ASSASSIN" + (c.g === 'f' ? 'A' : 'O'), items: [
        "Tra le 22:40 e le 22:50, " + LOC[g.L].at + ", hai messo la tossina a rilascio ritardato in " + VECTOR[g.L].v + ".",
        "Movente — <b>" + MOT[g.mot[i]].label + "</b>: " + G(i, MOT[g.mot[i]].you),
        "Alle 22:38 hai scritto a Lorenzo dal tuo secondo numero (poi lui ha cancellato la chat): " + MOT[g.mot[i]].chat,
        "Poi hai nascosto la fiala vuota, avvolta in un tovagliolo natalizio, in una cassa in cantina.",
        "Alle 23:14 il tuo complice <b>" + nm(g.A) + "</b> ha abbassato il quadro elettrico. Al buio, in sala da pranzo, hai fatto sparire " + VECTOR[g.L].rem + " e hai messo in mano a Lorenzo un calice pulito, per far credere che fosse successo tutto al brindisi delle 23:15."
      ] };
      S.push(t);
      S.push({ cls: 'cover', title: '🎭 La copertura concordata', items: [
        "22:40–22:50: dirai di essere stat" + (c.g === 'f' ? 'a' : 'o') + " " + LOC[g.pos1[g.A]].at + " con " + nm(g.A) + " (lo confermerà).",
        "23:10–23:16: dirai di essere stat" + (c.g === 'f' ? 'a' : 'o') + " " + LOC[g.Y].at + " con " + nm(g.A) + ".",
        "⚠️ Chi ti ha visto davvero " + LOC[g.L].at + ": " + names(com1) + ".",
        "Il complice ha preparato un biglietto falso che incastra <b>" + nm(g.F) + "</b>: spingi il tavolo su quella pista.",
        "Puoi mentire su tutto. Vincete se né tu né " + nm(g.A) + " siete i più votati."
      ] });
    } else if (i === g.A) {
      S.push({ cls: 'guilty', title: '🕯️ Sei ' + (c.g === 'f' ? 'la COMPLICE' : 'il COMPLICE') + ' di ' + nm(g.M), items: [
        nm(g.M) + " ti ha confidato il piano due settimane fa: anche tu avevi un conto aperto con Lorenzo — <b>" + MOT[g.mot[i]].label + "</b>: " + G(i, MOT[g.mot[i]].you),
        "Non sai con precisione come e dove sia stato somministrato il veleno: sai solo che " + nm(g.M) + " ha agito prima delle 23.",
        "Alle 23:12 hai preso il badge di servizio dalla cucina e sei entrat" + (c.g === 'f' ? 'a' : 'o') + " nel locale tecnico. Alle 23:14 hai abbassato l'interruttore generale, alle 23:16 l'hai rialzato.",
        "Alle 23:31, nella confusione, hai stampato nello studio, su un biglietto d'auguri natalizio, un messaggio falso firmato «" + CHARS[g.F].ini + "» e l'hai infilato nel cappotto di <b>" + nm(g.F) + "</b>.",
        "Tra 22:40 e 22:50 eri davvero " + LOC[g.pos1[i]].at + " con: " + names(com1.filter(function (x) { return x !== g.M; })) + "."
      ] });
      S.push({ cls: 'cover', title: '🎭 La copertura concordata', items: [
        "22:40–22:50: confermerai che " + nm(g.M) + " era " + LOC[g.pos1[i]].at + " con te.",
        "23:10–23:16: dirai di essere stat" + (c.g === 'f' ? 'a' : 'o') + " " + LOC[g.Y].at + " con " + nm(g.M) + ".",
        "⚠️ Il tuo abito di velluto " + g.col[i] + " perde fibre. E qualcuno era nel corridoio ovest…",
        "Puoi mentire su tutto. Vincete se né tu né " + nm(g.M) + " siete i più votati."
      ] });
    } else {
      S.push({ cls: 'innocent', title: '🥂 Sei innocente', items: [
        "Non hai ucciso Lorenzo e nessuno ti ha coinvolt" + (c.g === 'f' ? 'a' : 'o') + ". Ma hai comunque qualcosa da nascondere.",
        "Regola: puoi mentire su movente, segreto e rapporti con Lorenzo, ma <b>non su dove eri e chi hai visto</b> (puoi però tacere finché non ricevi un'accusa coordinata da due giocatori)."
      ] });
      var truth = [
        "22:40–22:50: eri " + LOC[g.pos1[i]].at + ". " + withWhom(com1, i),
        "23:10–23:16: eri " + LOC[g.pos2[i]].at + ". " + withWhom(com2, i)
      ];
      if (i === g.W) truth.push("Alle 23:12, uscendo dal bagno, hai visto di spalle una figura con un abito di velluto <b>" + g.col[g.A] + "</b> infilarsi verso il locale tecnico. Due minuti dopo è saltata la luce.");
      S.push({ cls: 'truth', title: '🕰️ La tua verità', items: truth });
      var gi = g.gossip[i];
      if (gi !== undefined) S.push({ cls: 'gossip', title: '🤫 Quello che sai sugli altri', items: [
        "Sai per certo che <b>" + nm(gi) + "</b> " + G(gi, MOT[g.mot[gi]].them) + " (movente: " + MOT[g.mot[gi]].label + ")."
      ] });
    }

    S.push({ cls: 'motive', title: '💼 Il tuo movente e il tuo segreto', items: [
      "Movente — <b>" + MOT[g.mot[i]].label + "</b>: " + G(i, MOT[g.mot[i]].you),
      "Segreto personale: " + c.secret
    ] });
    var ph = g.pinHolders[i];
    if (ph.length) S.push({ cls: 'pins', title: '🔑 Frammenti di PIN in tuo possesso', items: ph.map(function (h) {
      var cl = CLUES.filter(function (x) { return x.k === h.k; })[0];
      return "«" + cl.title + "» — " + (h.half === 0 ? 'prime' : 'ultime') + " due cifre del PIN: <b>" + h.digits + "</b>";
    }).concat(["Puoi scambiarli, venderli o tenerli per te."]) });
    return { head: head, sections: S };
  }

  function clueText(g, k) {
    switch (k) {
      case 'calice': return {
        l1: "Referto preliminare. Il calice trovato in mano a Lorenzo è <b>pulito</b>: nessuna traccia di tossina. La sostanza è un alcaloide in microcapsule gastroresistenti: l'effetto arriva <b>25–35 minuti</b> dopo l'ingestione. Il malore è delle 23:15.",
        l2: "Analisi completa: la tossina era in <b>" + VECTOR[g.L].v + "</b>. Lorenzo l'ha assunta tra le <b>22:40 e le 22:50</b>, " + LOC[g.L].at + ". Il calice del brindisi è stato sostituito durante il buio."
      };
      case 'luce': return {
        l1: "Log del quadro elettrico: porta del locale tecnico aperta alle <b>23:12</b> con il badge di servizio (di solito appeso in cucina, accessibile a tutti). Interruttore generale abbassato <b>a mano</b> alle 23:14:40, rialzato alle 23:16:50. Non è stato un guasto.",
        l2: "Sulla leva dell'interruttore generale: fibre di <b>velluto " + g.col[g.A] + "</b>."
      };
      case 'chat': return {
        l1: "Dal telefono di Lorenzo è stata recuperata una chat cancellata con un numero non salvato (scheda prepagata). L'ultimo messaggio: " + MOT[g.mot[g.M]].chat + " — movente: <b>" + MOT[g.mot[g.M]].label + "</b>.",
        l2: "Messaggio precedente, ore 22:38: «Tra dieci minuti, " + LOC[g.L].at + ". Fatti trovare.» Lorenzo ha risposto: «Ok, ma non fare scenate.»"
      };
      case 'cantina': return {
        l1: "In cantina, una cassa di Franciacorta è stata spostata. Dentro, avvolta in un tovagliolo ricamato con agrifogli, la <b>fiala vuota</b> della tossina. Il custode giura che alle 22:30 la cassa era al suo posto.",
        l2: ACC[g.acc[g.M]].trace
      };
      case 'biglietto': return {
        l1: "Trovato nella tasca del cappotto di <b>" + nm(g.F) + "</b>: un biglietto d'auguri natalizio con una renna stampata, testo dattiloscritto. «Alle 23:15, quando si spegne tutto, il conto con Lorenzo è chiuso. — " + CHARS[g.F].ini + "»",
        l2: "La stampante dello studio ha registrato la stampa di questo documento alle <b>23:31</b>, sedici minuti DOPO il malore. Tra le fibre della carta: un filo di <b>velluto " + g.col[g.A] + "</b>."
      };
    }
  }

  function solution(g) {
    var M = g.M, A = g.A;
    var S1 = g.act.filter(function (x) { return g.pos1[x] === g.L; });
    var S2 = g.act.filter(function (x) { return g.mot[x] === g.mot[M]; });
    var S3 = g.act.filter(function (x) { return g.acc[x] === g.acc[M]; });
    var T1 = g.act.filter(function (x) { return g.col[x] === g.col[A]; });
    return {
      M: M, A: A, motive: g.mot[M], F: g.F,
      lines: [
        "🔪 Assassin" + (CHARS[M].g === 'f' ? 'a' : 'o') + ": <b>" + nm(M) + "</b> — movente: " + MOT[g.mot[M]].label + " (" + G(M, MOT[g.mot[M]].them) + ").",
        "🕯️ Complice: <b>" + nm(A) + "</b> — ha abbassato il quadro alle 23:14 e ha stampato il biglietto falso alle 23:31.",
        "🧪 Veicolo del veleno: " + VECTOR[g.L].v + ", somministrato tra 22:40 e 22:50. Il blackout serviva solo a sostituire il calice e a spostare l'attenzione sulle 23:15.",
        "❄️ Pista fredda: il biglietto firmato da <b>" + nm(g.F) + "</b> è falso (stampato dopo il malore, e parla delle 23:15 quando il veleno era già in circolo).",
        "🧩 Deduzione — presenti " + LOC[g.L].at + " alle 22:40–50: " + names(S1) + ". Movente «" + MOT[g.mot[M]].label + "»: " + names(S2) + ". Traccia sulla fiala («" + ACC[g.acc[M]].label + "»): " + names(S3) + ". Unica intersezione: " + nm(M) + ".",
        "🧩 Complice — velluto " + g.col[A] + ": " + names(T1) + ". Tutti hanno un alibi confermato tranne " + nm(A) + ", che diceva di essere " + LOC[g.Y].at + " con " + nm(M) + ": ma chi era davvero lì (" + names(g.act.filter(function (x) { return g.inn.indexOf(x) >= 0 && g.pos2[x] === g.Y; })) + ") non li ha mai visti."
      ]
    };
  }

  root.VM = { CHARS: CHARS, CLUES: CLUES, MOT: MOT, MOTK: MOTK, ACC: ACC, LOC: LOC,
    parseCode: parseCode, newCode: newCode, normCode: normCode, generate: generate, verify: verify,
    briefing: briefing, clueText: clueText, solution: solution, look: look };
})(typeof window !== 'undefined' ? window : this);
