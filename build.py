from pathlib import Path
import re
p=Path(__file__).parent
s=(p/'base-template.html').read_text();raw=(p/'index.html').read_text() if (p/'index.html').exists() else (p.parent/'christian-spectrum-data-v0.21.html').read_text()
marker="if(!imported)applyRoute();else updateRoute('replace');render();";assert s.count(marker)==1
s=s.replace(marker,(p/'studies.js').read_text()+'\n'+(p/'upgrade.js').read_text()+'\n'+marker).replace('</head>','<style>'+(p/'style.css').read_text()+'</style></head>',1).replace('一起聊聊信仰 · V0.21','一起聊聊信仰 · V0.22')
(p/'template.html').write_text(s)
for id,t in [('meta','__META__'),('data','__DATA__')]:
 m=re.search(fr'<script id="{id}" type="application/json">(.*?)</script>',raw,re.S);assert m and t in s;s=s.replace(t,m.group(1))
(p/'index.html').write_text(s)
(p.parent/'christian-spectrum-data-v0.22.html').write_text(s)
