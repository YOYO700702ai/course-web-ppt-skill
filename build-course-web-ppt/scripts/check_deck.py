#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""檢查動態網頁簡報的結構（不需要瀏覽器，只用 Python 內建功能）。

用法：
    python check_deck.py 路徑/index.html
    python check_deck.py 路徑/index.html --stats    # 另外印出每頁字數、步數，找最擠的頁

它看得到的：每頁有沒有講稿、有沒有殘留的模板範例頁、圖片檔在不在、
提示詞框和選項有沒有接好、標題和內文是不是太長。
它看不到的：內容有沒有超出畫面。那要開瀏覽器，在網址後面加 ?check。
"""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

# 門檻是照一份實際上過課、135 頁的簡報定的：超過代表比那份裡最擠的頁還擠
MAX_TITLE = 30        # 標題字數
MAX_TEXT = 260        # 一頁畫面上的字數（不算講稿、提示詞、圖解裡的字）
MAX_STEPS = 8         # 一頁逐步出現的步數


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent = tag, dict(attrs), parent
        self.children, self.line = [], 0

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def has(self, cls):
        return cls in self.classes

    def walk(self):
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.walk()

    def find(self, test):
        return [n for n in self.walk() if test(n)]

    def text(self, skip=lambda n: False):
        parts = []
        for child in self.children:
            if isinstance(child, str):
                parts.append(child)
            elif not skip(child):
                parts.append(child.text(skip))
        return "".join(parts)

    def inside(self, test):
        node = self.parent
        while node is not None:
            if test(node):
                return True
            node = node.parent
        return False


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", [], None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        node.line = self.getpos()[0]
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        node.line = self.getpos()[0]
        self.cur.children.append(node)

    def handle_endtag(self, tag):
        node = self.cur
        while node is not None and node.tag != tag:
            node = node.parent
        if node is not None and node.parent is not None:
            self.cur = node.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def is_local(url):
    url = (url or "").strip()
    return bool(url) and not url.startswith(("http://", "https://", "data:", "mailto:", "tel:", "#", "javascript:"))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    stats = "--stats" in sys.argv
    if len(args) != 1:
        print(__doc__)
        return 2
    path = Path(args[0])
    if path.is_dir():
        path = path / "index.html"
    if not path.is_file():
        print(f"找不到檔案：{path}")
        return 2
    base = path.parent
    source = path.read_text(encoding="utf-8")
    tree = Tree()
    tree.feed(source)
    root = tree.root

    errors, warnings, todo = [], [], []
    slides = root.find(lambda n: n.tag == "section" and n.has("slide"))
    if not slides:
        print("找不到任何一頁（<section class=\"slide\">）。這不是用模板做的簡報。")
        return 1

    # ── 整份 ──
    for what, test in [
        ("進度條 .progress-bar", lambda n: n.has("progress-bar")),
        ("頁碼 .counter", lambda n: n.has("counter")),
        ("上一頁按鈕 .nav-btn.prev", lambda n: n.has("nav-btn") and n.has("prev")),
        ("下一頁按鈕 .nav-btn.next", lambda n: n.has("nav-btn") and n.has("next")),
        ("目錄 .toc-list", lambda n: n.has("toc-list")),
        ("講稿面板 .notes-panel", lambda n: n.has("notes-panel")),
        ("<main class=\"deck\">", lambda n: n.tag == "main" and n.has("deck")),
    ]:
        if not root.find(test):
            errors.append(f"整份：少了{what}，模板的控制列被刪掉了")
    if "function startDeck" not in source:
        errors.append("整份：少了模板的程式（function startDeck），翻頁會壞掉")
    if not root.find(lambda n: n.tag == "title" and n.text().strip() not in ("", "課程名稱")):
        warnings.append("整份：<title> 還沒換成課名")
    readbar = root.find(lambda n: n.has("readbar"))
    if readbar and "課程名稱" in readbar[0].text():
        warnings.append("整份：閱讀模式上方的標題（.readbar .title）還沒換成課名")

    ids = {}
    for node in root.find(lambda n: "id" in n.attrs):
        ids.setdefault(node.attrs["id"], []).append(node.line)
    for name, where in ids.items():
        if len(where) > 1:
            errors.append(f"整份：id「{name}」重複了 {len(where)} 次（第 {'、'.join(map(str, where))} 行），頁籤和箭頭會接錯")

    covers = [s for s in slides if s.has("cover")]
    if len(covers) != 1:
        warnings.append(f"整份：封面頁（class 有 cover）有 {len(covers)} 頁，應該只有 1 頁")
    if not [s for s in slides if s.attrs.get("data-toc")]:
        warnings.append("整份：沒有任何一頁寫 data-toc，目錄會是空的")

    slot_keys = {n.attrs.get("data-slot") for n in root.find(lambda n: n.has("slot"))}
    pick_keys = {n.attrs.get("data-key") for n in root.find(lambda n: n.has("pick-row"))}
    for key in sorted(k for k in pick_keys - slot_keys if k):
        errors.append(f"整份：選項 data-key=\"{key}\" 沒有對應的空格（提示詞裡要有 class=\"slot\" data-slot=\"{key}\"）")
    for key in sorted(k for k in slot_keys - pick_keys if k):
        errors.append(f"整份：空格 data-slot=\"{key}\" 沒有對應的選項（要有 class=\"pick-row\" data-key=\"{key}\"）")

    # ── 每一頁 ──
    hidden = lambda n: n.has("notes") or n.has("sr-only") or n.has("sr-copy") or n.tag in ("svg", "script", "style")
    rows = []
    page = 0
    for slide in slides:
        optional = "data-optional-img" in slide.attrs
        if not optional:
            page += 1
        tag = f"第 {page} 頁" if not optional else "有圖才出現的頁"
        title_nodes = slide.find(lambda n: n.tag in ("h1", "h2"))
        title = title_nodes[0].text().strip() if title_nodes else ""
        tag = f"{tag}「{title[:14]}」" if title else tag

        if "data-sample" in slide.attrs:
            errors.append(f"{tag}：還是模板的範例頁（data-sample），要換成課程內容或刪掉")
        if not slide.find(lambda n: n.has("wrap")):
            errors.append(f"{tag}：內容沒有包在 <div class=\"wrap\"> 裡，版面會跑掉")
        notes = slide.find(lambda n: n.tag == "aside" and n.has("notes"))
        if not notes or not notes[0].text().strip():
            errors.append(f"{tag}：沒有講稿（<aside class=\"notes\">）")
        if not slide.attrs.get("data-section"):
            errors.append(f"{tag}：沒有 data-section，控制列不知道現在是哪一段")
        if not title_nodes:
            warnings.append(f"{tag}：沒有標題（h1 或 h2）；整頁圖片也要放一個 class=\"sr-only\" 的 h2")
        elif len(title) > MAX_TITLE and not title_nodes[0].has("sr-only"):
            warnings.append(f"{tag}：標題有 {len(title)} 個字，超過 {MAX_TITLE} 會擠成三行，縮短它")
        if slide.has("chapter") and not slide.attrs.get("data-toc"):
            warnings.append(f"{tag}：段落開頭頁沒有 data-toc，不會出現在目錄")

        for prompt in slide.find(lambda n: n.has("prompt")):
            if not prompt.find(lambda n: n.has("prompt-text")):
                errors.append(f"{tag}：提示詞框裡沒有 class=\"prompt-text\"，複製鈕會找不到字")
            if not prompt.find(lambda n: n.tag == "button" and n.has("copy")):
                warnings.append(f"{tag}：提示詞框沒有複製鈕")
            if "data-practice" in slide.attrs and (prompt.has("fragment") or prompt.inside(lambda n: n.has("fragment"))):
                warnings.append(f"{tag}：練習頁的提示詞框設成逐步出現了，學員翻到這頁會看不到，拿掉 fragment")
        for slot in slide.find(lambda n: n.has("slot")):
            if (slot.attrs.get("data-default") or "") != slot.text():
                errors.append(f"{tag}：空格 data-slot=\"{slot.attrs.get('data-slot')}\" 的 data-default 跟框裡的字不一樣，取消選擇時會換錯")
        for tab in slide.find(lambda n: n.attrs.get("role") == "tab"):
            target = tab.attrs.get("aria-controls")
            if not target or target not in ids:
                errors.append(f"{tag}：頁籤的 aria-controls=\"{target}\" 找不到對應的面板 id")
        for svg in slide.find(lambda n: n.tag == "svg" and n.has("dia")):
            if svg.attrs.get("role") != "img" or not (svg.attrs.get("aria-label") or "").strip():
                warnings.append(f"{tag}：圖解少了 role=\"img\" 和 aria-label（用一句話寫出這張圖在說什麼）")
            for line in svg.find(lambda n: n.has("draw")):
                if "pathlength" not in line.attrs:
                    errors.append(f"{tag}：圖解裡 class 有 draw 的線沒有 pathLength=\"100\"，線會斷斷續續")
        for img in slide.find(lambda n: n.tag == "img"):
            src = img.attrs.get("src") or ""
            if is_local(src) and not (base / unquote(src)).is_file():
                errors.append(f"{tag}：找不到圖片 {src}")
            if not optional and not (img.attrs.get("alt") or "").strip():
                warnings.append(f"{tag}：圖片沒有 alt 文字說明")
        for link in slide.find(lambda n: n.tag == "a"):
            href = (link.attrs.get("href") or "").split("#")[0]
            if is_local(href) and not (base / unquote(href)).exists():
                errors.append(f"{tag}：連結指到的檔案不存在：{href}")
        for shot in slide.find(lambda n: n.has("shot") and n.attrs.get("data-src")):
            src = shot.attrs["data-src"]
            if not (base / unquote(src)).is_file():
                caption = shot.find(lambda n: n.tag == "span")
                todo.append(f"{src}　（{tag}：{caption[0].text().strip() if caption else ''}）")
        if optional and not (base / unquote(slide.attrs["data-optional-img"])).is_file():
            todo.append(f"{slide.attrs['data-optional-img']}　（沒有這張圖，這一頁不會出現）")

        steps = len(slide.find(lambda n: n.has("fragment")))
        if steps > MAX_STEPS:
            warnings.append(f"{tag}：逐步出現有 {steps} 步，超過 {MAX_STEPS} 步講師會按到煩，合併幾步或拆頁")
        visible = slide.text(lambda n: hidden(n) or n.has("prompt-text"))
        chars = len("".join(visible.split()))
        if chars > MAX_TEXT:
            warnings.append(f"{tag}：畫面上有 {chars} 個字（不算提示詞），太滿了，把說明移到講稿或拆頁")
        rows.append((page, chars, steps, len(title), title))

    # ── 報告 ──
    sections = []
    for slide in slides:
        name = slide.attrs.get("data-section")
        if name and name not in sections:
            sections.append(name)
    print(f"檔案：{path}")
    print(f"共 {page} 頁、{len(sections)} 段；練習頁 {len([s for s in slides if 'data-practice' in s.attrs])} 頁；"
          f"逐步出現共 {sum(r[2] for r in rows)} 步")
    if stats:
        print("\n最擠的 10 頁（頁碼｜畫面字數｜步數｜標題）")
        for row in sorted(rows, key=lambda r: -r[1])[:10]:
            print(f"  {row[0]:>3}｜{row[1]:>4}｜{row[2]:>2}｜{row[4][:24]}")
    if todo:
        print(f"\n待補的圖片 {len(todo)} 張（放進去就會自動顯示，不放也能播）")
        for line in todo:
            print(f"  - {line}")
    if warnings:
        print(f"\n提醒 {len(warnings)} 項（建議處理）")
        for line in warnings:
            print(f"  - {line}")
    if errors:
        print(f"\n錯誤 {len(errors)} 項（一定要修）")
        for line in errors:
            print(f"  - {line}")
        return 1
    print("\n結構檢查通過。接著開瀏覽器，網址後面加 ?check，看有沒有內容超出畫面。")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
