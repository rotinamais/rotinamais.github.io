/* Conversa com o Google e fila de turnos sem sinal. Usado pela página e pelo sw.js */
var Fila = (function() {
  var BANCO = 'ph-turno', DIA = 86400000;
  function abrir() {
    return new Promise(function(ok, no) {
      var r = indexedDB.open(BANCO, 1);
      r.onupgradeneeded = function() { r.result.createObjectStore('fila', { keyPath: 'chave' }); r.result.createObjectStore('cfg'); };
      r.onsuccess = function() { ok(r.result); };
      r.onerror = function() { no(r.error); };
    });
  }
  function op(loja, modo, fn) {
    return abrir().then(function(b) {
      return new Promise(function(ok, no) {
        var t = b.transaction(loja, modo), r = fn(t.objectStore(loja));
        t.oncomplete = function() { b.close(); ok(r && r.result); };
        t.onerror = t.onabort = function() { b.close(); no(t.error); };
      });
    });
  }
  function por(item) { return op('fila', 'readwrite', function(s) { return s.put(item); }); }
  function tirar(chave) { return op('fila', 'readwrite', function(s) { return s.delete(chave); }); }
  function ler(chave) { return op('fila', 'readonly', function(s) { return s.get(chave); }); }
  function todos() { return op('fila', 'readonly', function(s) { return s.getAll(); }).then(function(l) { return l.sort(function(a, b) { return a.quando - b.quando; }); }); }
  function guardarLink(v) { return op('cfg', 'readwrite', function(s) { return s.put(v, 'link'); }); }
  function lerLink() { return op('cfg', 'readonly', function(s) { return s.get('link'); }); }

  // Falha de rede vira erro com .rede = true. Erro do servidor, não
  function chamar(link, f, a, prazo) {
    var c = new AbortController(), t = setTimeout(function() { c.abort(); }, prazo || 45000);
    return fetch('https://script.google.com/macros/s/' + link + '/exec', { method: 'POST', body: JSON.stringify({ f: f, a: a }), credentials: 'omit', signal: c.signal })
      .then(function(r) { return r.json(); })
      .then(function(j) { clearTimeout(t); return j; }, function() { clearTimeout(t); var e = new Error('Sem sinal'); e.rede = true; throw e; })
      .then(function(j) { if (j.e) throw new Error(j.e); return j.r; });
  }

  // Manda o que está esperando. Devolve quantos continuam sem sinal
  function enviar() {
    function rodar() {
      return Promise.all([lerLink(), todos()]).then(function(v) {
        var link = v[0], falta = 0, p = Promise.resolve();
        v[1].forEach(function(it) {
          if (it.estado === 'enviado') { if (Date.now() - it.enviadoEm > 3 * DIA) p = p.then(function() { return tirar(it.chave); }); return; }
          if (it.estado !== 'espera') return;
          p = p.then(function() {
            if (falta || !link) { falta++; return; }
            return chamar(link, 'salvarTurnoCompleto', [it.payload], 90000).then(function(r) {
              if (r && r.sucesso) { it.estado = 'enviado'; it.id = r.numero || r.idRegistro; it.hora = r.hora; it.enviadoEm = Date.now(); it.cab = it.payload.cabecalho; delete it.payload; }
              else if (r && r.duplicado) { it.estado = 'duplicado'; it.recado = r.mensagem; }
              else if (r && /^Outro turno/.test(r.mensagem)) { falta++; return; }
              else { it.estado = 'recusado'; it.recado = (r && r.mensagem) || 'A planilha não aceitou.'; }
              // Se a pessoa abriu para corrigir enquanto enviava, não volta para a fila
              return ler(it.chave).then(function(x) { if (x) return por(it); });
            }, function(e) {
              if (e.rede) { falta++; return; }
              it.estado = 'recusado'; it.recado = String(e.message || e);
              return por(it);
            });
          });
        });
        return p.then(function() { return falta; });
      });
    }
    // Página e segundo plano nunca enviam ao mesmo tempo
    return navigator.locks ? navigator.locks.request('ph-turno-fila', { ifAvailable: true }, function(l) { return l ? rodar() : -1; }) : rodar();
  }
  return { por: por, tirar: tirar, ler: ler, todos: todos, guardarLink: guardarLink, lerLink: lerLink, chamar: chamar, enviar: enviar };
})();
