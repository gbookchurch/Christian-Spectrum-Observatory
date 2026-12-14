from pathlib import Path
import re,zipfile
p=Path(__file__).parent; old=p.parent/'spectrum_v016'; s=(old/'template.html').read_text(); raw=(old/'index.html').read_text()
assert '<section class="lib-index"' in s
s=s.replace('<section class="lib-index"','${knowledgeAtlas()}<section class="lib-index"',1)
# Functions and cards initialized before first render.
mark='if(!imported)applyRoute();else updateRoute(\'replace\');render();'
assert mark in s
s=s.replace(mark,(p/'knowledge.js').read_text()+'\n'+mark,1)
s=s.replace('</head>','<style>'+ (p/'knowledge.css').read_text()+'</style></head>',1)
s=s.replace('21 個主題，認識測驗之外的觀點。','21 個主題與六種互動知識玩法，認識測驗之外的觀點。',1)
(p/'template.html').write_text(s)
for id,token in [('meta','__META__'),('data','__DATA__')]:
 m=re.search(fr'<script id="{id}" type="application/json">(.*?)</script>',raw,re.S);assert m and token in s;s=s.replace(token,m.group(1))
(p/'index.html').write_text(s);(p.parent/'christian-spectrum-data-v0.17.html').write_text(s)
(p/'README.md').write_text('''# 光譜之外 V0.17 — 互動知識圖鑑

新增宗派演化樹（17個節點）、歷史時間軸（23個節點）、名詞關係地圖、名詞比較、每日名詞、PNG分享卡。沿用V0.16的92張名詞卡與21個主題。關係線分為編輯定義關係與同主題延伸，不代表統計。歷史為選擇性入門，非完整譜系；參考來源附在頁面。每日名詞依台灣日期輪替，不使用伺服器、不發送通知。兩款分享圖尺寸1080×1350與1080×1920。

index.html 是自包含網站；template.html 保留資料代入標記。knowledge.js/css 是新增功能原稿；build.py 需要上版 template/index。統計資料與原測驗未改。尚未部署、自動更新暫緩、未經神學專家逐條審閱。
''')
with zipfile.ZipFile(p.parent/'christian-spectrum-data-v0.17.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['index.html','template.html','README.md','knowledge.js','knowledge.css','build.py']:z.write(p/f,f)
print(len(s))
