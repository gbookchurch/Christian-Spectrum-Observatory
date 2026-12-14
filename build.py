from pathlib import Path
import json,re,zipfile
p=Path(__file__).parent;old=p.parent/'spectrum_v018';s=(old/'template.html').read_text();raw=(old/'index.html').read_text()
art={}
for line in (p/'art.txt').read_text().splitlines():
 t,v=line.split('|');art.update({f'{t}-card-{i}':a.split() for i,a in enumerate(v.split(';'))})
assert len(art)==92,len(art)
d=json.loads((p/'deep.json').read_text());assert set(d)<=set(art)
js=(p/'art.js').read_text().replace('__ART_MAP__',json.dumps(art,ensure_ascii=False)).replace('__DEEP_MAP__',json.dumps(d,ensure_ascii=False))
mark='if(!imported)applyRoute();else updateRoute(\'replace\');render();';assert mark in s
s=s.replace(mark,js+'\n'+mark,1).replace('</head>','<style>'+ (p/'art.css').read_text()+'</style></head>',1).replace('一起聊聊信仰 · V0.18','一起聊聊信仰 · V0.19')
(p/'template.html').write_text(s)
for id,token in [('meta','__META__'),('data','__DATA__')]:
 m=re.search(fr'<script id="{id}" type="application/json">(.*?)</script>',raw,re.S);assert m and token in s;s=s.replace(token,m.group(1))
(p/'index.html').write_text(s);(p.parent/'christian-spectrum-data-v0.19.html').write_text(s)
(p/'README.md').write_text(f'''# V0.19 光譜之外・插畫與神學圖解\n\n在 V0.18 上增加 92 個詞條的語意配對向量插畫（共用圖形元件，非 92 張獨立手繪插畫），{len(d)} 組第一批神學圖解、狐狸與雞編輯對話，以及適用詞條的代表人物／著作和可查閱的延伸來源。保留原 92 篇文章、21 主題、15 頁、六種互動工具與原統計。圖解為簡化編輯示意，不代表互斥或歷史因果；資料尚未經專家審閱。\n\nindex.html 自包含；template.html 保留資料占位符；art.txt、deep.json、art.js、art.css 是本次增補原稿。build.py 依賴相鄰 spectrum_v018 的 template/index。尚未部署，自動更新暫緩。\n''')
with zipfile.ZipFile(p.parent/'christian-spectrum-data-v0.19.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['index.html','template.html','README.md','art.txt','deep.json','art.js','art.css','build.py']:z.write(p/f,f)
print(len(art),len(d),len(s))
