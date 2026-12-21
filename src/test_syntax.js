ObjC.import('Foundation');
var p = '/Users/salvatorems/.gemini/antigravity/scratch/villa-mezzanotte/docs/index.html';
var html = $.NSString.stringWithContentsOfFileEncodingError(p, 4, null).js;
var re = /<script>([\s\S]*?)<\/script>/g, m, n = 0, errs = [];
while ((m = re.exec(html))) { n++; try { new Function(m[1]); } catch (e) { errs.push('script ' + n + ': ' + e.message); } }
'scripts=' + n + ' errors=' + (errs.join(' | ') || 'none');
