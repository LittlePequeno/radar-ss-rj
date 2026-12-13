/* Fila de aulas do curso (data/curso.json) + progresso local. Usado por estudos.html e foco.html */
window.Curso = (function(){
  const KEY = "radar-curso";
  const get = () => { try{ return JSON.parse(localStorage.getItem(KEY)) || {}; }catch(e){ return {}; } };
  const set = v => { try{ localStorage.setItem(KEY, JSON.stringify(v)); }catch(e){} };
  let data = null;
  async function load(){ if(!data){ data = await fetch("data/curso.json",{cache:"no-store"}).then(r=>r.json()); } return data; }
  const START = "2027-01-04";
  const iso = d => `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;
  const fila = d => { if(iso(d) < START) return null; const w = d.getDay(); return w>=1 && w<=4 ? "ss" : w===5 ? "pt" : w===6 ? "sab" : null; };
  const done = id => !!get()[id];
  function mark(id, ok){ const s = get(); if(ok) s[id] = new Date().toISOString().slice(0,10); else delete s[id]; set(s); }
  function pending(f){ return data ? data.blocos.filter(b=>b.fila===f && !done(b.id)) : []; }
  function next(f){ return pending(f)[0] || null; }
  function progress(f){ const all = data.blocos.filter(b=>!f || b.fila===f); const d = all.filter(b=>done(b.id)).length; return {done:d, total:all.length}; }
  const fast = min => Math.max(5, Math.round(min / (data ? data.velocidade : 1.5)));
  const fallback = { pt: {titulo:"Português: prova antiga", sub:"Questões de português do Banco de Provas"}, sab: {titulo:"Prova antiga cronometrada", sub:"Banco de Provas do curso, banca FGV de preferência"}, ss: {titulo:"Questões de revisão", sub:"Curso concluído: caderno de erros + questões"} };
  function hoje(d){
    if(iso(d) < START) return {fila:null, titulo:"Plano começa em 04/01", sub:"Até lá, folga. Se quiser adiantar, use a aba Curso.", bloco:null};
    const f = fila(d); if(!f) return {fila:null, titulo:"Folga", sub:"Domingo é descanso.", bloco:null};
    const b = next(f);
    if(!b) return Object.assign({fila:f, bloco:null}, fallback[f]);
    const a = b.aulas;
    const titulo = a.length === 1 ? a[0].aula : `${a[0].aula} + ${a.length-1}`;
    return {fila:f, bloco:b, titulo, sub:`Módulo ${a[0].mod} · ${a[0].modulo} · ≈${fast(b.min)} min em 1,5x`};
  }
  return {START, load, fila, done, mark, pending, next, progress, hoje, fast, get data(){ return data; }};
})();
