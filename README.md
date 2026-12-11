# 教會小本本｜基督徒光譜觀測站 v0.1

## 先看網站
直接用 Chrome、Safari 或 Edge 開啟 `index.html`。不需伺服器或額外套件，圖表、選單與搜尋都能離線執行。右上角測驗連結需要網路。

## 部署 GitHub Pages
1. 建立獨立的 `christian-spectrum-data` repository（避免覆蓋原有測驗）。
2. 將 `index.html` 上傳到 main 分支的根目錄。它已內嵌所有需要公開的彙整數據與題目。
3. 在 repository Settings → Pages 選擇 Deploy from a branch → main → /(root)，儲存。
4. 部署成功後，網址應為 `https://gbookchurch.github.io/christian-spectrum-data/`（前提是 repository 由該帳號建立）。
5. 可在原測驗首頁或結果頁新增連結指向新網站。這次未修改原測驗 HTML。

**切勿上傳原始 Excel 或包含原始填答的試算表到公開 repository。** 部署只需要 index.html。其餘檔案建議留在本機管理。

## 更新數據（本機）
安裝 Python 3 與 openpyxl：`python -m pip install openpyxl`。
將新版 Excel 放在私人資料夾，執行：

```sh
python build_data.py /path/to/基督徒光譜.xlsx
```

程式使用 Excel 內第一個含「時間」標題及有效時間列的工作表；更新 `stats.json` 與 `index.html`。核對時間、總數、分類、計分檢查和網站顯示後，重新上傳 index.html。`template.html` 是版型；`quiz-meta.json` 是由原測驗擷取的題目、分類、色彩（不含收件 API）。如果測驗日後改版，請先同步更新 metadata 和欄位對照，再重新審視歷史資料可比性。

## 目前功能
七頁：數據總覽、六大光譜、群體觀測、雙群體比較（含逐題）、57 題解析、信仰價值、資料與方法。可選 20 個達門檻教會背景群體及 6 個信主年資群體。以 18,684 筆資料、2026-10-19 至 2026-12-11 的快照開發；未刪除可能的重複或測試紀錄。五個數值軸依現版題目重新計分核對，未發現分數或分類不一致。沒有題目版本歷史，不能確認每題文字歷來未修改。

## 公開前注意
聚合輸出，不包含原始列、精確時間、識別碼或收件 API。背景群體至少 30 份；非零且少於 30 的細項採隱藏與補充隱藏。此規則不等於正式匿名化保證，跨表差分仍可能造成揭露；公開前需審查資料使用同意範圍與交叉推算風險。所有結果是自願測驗樣本，不代表母體。未串接 Google Sheets、未設定 GitHub Actions，未正式部署。未製作個人結果串接及雙軸熱力圖。

## 檔案清單
- index.html：可離線預覽及部署的完整網站。
- template.html：網站源碼模板。
- quiz-meta.json：原題目、分類及色彩。
- stats.json：彙整統計資料。
- build_data.py：本機重建統計資料和網站的工具。
