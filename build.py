from pathlib import Path
import re,zipfile
p=Path(__file__).parent
s=(p/'base-template.html').read_text();raw=(p.parent/'christian-spectrum-data-v0.20.html').read_text() if (p.parent/'christian-spectrum-data-v0.20.html').exists() else (p/'index.html').read_text()
mark="if(!imported)applyRoute();else updateRoute('replace');render();";assert mark in s
s=s.replace(mark,(p/'upgrade.js').read_text()+'\n'+mark,1).replace('</head>','<style>'+(p/'style.css').read_text()+'</style></head>',1).replace('一起聊聊信仰 · V0.20','一起聊聊信仰 · V0.21')
(p/'template.html').write_text(s)
for id,token in [('meta','__META__'),('data','__DATA__')]:
 m=re.search(fr'<script id="{id}" type="application/json">(.*?)</script>',raw,re.S);assert m and token in s;s=s.replace(token,m.group(1))
(p/'index.html').write_text(s)
