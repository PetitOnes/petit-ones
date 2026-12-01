"""しおり・マーカー・線を見る(scripts/reading_marks.py)のテスト"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import reading_marks as rm  # noqa: E402


def _house(tmp_path: Path) -> Path:
    lib = tmp_path / "library"
    (lib / "aki").mkdir(parents=True)
    (lib / "やまのはなし_だれか.txt").write_text("一行目のぶんしょうです。\n\n三行目は𠮷野のはなし。\n四行目。\n", encoding="utf-8")
    (lib / "aki" / "じぶんの_本.txt").write_text("ひとつめ\nふたつめ\n", encoding="utf-8")
    (lib / "aki" / ".bookmarks.json").write_text(json.dumps({
        "shared/やまのはなし_だれか.txt": 2,
        "_finished": {"じぶんの_本.txt": "2026/12/01"},
        "_marks": {"shared/やまのはなし_だれか.txt": [[0, 4, 9], [2, 4, 12, "u"], [3, 0, 2, "u"], [99, 0, 3]],
                   "../../etc/passwd": [[0, 0, 3]]},
    }, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_hidden_until_shared(tmp_path):
    base = _house(tmp_path)
    assert rm.cmd_list(base) == "見せている人はいない"
    assert rm.cmd_show("aki", base=base) == "aki は見せていない"
    rm.set_shared("aki", True, base)
    assert rm.sharing_people(base) == ["aki"]
    rm.set_shared("aki", False, base)
    assert rm.sharing_people(base) == []


def test_show_text(tmp_path):
    base = _house(tmp_path)
    rm.set_shared("aki", True, base)
    out = rm.cmd_show("aki", base=base)
    assert "『やまのはなし_だれか』: しおり 3 行目(全 5 行)、マーカー 1、線 2" in out
    assert "🔖 3 行目: 三行目は𠮷野のはなし。" in out
    assert "🖍 1 行目: 「ぶんしょう」" in out
    # 𠮷 は画面では 2 つに数えられている。行をまたいだ線は 1 つの文になる
    assert "＿ 3 行目: 「𠮷野のはなし。四行」" in out
    assert "『じぶんの_本』(じぶんの本): 読了 2026/12/01" in out
    assert "100 行目" not in out   # 本に無い行のものは出さない
    assert "passwd" not in out and ".." not in out


def test_list_and_filter(tmp_path):
    base = _house(tmp_path)
    rm.set_shared("aki", True, base)
    out = rm.cmd_list(base)
    assert out.startswith("aki(aki):") and "マーカー 1、線 2" in out
    assert rm.cmd_show("aki", "じぶん", base).startswith("『じぶんの_本』")
    assert rm.cmd_show("aki", "無い本", base) == "その本には何も付いていない"
