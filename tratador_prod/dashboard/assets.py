"""Assets estáticos injetados no index do Dash."""

SCRIPT_CALENDARIO_PT_BR = """<script>
(function(){
var M={january:"janeiro",february:"fevereiro",march:"março",april:"abril",may:"maio",june:"junho",july:"julho",august:"agosto",september:"setembro",october:"outubro",november:"novembro",december:"dezembro"};
var A={jan:"jan",feb:"fev",mar:"mar",apr:"abr",may:"mai",jun:"jun",jul:"jul",aug:"ago",sep:"set",oct:"out",nov:"nov",dec:"dez"};
function rep(map,s){
  Object.keys(map).forEach(function(k){
    s=s.replace(new RegExp("\\\\b"+k+"\\\\b","gi"),function(m){return map[m.toLowerCase()]||m;});
  });
  return s;
}
function troca(t){if(!t||t.length>140)return t;t=rep(M,t);t=rep(A,t);return t;}
function walk(r){if(!r)return;var w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT,null,false),n;
while(n=w.nextNode()){var p=n.parentNode;if(!p||!p.tagName)continue;if(/^(SCRIPT|STYLE)$/i.test(p.tagName))continue;var v=troca(n.nodeValue);if(v!==n.nodeValue)n.nodeValue=v;}}
var tm;function deb(){if(tm)clearTimeout(tm);tm=setTimeout(function(){walk(document.body);},60);}
new MutationObserver(deb).observe(document.body,{subtree:true,childList:true,characterData:true});
document.addEventListener("click",function(){setTimeout(deb,100);},{capture:true});
setTimeout(deb,500);
})();
</script>"""

CSS_FULLBLEED = """
    *, *::before, *::after { box-sizing: border-box; }
    html, body { margin: 0; padding: 0; width: 100%; max-width: 100vw; min-height: 100%; overflow-x: clip; }
    #react-entry-point, #_dash-app-content { width: 100%; max-width: 100%; min-height: 100vh; overflow-x: clip; }
    .dash-body {
      width: 100% !important; max-width: 100% !important; min-width: 0 !important;
      overflow-x: clip;
    }
    .dash-body label { display: block; font-size: 0.75rem; font-weight: 600; letter-spacing: 0.04em;
      text-transform: uppercase; color: #64748b; margin-bottom: 6px; }
    @media (max-width: 480px) {
      .dash-body label { font-size: 0.7rem; }
    }
    .dash-filtros-grid {
      display: grid;
      width: 100%;
      max-width: 100%;
      min-width: 0;
      grid-template-columns: repeat(auto-fit, minmax(min(100%, 200px), 1fr));
      gap: clamp(8px, 2.5vw, 16px);
    }
    @media (min-width: 1200px) {
      .dash-filtros-grid { grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
    }
    .dash-kpi-grid {
      display: grid;
      width: 100%;
      max-width: 100%;
      min-width: 0;
      grid-template-columns: repeat(auto-fit, minmax(min(100%, 120px), 1fr));
      gap: clamp(8px, 1.5vw, 16px);
    }
    @media (min-width: 640px) {
      .dash-kpi-grid { grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); }
    }
    .dash-graficos-grid {
      display: grid;
      width: 100%;
      max-width: 100%;
      min-width: 0;
      grid-template-columns: 1fr;
      gap: clamp(12px, 2.5vw, 24px);
      align-items: start;
    }
    @media (min-width: 700px) {
      .dash-graficos-grid {
        grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr));
      }
    }
    @media (min-width: 1100px) {
      .dash-graficos-grid {
        grid-template-columns: repeat(auto-fit, minmax(min(100%, 400px), 1fr));
      }
    }
    .dash-filter-card {
      background: #fff; border: 1px solid #e2e8f0; border-radius: 12px;
      padding: 14px 16px; box-shadow: 0 1px 2px rgba(15,23,42,0.05);
      overflow: visible !important; position: relative; z-index: 1;
    }
    .dash-filter-card:has(.Select--is-open) { z-index: 10020; }
    #filtro-posto .Select-menu-outer, #filtro-operador .Select-menu-outer,
    #filtro-posto .Select__menu, #filtro-operador .Select__menu {
      z-index: 10030 !important;
    }
    #filtro-posto [class*="menu"], #filtro-operador [class*="menu"] {
      z-index: 10030 !important;
    }
    .dash-filter-card .dash-dropdown { width: 100%; }
    .dash-filter-card .Select-control,
    .dash-filter-card [class*="-control"] {
      min-height: 44px !important;
      border-radius: 10px !important;
      border-color: #cbd5e1 !important;
      box-shadow: none !important;
    }
    #filtro-posto .Select-menu-outer,
    #filtro-operador .Select-menu-outer {
      width: 100% !important;
      min-width: 100% !important;
      max-width: none !important;
      margin-top: 4px !important;
      border-radius: 10px !important;
      border: 1px solid #e2e8f0 !important;
      box-shadow: 0 10px 40px rgba(15,23,42,0.12) !important;
    }
    .dash-filter-card .Select-input input,
    .dash-filter-card input[type="text"],
    .dash-filter-card input[type="time"] {
      width: 100% !important;
      font-size: 15px !important;
      padding: 10px 12px !important;
      box-sizing: border-box !important;
      min-height: 44px !important;
      border-radius: 10px !important;
      border: 1px solid #cbd5e1 !important;
    }
    .dash-filter-card .VirtualizedSelectMenu,
    .dash-filter-card .Select-menu {
      max-height: min(360px, 45vh) !important;
    }
    .dash-filter-card .dash-datepicker { max-width: 100%; }
    .dash-filter-card .DateInput { max-width: 100%; }
    .grafico-card {
      width: 100%;
      max-width: 100%;
      min-width: 0;
      box-sizing: border-box;
      border-radius: 14px;
      border: 1px solid #e2e8f0;
      background: #fff;
      box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
      padding: clamp(8px, 2vw, 12px) clamp(6px, 1.5vw, 10px) clamp(12px, 2vw, 16px);
      overflow: visible;
    }
    .grafico-card .dash-graph {
      width: 100% !important;
      max-width: 100% !important;
      min-width: 0 !important;
    }
    .grafico-plot-fill {
      width: 100% !important;
      max-width: 100% !important;
      min-width: 0 !important;
      height: clamp(240px, 52vmin, 440px) !important;
      min-height: 220px !important;
    }
    @media (max-height: 500px) {
      .grafico-plot-fill { height: clamp(200px, 42vh, 360px) !important; }
    }
    .grafico-scroll-body {
      scrollbar-width: thin;
      scrollbar-color: #cbd5e1 #f8fafc;
      border-radius: 0 0 10px 10px;
      height: clamp(240px, 52vmin, 430px) !important;
      max-height: clamp(240px, 52vmin, 430px) !important;
    }
    @media (max-height: 500px) {
      .grafico-scroll-body {
        height: clamp(200px, 42vh, 380px) !important;
        max-height: clamp(200px, 42vh, 380px) !important;
      }
    }
    .grafico-scroll-body::-webkit-scrollbar { width: 6px; }
    .grafico-scroll-body::-webkit-scrollbar-track { background: #f8fafc; border-radius: 4px; }
    .grafico-scroll-body::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 4px; }
    .grafico-scroll-body::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
    """
