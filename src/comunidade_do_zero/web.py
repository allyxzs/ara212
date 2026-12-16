"""Página: verde-escuro lima, mapa de membros em nós, rituais em cartões."""


def pagina() -> str:
    return """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 212 · Comunidade do Zero</title>
<style>
:root{--fundo:#0a1408;--vidro:rgba(163,230,53,.07);--borda:rgba(163,230,53,.3);
--lima:#a3e635;--texto:#ecfccb;--suave:#a3b18a;--alerta:#f87171}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(900px 500px at 10% -10%,#1a2e05,transparent),var(--fundo);
color:var(--texto);font-family:system-ui,sans-serif;padding:28px}
.wrap{max-width:1120px;margin:auto}
header{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap}
h1{font-size:40px;margin:4px 0}.sub{color:var(--suave)}
.pilulas{display:flex;gap:8px;flex-wrap:wrap}
.pilula{border:1px solid var(--borda);border-radius:999px;padding:7px 15px;color:var(--suave);background:var(--vidro);font-size:14px}
.pilula b{color:var(--lima)}
.grade{display:grid;grid-template-columns:1.25fr 1fr;gap:18px;margin-top:22px}
@media(max-width:860px){.grade{grid-template-columns:1fr}}
.cartao{background:var(--vidro);border:1px solid var(--borda);border-radius:24px;padding:22px;backdrop-filter:blur(8px)}
.rotulo{color:var(--suave);text-transform:uppercase;letter-spacing:.14em;font-size:12px}
.nota{font-size:72px;font-weight:800;color:var(--lima);line-height:1}
#mapa{width:100%;height:auto}
.rituais{display:grid;gap:12px;margin-top:12px}
.ritual{border:1px solid var(--borda);border-radius:18px;padding:16px;background:rgba(20,36,10,.65)}
.ritual.atrasado{border-color:var(--alerta)}
.ritual b{font-size:18px}.ritual .quando{color:var(--lima);margin-top:4px}
.ritual.atrasado .quando{color:var(--alerta)}
.semanas{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:12px}
@media(max-width:860px){.semanas{grid-template-columns:1fr 1fr}}
.semana{border:1px solid var(--borda);border-radius:18px;padding:16px;background:rgba(20,36,10,.5)}
.semana ul{padding-left:18px;margin:8px 0 0}
textarea{width:100%;min-height:140px;background:#0d1a06;color:var(--texto);border:1px solid var(--borda);
border-radius:14px;padding:12px;font-family:monospace}
button{background:linear-gradient(120deg,#65a30d,var(--lima));border:0;border-radius:999px;
padding:11px 22px;font-weight:700;cursor:pointer;color:#14240a}
li{color:var(--suave);line-height:1.55}
</style></head><body><div class="wrap">
<header><div><div class="rotulo">ARA 212 · local e privado · 127.0.0.1:2120</div>
<h1>Comunidade do Zero</h1><div class="sub">Criar e cuidar de um grupo em torno de um tema — com ritmo, papéis e acolhimento.</div></div>
<nav class="pilulas" id="pilulas"></nav></header>
<div class="grade">
<section class="cartao"><div class="rotulo">Mapa de membros</div>
<div class="sub" id="tema"></div><svg id="mapa" viewBox="0 0 640 560" role="img" aria-label="Mapa de membros em nós"></svg>
<div class="sub">Nós lima = ativos · cinza = inativos · linhas tracejadas = interesse em comum</div></section>
<section class="cartao"><div class="rotulo">Saúde da comunidade</div><div class="nota" id="nota">–</div>
<p class="sub" id="resumo"></p>
<div class="rotulo" style="margin-top:18px">Rituais</div><div class="rituais" id="rituais"></div>
<h3>Alertas</h3><ul id="alertas"></ul></section>
</div>
<section class="cartao" style="margin-top:18px"><div class="rotulo">Plano dos primeiros 30 dias</div>
<div class="semanas" id="semanas"></div>
<h3>Sugestões</h3><ol id="sugestoes"></ol></section>
<section class="cartao" style="margin-top:18px"><div class="rotulo">Analisar a sua comunidade (JSON, fica nesta máquina)</div>
<textarea id="entrada"></textarea><p><button id="analisar">Analisar comunidade</button>
<span class="sub" id="erro"></span></p></section>
</div>
<script>
const $=id=>document.getElementById(id);
function mapa(a){
  const cx=320,cy=280,r=205,m=a.membros;
  const pos=m.map((membro,i)=>{const ang=-Math.PI/2+2*Math.PI*i/Math.max(1,m.length);
    return {x:cx+r*Math.cos(ang),y:cy+r*Math.sin(ang),membro};});
  let s='';
  pos.forEach(p=>{s+='<line x1="'+cx+'" y1="'+cy+'" x2="'+p.x+'" y2="'+p.y+'" stroke="#365314" stroke-width="2"/>';});
  for(let i=0;i<pos.length;i++)for(let j=i+1;j<pos.length;j++){
    if(pos[i].membro.interesses.some(x=>pos[j].membro.interesses.includes(x)))
      s+='<line x1="'+pos[i].x+'" y1="'+pos[i].y+'" x2="'+pos[j].x+'" y2="'+pos[j].y+'" stroke="#4d7c0f" stroke-dasharray="4 5"/>';}
  s+='<circle cx="'+cx+'" cy="'+cy+'" r="48" fill="#1a2e05" stroke="#a3e635" stroke-width="3"/>'
    +'<text x="'+cx+'" y="'+(cy+13)+'" text-anchor="middle" font-size="36" font-weight="bold" fill="#a3e635">'+a.nota+'</text>';
  pos.forEach(p=>{const cor=p.membro.ativo?'#a3e635':'#57534e';
    s+='<circle cx="'+p.x+'" cy="'+p.y+'" r="29" fill="#14240a" stroke="'+cor+'" stroke-width="3"/>'
      +'<text x="'+p.x+'" y="'+(p.y+8)+'" text-anchor="middle" font-size="21" font-weight="bold" fill="'+cor+'">'+p.membro.nome[0]+'</text>'
      +'<text x="'+p.x+'" y="'+(p.y+52)+'" text-anchor="middle" font-size="15" fill="#d9f99d">'+p.membro.nome.split(' ')[0]+'</text>'
      +'<text x="'+p.x+'" y="'+(p.y+70)+'" text-anchor="middle" font-size="12" fill="#a3b18a">'+(p.membro.papel||'sem papel')+'</text>';});
  $('mapa').innerHTML=s;
}
function mostrar(a){
  $('tema').textContent=a.tema+(a.objetivo?' — '+a.objetivo:'');
  $('nota').textContent=a.nota;
  $('resumo').textContent=a.membros_ativos+'/'+a.total_membros+' membros ativos ('+a.atividade
    +'%) · rituais em dia '+a.rituais_em_dia+'% · papéis: '
    +Object.entries(a.cobertura_papeis).map(([p,ok])=>p+(ok?' ✓':' ✗')).join(', ');
  $('pilulas').innerHTML=a.clusters.map(c=>'<span class="pilula"><b>'+c.interesse+'</b> · '+c.membros+'</span>').join('');
  mapa(a);
  $('rituais').innerHTML=a.rituais.map(r=>'<article class="ritual'+(r.em_dia?'':' atrasado')+'"><b>'+r.nome+'</b>'
    +'<div class="quando">a cada '+r.frequencia_dias+' dias · '+(r.em_dia?'próximo '+r.proxima_data:'atrasado há '+r.atrasado_dias+' dia(s)')+'</div></article>').join('')
    ||'<p class="sub">nenhum ritual definido</p>';
  $('semanas').innerHTML=a.plano_30_dias.map(s=>'<article class="semana"><div class="rotulo">Semana '+s.semana+'</div>'
    +'<b>'+s.foco+'</b><ul>'+s.acoes.map(x=>'<li>'+x+'</li>').join('')+'</ul></article>').join('');
  $('alertas').innerHTML=a.alertas.length?a.alertas.map(x=>'<li>'+x+'</li>').join(''):'<li>nenhum — casa em ordem</li>';
  $('sugestoes').innerHTML=a.sugestoes.map(s=>'<li>'+s+'</li>').join('');
}
fetch('/api/demo').then(r=>r.json()).then(a=>{mostrar(a);
  $('entrada').value=JSON.stringify({tema:a.tema,objetivo:a.objetivo,referencia:a.referencia,membros:a.membros,
    rituais:a.rituais.map(r=>({nome:r.nome,frequencia_dias:r.frequencia_dias,ultima_data:r.ultima_data})),regras:a.regras},null,2);});
$('analisar').onclick=async()=>{
  const r=await fetch('/api/analisar',{method:'POST',headers:{'Content-Type':'application/json'},body:$('entrada').value});
  const a=await r.json();
  if(!r.ok){$('erro').textContent=a.erro||'entrada inválida';return;}
  $('erro').textContent='';mostrar(a);};
</script></body></html>"""
