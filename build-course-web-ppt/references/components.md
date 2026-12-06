# 元件對照表

每種元件在 `assets/template.html` 裡都有一頁範例。用下表第三欄的名字搜尋 `data-sample="名字"`，複製那一頁的寫法，改成課程內容，再把 `data-sample` 拿掉。

## 目錄

1. 每一頁的外框
2. 什麼內容用什麼元件
3. 各元件的限制與變化
4. 沒有 Python 時的手動檢查清單

## 1. 每一頁的外框

```html
<section class="slide" data-section="03 設定與外掛" data-ch="03">
  <div class="wrap">
    <p class="kicker">小標：這一頁在講哪件事</p>
    <h2>標題寫結論</h2>
    …這一頁的元件…
    <p class="foot fragment">最下面補一句（可省略）</p>
  </div>
  <aside class="notes">講稿：完整的說明寫在這裡。</aside>
</section>
```

| 寫在 `<section>` 上 | 作用 | 什麼時候寫 |
|---|---|---|
| `class="slide"` | 一般頁 | 每頁都要。另有 `slide cover`（封面）、`slide chapter`（段落開頭）、`slide statement`（一句話）、`slide pic`（整頁圖片） |
| `data-section="03 設定與外掛"` | 左下角控制列顯示的段落名稱 | 每頁都要，同一段的頁寫一樣的字。位置很小，寫「段號＋十個字以內的短名」 |
| `data-ch="03"` | 右下角淡淡的大段號 | 有編號段落裡的一般頁。封面、段落開頭頁不寫；第一個段落開頭頁之前的頁（開場、提問）和結尾也不寫 |
| `data-toc="03 設定、外掛程式"` | 出現在目錄裡的名稱 | 封面、每個段落開頭頁、結尾。這裡寫完整的段名 |
| `data-practice` | 練習頁（有練習音樂時右上角出現開關） | 學員要動手做的頁 |
| `data-optional-img="img/00_QR.png"` | 這張圖存在才顯示這一頁 | 只用在上課前的 QR 頁 |
| `active` | 一開始顯示的頁 | 只有封面那一頁寫 `class="slide cover active"` |

每頁都要有 `<div class="wrap">` 和 `<aside class="notes">`。

## 2. 什麼內容用什麼元件

| 教學內容裡是這種東西 | 用這個 | `data-sample` |
|---|---|---|
| 課名 | 封面 | `cover` |
| 一個大段落的開頭 | 段落開頭頁 | `chapter` |
| 小標＋標題＋一兩句說明 | 一般頁的骨架 | `basic` |
| 一段的結論、一句提醒 | 一句話頁 | `statement` / `closing` |
| 開場調查、舉手題 | 提問卡 | `hands` |
| 兩到四個並列的東西（模式、工具、重點） | 卡片 | `cards` |
| 兩種做法、前後差異、可以／不可以 | 左右對照 | `vs` |
| 兩三樣東西照同樣的項目逐一比 | 對照表 | `matrix` |
| 三欄以上的整理 | 表格 | `tbl` |
| 名詞和解釋、把一段話拆開說明 | 名詞清單 | `terms` |
| 三到五個有先後的步驟 | 流程 | `flow` |
| 做完要自己核對的事 | 檢查點（`ul.checks`） | `flow`、`prompt` |
| 資料夾結構 | 樹狀圖＋說明框 | `split-tree` |
| 一個詞一項的清單 | 標籤 | `chips-settings` |
| 幾個開關要怎麼設、快速鍵 | 設定清單 | `chips-settings` |
| 要看實際的軟體畫面 | 截圖位置 | `shot` |
| 畫面上有幾個地方要認識 | 截圖位置＋說明框 | `split-shot` |
| 要學員貼上的文字、指令 | 提示詞框 | `prompt` |
| 提示詞裡有「擇一」的空格 | 可點選的選項＋帶空格的提示詞 | `picker`、`slot` |
| 一長串要帶走的網址或清單 | 標題旁的「全部複製」 | `copy-all` |
| 擇一看的版本（Windows／Mac、短版／完整版） | 頁籤 | `tabs` |
| 要現場打開的網站或作品 | 大連結 | `biglink` |
| 兩個東西各有什麼、誰碰得到誰 | 圖解：兩個框 | `dia-boxes` |
| 東西怎麼一步一步變出來、資料怎麼流動 | 圖解：箭頭流程 | `dia-flow` |
| 小圖解旁邊配說明 | 圖＋說明 | `duo` |
| 比多少、比長短 | 長條 | `bars` |
| 使用者給的整張大圖 | 整頁圖片 | `pic` |
| 上課前掃 QR 加群組 | 有圖才出現的頁 | `qr` |

一頁通常只用一個主要元件，下面可以再接一排檢查點或一句 `.foot`。

## 3. 各元件的限制與變化

**卡片 `.cards`**：`style="--n:3"` 是一排幾張，二到四張。每張是小標籤 `.k`、`h3`、一兩句 `p`。要強調的那一張加 `style="--edge:var(--accent2)"`，一頁最多強調一張。超過四個並列的東西改用表格。

**左右對照 `.vs`**：欄位 `.vs-col` 加 `good`（主色）或 `bad`（副色），不加是灰色。兩邊字數要接近。內容多時在 `.vs` 加 `tight`。

**對照表 `.matrix`**：每個 `td` 都要寫 `data-label="欄名"`，手機上表格會變直排，靠它顯示欄名。要強調的格子加 `class="em"`。

**對照表還是表格**：每一欄是一個被比較的東西、每一列是一個比較項目，用對照表（例如「甲方案／乙方案」各看價格、速度、限制）。每一列是一個東西、每一欄是它的一種資料，用表格（例如每列一種對象，欄位是「他想知道什麼」「用什麼格式」）。

**表格 `.tbl`**：最多五六列。列多時加 `dense`。要標出來的格子加 `class="now"`。

**流程 `.flow`**：`style="--n:4"` 是步數，三到五步；編號自動產生，不要自己打 1、2、3。字少時加 `big`。每步是 `b`（做什麼）加 `span`（補一句）。

**檢查點 `.checks`**：預設是「☐」開頭的核對事項。`checks same` 變成「＝」開頭的共同點；`checks steps` 變成帶編號的小步驟。

**說明框 `.callouts`**：每格是 `b` 加 `span`。加 `class="b"` 變副色，用來放結果或提醒。通常放在 `.split` 的右邊。

**分欄**：`.split` 左寬右窄，左邊放要看的東西（樹狀圖、截圖位置）；`.duo` 左邊放圖解。手機上都會自動變成上下排。

**截圖位置 `.shot`**：`data-src` 寫圖檔路徑，`figcaption` 裡三行依序是：誰操作（`b`）、要看什麼（`span`）、存檔提示（`code`）。圖要更寬加 `wide`，矮一點加 `short`。

**提示詞框 `.prompt`**：文字放在 `<span class="prompt-text">`，後面接 `<button class="copy" type="button">複製</button>`。框裡的換行和空格會照原樣顯示，所以**起始標籤後面直接接文字，不要為了排版縮排**。兩三行以上加 `long`，更長加 `xlong`。上面可以放一行 `.prompt-label` 說明怎麼用（例如「換掉［中括號］裡的字」）。

**選項 `.picker` 和空格 `.slot`**：`pick-row` 的 `data-key` 要和提示詞裡 `slot` 的 `data-slot` 相同；選項按鈕的 `data-value` 是要填進去的字；`slot` 的 `data-default` 要和它原本顯示的字完全一樣。選項頁和提示詞頁可以是不同的兩頁。學員沒選就複製，拿到的是教學內容原本帶［中括號］的文字，這是正常的。

**頁籤 `.tabs`**：每個頁籤的 `aria-controls` 對到面板的 `id`。整份簡報的 `id` 不能重複，有兩組頁籤時用不同的編號。第一個以外的頁籤加 `tabindex="-1"`，沒選到的面板加 `hidden`。

**整頁圖片 `.slide.pic`**：放一個 `class="sr-only"` 的 `h2` 當標題，圖片外面包連到原圖的連結（`target="_blank" rel="noopener"`），`img` 要寫 `alt`、`width`、`height`。圖檔用 PNG、JPG 或 WebP；SVG 檔本身要有寬高，不然這一頁會縮成一個點。

**重點變色**：`<span class="hl">重點</span>`，一頁最多一兩處。

**按鍵**：`<kbd>Ctrl</kbd> + <kbd>V</kbd>`。

**練習音樂**：把一個 mp3 放成 `assets/practice-music.mp3`，有 `data-practice` 的頁右上角就會出現開關，預設關、按了從頭播、換頁就停。沒有這個檔案開關不會出現。音樂檔要用使用者提供或確定可以用的。

## 4. 沒有 Python 時的手動檢查清單

- 沒有任何一頁還留著 `data-sample`。
- `<title>` 和 `.readbar .title` 換成課名了。
- 每頁都有 `.wrap`、`.notes`（有內容）、`data-section`。
- 只有一頁封面，而且 `active` 只寫在封面。
- 每個段落開頭頁都有 `data-toc`。
- 每個提示詞框都有 `.prompt-text` 和複製鈕；練習頁的提示詞框沒有設 `fragment`。
- 每個選項的 `data-key` 都找得到同名的 `data-slot`，反過來也是。
- 頁籤的 `aria-controls` 都對得到 `id`，整份沒有重複的 `id`。
- `img` 的檔案都在；截圖位置和 QR 的圖可以還沒有，但要列進 `img/截圖清單.txt`。
- 圖解都有 `role="img"` 和 `aria-label`；要畫線動畫的 `path` 有 `pathLength="100"`。
- 沒有一頁的標題超過三十個字，沒有一頁逐步出現超過八步。
