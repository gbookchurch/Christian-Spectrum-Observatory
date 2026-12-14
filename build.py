from pathlib import Path
import re,zipfile
p=Path(__file__).parent
s=(p/'base-template.html').read_text();raw=(p/'index.html').read_text()
js=(p/'visuals.js').read_text()+'\n'+(p/'explore.js').read_text().replace('__PEOPLE__',(p/'people.json').read_text()).replace('__BOARDS__',(p/'boards.json').read_text())
mark='if(!imported)applyRoute();else updateRoute(\'replace\');render();';assert mark in s
s=s.replace(mark,js+'\n'+mark,1).replace('</head>','<style>'+ (p/'style.css').read_text()+'</style></head>',1).replace('一起聊聊信仰 · V0.19','一起聊聊信仰 · V0.20')
(p/'template.html').write_text(s)
for id,token in [('meta','__META__'),('data','__DATA__')]:
 m=re.search(fr'<script id="{id}" type="application/json">(.*?)</script>',raw,re.S);assert m and token in s;s=s.replace(token,m.group(1))
(p/'index.html').write_text(s)
