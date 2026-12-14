from pathlib import Path
import re,json,zipfile
p=Path(__file__).parent; old=p.parent/'spectrum_v017'; s=(old/'template.html').read_text();raw=(old/'index.html').read_text()
d={}
for line in (p/'examples.txt').read_text().splitlines():
 t,i,e,q=line.split('|');d[f'{t}-card-{i}']=[e,q]
assert len(d)==92
for line in (p/'context.txt').read_text().splitlines():
 t,i,context=line.split('|');d[f'{t}-card-{i}'].append(context)
assert all(len(v)==3 for v in d.values())
mark="if(!imported)applyRoute();else updateRoute('replace');render();"
assert mark in s
s=s.replace(mark,'const EDDETAIL='+json.dumps(d,ensure_ascii=False)+';\n'+(p/'editorial.js').read_text()+'\n'+mark,1)
s=s.replace('一起聊聊信仰 · V0.15','一起聊聊信仰 · V0.18')
s=s.replace('</head>','<style>'+ (p/'editorial.css').read_text()+'</style></head>',1)
(p/'template.html').write_text(s)
for id,token in [('meta','__META__'),('data','__DATA__')]:
 m=re.search(fr'<script id="{id}" type="application/json">(.*?)</script>',raw,re.S);assert m and token in s;s=s.replace(token,m.group(1))
(p/'index.html').write_text(s);(p.parent/'christian-spectrum-data-v0.18.html').write_text(s)
(p/'README.md').write_text('''# V0.18 光譜之外 — 編輯式知識百科\n\n純白底、六大主題分類、21 個主題、92 個獨立詞條。新增 92 段脈絡、92 則編輯情境及 92 道思考題，保留原詞條文字、六個互動工具與原始統計。主題參考資料不等同逐條學術引文，未經專家審閱。獨立 hash 詞條路由可供部署後分享；目前尚未部署。\n\nindex.html 為自包含網站，template.html 保留資料占位符，editorial.js/css 與 examples.txt 是本次增補原稿，build.py 使用 V0.17 的 template/index。自動更新暫緩。\n''')
with zipfile.ZipFile(p.parent/'christian-spectrum-data-v0.18.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['index.html','template.html','README.md','editorial.js','editorial.css','examples.txt','context.txt','build.py']:z.write(p/f,f)
print(len(s))
