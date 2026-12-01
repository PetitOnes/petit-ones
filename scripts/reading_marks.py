#!/usr/bin/env python3
"""家の人が本のどこを読んでいるか: 📚 ライブラリの しおり・マーカー・線 を、文つきで見る。

ダッシュボードの 📚 ライブラリで、家の人は本に しおり をはさみ、文に マーカー や 線 をひける。
記録は人ごとに PETIT_DATA_DIR/library/<ユーザー名>/.bookmarks.json:

    {"shared/やまなし_宮沢賢治.txt": 12,                       # しおり(0 から数えた行)
     "_finished": {"shared/…": "2026/03/03"},                 # 読了の日
     "_marks": {"shared/…": [[行, はじめ, おわり], [行, はじめ, おわり, "u"]]}}   # マーカー。"u" は線

本の名前が shared/ で始まるものは みんなの本(library/ の直下。ぷちたちが読む本と同じ棚)、
ほかは じぶんの本(library/<ユーザー名>/)。

ぷちに見せるのは、その人が「見せる」にしたときだけ(2026-12-01 ありさん「マーカーもしおりも線を引くのもぷちにみえていいよ」)。
印は library/<ユーザー名>/.share.json の {"petit": true}。ライブラリの画面の下で切り替える。ここからは書かない。

使い方:
    python3 reading_marks.py list                       # 見せている人ごとに、本と しおり・マーカー・線 の数
    python3 reading_marks.py show <人> [本の名前の一部]   # しおりの行と、マーカー・線をひいた文
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

SHARED = "shared/"
BOOKMARK_HEAD = 60   # しおりの行は頭だけ見せる


def data_dir() -> Path:
    return Path(os.environ.get("PETIT_DATA_DIR") or Path.home() / "petit_claude")


def _json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def library_dir(base: Path | None = None) -> Path:
    return (base or data_dir()) / "library"


def share_path(user: str, base: Path | None = None) -> Path:
    return library_dir(base) / user / ".share.json"


def is_shared(user: str, base: Path | None = None) -> bool:
    d = _json(share_path(user, base), {})
    return isinstance(d, dict) and d.get("petit") is True


def set_shared(user: str, on: bool, base: Path | None = None) -> None:
    """ダッシュボードから呼ぶ(その人が自分で切り替える)"""
    p = share_path(user, base)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"petit": bool(on)}, ensure_ascii=False) + "\n", encoding="utf-8")


def sharing_people(base: Path | None = None) -> list[str]:
    root = library_dir(base)
    if not root.is_dir():
        return []
    return [d.name for d in sorted(root.iterdir()) if d.is_dir() and is_shared(d.name, base)]


def display_name(user: str, base: Path | None = None) -> str:
    people = _json((base or data_dir()) / "config" / "people.json", {})
    info = people.get(user) if isinstance(people, dict) else None
    if isinstance(info, dict) and info.get("name"):
        return str(info["name"])
    if user == os.getenv("COMPANION_ID", ""):
        return os.getenv("COMPANION_NAME", user)
    return user


def book_title(key: str) -> str:
    name = key[len(SHARED):] if key.startswith(SHARED) else key
    return name.rsplit(".", 1)[0]


def book_path(user: str, key: str, base: Path | None = None) -> Path | None:
    """本の置き場所。棚の外へ出る名前は None"""
    root = library_dir(base)
    name = key[len(SHARED):] if key.startswith(SHARED) else key
    if not name or "/" in name or "\\" in name or name.startswith("."):
        return None
    return (root / name) if key.startswith(SHARED) else (root / user / name)


def _lines(path: Path | None) -> list[str]:
    if path is None:
        return []
    try:
        return path.read_text(encoding="utf-8").split("\n")
    except (OSError, UnicodeDecodeError):
        return []


def _u16_slice(text: str, start: int, end: int) -> str:
    """画面(JavaScript)の文字の数え方(UTF-16)で切る。絵文字や一部の漢字は 2 つに数えられている"""
    raw = text.encode("utf-16-le")
    return raw[max(0, start) * 2: max(0, end) * 2].decode("utf-16-le", errors="ignore")


def books_of(user: str, base: Path | None = None) -> list[dict]:
    """その人が しおり・マーカー・線・読了 を付けた本。文つき"""
    data = _json(library_dir(base) / user / ".bookmarks.json", {})
    if not isinstance(data, dict):
        return []
    finished = data.get("_finished") if isinstance(data.get("_finished"), dict) else {}
    marks = data.get("_marks") if isinstance(data.get("_marks"), dict) else {}
    keys = [k for k in data if not k.startswith("_")]
    keys += [k for k in list(marks) + list(finished) if k not in keys]
    out = []
    for key in keys:
        path = book_path(user, key, base)
        if path is None:
            continue
        lines = _lines(path)
        book = {"key": key, "title": book_title(key), "shared": key.startswith(SHARED), "finished": finished.get(key),
                "bookmark": None, "markers": [], "lines": [], "missing": not lines}
        line_no = data.get(key)
        if isinstance(line_no, int) and not isinstance(line_no, bool) and line_no >= 0:
            text = lines[line_no].strip() if line_no < len(lines) else ""
            book["bookmark"] = {"line": line_no + 1, "of": len(lines), "text": text[:BOOKMARK_HEAD] + ("…" if len(text) > BOOKMARK_HEAD else "")}
        for r in marks.get(key) or []:
            if not (isinstance(r, list) and len(r) >= 3 and all(isinstance(x, int) for x in r[:3])):
                continue
            kind = "lines" if len(r) > 3 and r[3] == "u" else "markers"
            if not lines:
                book[kind].append({"line": r[0] + 1, "text": "", "from_start": False, "to_end": False})
                continue
            text = _u16_slice(lines[r[0]], r[1], r[2]) if 0 <= r[0] < len(lines) else ""
            if not text:
                continue   # 本が入れ替わって、もう無い行・無い場所
            whole = len(lines[r[0]].encode("utf-16-le")) // 2
            book[kind].append({"line": r[0] + 1, "text": text, "from_start": r[1] <= 0, "to_end": r[2] >= whole})
        if book["bookmark"] or book["markers"] or book["lines"] or book["finished"]:
            out.append(book)
    return out


def _joined(items: list[dict]) -> list[dict]:
    """行をまたいでひいた所(行の終わりまで → 次の行の頭から)を 1 つの文にまとめる"""
    out: list[dict] = []
    for it in items:
        if out and it["line"] == out[-1]["last"] + 1 and out[-1]["open"] and it["from_start"]:
            out[-1]["text"] += it["text"]
            out[-1]["last"] = it["line"]
        else:
            out.append({"line": it["line"], "last": it["line"], "text": it["text"]})
        out[-1]["open"] = it["to_end"]
    return out


def summary_line(book: dict) -> str:
    bits = []
    if book["bookmark"]:
        bits.append(f"しおり {book['bookmark']['line']} 行目(全 {book['bookmark']['of']} 行)")
    if book["markers"]:
        bits.append(f"マーカー {len(book['markers'])}")
    if book["lines"]:
        bits.append(f"線 {len(book['lines'])}")
    if book["finished"]:
        bits.append(f"読了 {book['finished']}")
    return f"『{book['title']}』" + ("(じぶんの本)" if not book["shared"] else "") + ": " + "、".join(bits)


def cmd_list(base: Path | None = None) -> str:
    people = sharing_people(base)
    if not people:
        return "見せている人はいない"
    out = []
    for user in people:
        books = books_of(user, base)
        out.append(f"{display_name(user, base)}({user}):" + ("" if books else " まだ何も付けていない"))
        out += ["  " + summary_line(b) for b in books]
    return "\n".join(out)


def cmd_show(user: str, part: str = "", base: Path | None = None) -> str:
    if not is_shared(user, base):
        return f"{user} は見せていない"
    books = [b for b in books_of(user, base) if part in b["title"]]
    if not books:
        return "その本には何も付いていない" if part else "まだ何も付けていない"
    out = []
    for b in books:
        out.append(summary_line(b))
        if b["missing"]:
            out.append("  (本が棚に見つからない。文は出せない)")
            continue
        if b["bookmark"]:
            out.append(f"  🔖 {b['bookmark']['line']} 行目: {b['bookmark']['text']}")
        for label, key in (("🖍", "markers"), ("＿", "lines")):
            for it in _joined(b[key]):
                out.append(f"  {label} {it['line']} 行目: 「{it['text']}」")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description="家の人の しおり・マーカー・線 を見る")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sp = sub.add_parser("show")
    sp.add_argument("user")
    sp.add_argument("part", nargs="?", default="")
    args = ap.parse_args()
    print(cmd_list() if args.cmd == "list" else cmd_show(args.user, args.part))


if __name__ == "__main__":
    main()
