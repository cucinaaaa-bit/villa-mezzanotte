ObjC.import('Foundation');
var src = $.NSString.stringWithContentsOfFileEncodingError('/Users/salvatorems/.gemini/antigravity/scratch/villa-mezzanotte/src/engine.js', 4, null).js;
eval(src);
var VM = this.VM;
var ok = 0, fail = [], dist = { M: {}, A: {} }, t0 = Date.now();
for (var n = 8; n <= 10; n++) {
  for (var d = 0; d < 10000; d += 7) {
    var code = 'VILLA-' + ('000' + d).slice(-4) + '-' + n;
    try {
      var g = VM.generate(code);
      if (!VM.verify(g)) throw new Error('verify');
      var g2 = VM.generate(code);
      if (g2.M !== g.M || g2.A !== g.A || g2.L !== g.L || g2.pins.chat !== g.pins.chat) throw new Error('non deterministico');
      g.act.forEach(function (i) { VM.briefing(g, i); });
      VM.CLUES.forEach(function (c) { VM.clueText(g, c.k); });
      VM.solution(g);
      dist.M[g.M] = (dist.M[g.M] || 0) + 1; dist.A[g.A] = (dist.A[g.A] || 0) + 1;
      ok++;
    } catch (e) { fail.push(code + ': ' + e.message); }
  }
}
var g = VM.generate('VILLA-4821-10');
var out = 'OK=' + ok + ' FAIL=' + fail.length + ' ms=' + (Date.now() - t0) + '\n' + fail.slice(0, 5).join('\n') +
  '\nDist M=' + JSON.stringify(dist.M) + '\nDist A=' + JSON.stringify(dist.A) + '\n\n';
var b = VM.briefing(g, g.act[0]);
out += JSON.stringify(b, null, 1).slice(0, 1500) + '\n';
out += VM.solution(g).lines.join('\n');
out;
