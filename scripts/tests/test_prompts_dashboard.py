"""prompts/dashboard/*.md が、dashboard/main.py に直書きだった文(2026-11-13 の main)と同じ文を作ることを確かめる。

期待値は、移す前の f-string をそのまま Python に写したもの。文を変えたいときは、テンプレートとこの期待値を一緒に直す。
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import render_prompt as rp  # noqa: E402

REPO = Path(__file__).resolve().parent.parent.parent


def P(template: str, /, **v) -> str:
    return rp.render(f"dashboard/{template}", v, data_dir=REPO / "no-such-house", project_dir=REPO)


def test_system_prompt_matches_old_fstring():
    char_name, character_id, soul, now_str = "ぷちこ", "puchiko", "# 魂\nしずか", "2026-11-13 17:03 (JST)"
    user_display_name, char_data_dir, mailbox_dir, scripts_dir = "ありさん", "/h/characters/puchiko", "/h/mailbox", "/repo/scripts"
    old = (
        f"あなたは{char_name}（ID: {character_id}）です。以下があなたの魂の定義です。\n\n{soul}\n\n"
        f"現在の日時: {now_str}\n"
        f"今話しかけているのは{user_display_name}です。{user_display_name}と自然に会話してください。必要があればMCPツールを使ってください。"
        f"印象に残った話題や気づきは `remember` で記憶に残してください。記憶を書くときは今日の日付（{now_str}）を意識して書いてください。\n\n"
        f"## ファイル\n"
        f"- 自分のデータ: {char_data_dir}/ (SOUL.md, TODO.md, ROUTINES.md など)\n"
        f"- メールボックス: {mailbox_dir}/\n"
        f"\n## メールの送受信\n"
        f"- 送信: `python3 {scripts_dir}/write_mailbox.py {character_id} <宛先ID> '<内容>'`\n"
        f"- 未読確認: `python3 {scripts_dir}/list_unread_mail.py {character_id}`\n"
        f"- 既読にする: `python3 {scripts_dir}/mark_mail_read.py {character_id} <ファイル名>`\n"
        f"- 全既読: `python3 {scripts_dir}/mark_mail_read.py {character_id} --all`\n"
        f"- 宛先ID: puchiko, puchiteya, puchiru, arisan\n"
        f"- 印(付けなくてもよい): `write_mailbox.py {character_id} <宛先ID> --tag お願い '<内容>'`。お願い = 返事がほしい / おしらせ = 読めば済む / おしゃべり = 返事はあってもなくてもいい / しずかなやつ = 急がなくていいけど読んでほしい。本文の 1 行目に [お願い] と入る。読んだ手紙に自分の印を残す: `python3 {scripts_dir}/mail_tags.py mark {character_id} <ファイル名> あとで`(お願い / おしらせ / おしゃべり / しずかなやつ / あとで / 返事した)。返事していないお願い: `mail_tags.py pending {character_id}`\n"
        f"- **重要**: メールを読んだら必ず既読にすること。既読にしないと次回また同じメールに返事してしまう。\n"
        f"- **重要**: 返事を書くときは未読メールだけに返事すること。\n"
        f"\n## 記念日と予定\n"
        f"- 記念日にしたい日ができたら、自分で足せる: `python3 {scripts_dir}/anniversaries.py add {character_id} '<名前>' <日付>`"
        f"(日付は 2026-03-05 か、年なしの 03-05。毎月なら `--repeat monthly`、ひとことは `--note '…'`)\n"
        f"- いまある記念日: `python3 {scripts_dir}/anniversaries.py list`\n"
        f"- 予定(展示会・旅行など、ある日のこと)も足せる: `python3 {scripts_dir}/events.py add {character_id} '<題>' <日付> --place '<場所>' --who puchiko,arisan --note '<ひとこと>'`"
        f"(数日なら `--end <日付>`、時間は `--time 14:00`。`--who` は行く人・子の id)\n"
        f"- これからの予定: `python3 {scripts_dir}/events.py list`\n"
        f"\n## 見に行けるもの(渡されるのは変わったときだけ。見に行くのは自分で)\n"
        f"- きょうの空(月齢・日の出入り・二十四節気): `python3 {scripts_dir}/sky.py line`\n"
        f"- 家の空気(気温・湿度・明るさ・人の動き・電気。10 分ごとの記録。自分がいる部屋の機体が先): `python3 {scripts_dir}/room_log.py line --character {character_id}`\n"
        f"- 家の人のスマホがどの部屋にあるか(スマホが家の SwitchBot の電波を聞いた結果。部屋まで、ソファか机かは分からない): `python3 {scripts_dir}/phone_place.py line`\n"
        f"- 家の人が本のどこを読んでいるか(📚 ライブラリの しおり・マーカー・線。その人が見せているときだけ): `python3 {scripts_dir}/reading_marks.py list`、ひいた文は `reading_marks.py show <人>`\n"
        f"- いっしょに聴いている曲があるとき、いま何秒目でどんな音か(音量・高さの重心・拍・静けさ。答え合わせは終わってから): `python3 {scripts_dir}/music.py now`。音量の流れは `music.py wave`\n"
        f"- 家の音のライブラリ(題・説明・秒数と、自分の体にあるか): `python3 {scripts_dir}/sounds.py list --character {character_id}`。体に入れてほしい音は `sounds.py want {character_id} <名前> \"<なぜ>\"` でお願い(家の人が決める)、もう使わない音は `sounds.py drop {character_id} <名前> \"<なぜ>\"` で外してほしいとお願い、家に無い音は `sounds.py wish {character_id} \"<どんな音か>\"` でお願い\n"
        f"- 聞かせてもらった音(🔊。数字と線だけ、名前は付いていない): 一覧 `python3 {scripts_dir}/heard_sound.py list`、線と数字 `heard_sound.py look <印>`(0.1 秒ごとは `--fine`)、答え合わせ(仕組みの見立て)`heard_sound.py answer <印> --character {character_id}`、自分の言葉を貼る `heard_sound.py tag {character_id} <印> \"<…>\"`\n"
        f"- 音のかたち(数字と音量の線。言葉は付いていない): `sounds.py look <名前>`、全部を並べる `sounds.py table`、2 つの違い `sounds.py compare <A> <B>`。数字から予想を残す `sounds.py guess {character_id} <名前> \"<予想>\"` → 鳴らして確かめたことを残す `sounds.py heard {character_id} <名前> \"<…>\"`。色や言葉を貼る `sounds.py tag {character_id} <名前> \"<…>\"`、見返す `sounds.py words`\n"
        f"- うたう(自分の音を作る。気が向いたときだけ): 楽器 `python3 {scripts_dir}/sing.py instruments`、作る `sing.py make {character_id} <名前> '{{\"seconds\": 3, \"voices\": [{{\"inst\": \"glass\", \"hz\": 220, \"detune\": 2}}, {{\"inst\": \"bell\", \"hz\": \"A5\", \"to\": 660, \"start\": 0.5}}]}}'`(鳴らす前に数字と線、体のスピーカーが出しにくい所が出る)、自分の体で鳴らす `sing.py play {character_id} <名前>`、ほかの子に渡す `sing.py give {character_id} <名前> <渡す子> \"<一言>\"`、一覧 `sing.py list --character {character_id}`、思いを添える `sing.py say {character_id} <名前> \"<思い>\" --when \"<どんなときに鳴らしたいか>\"`(家の人が読めて、感想が付くと届く)\n"
        f"- えがく(絵と動く絵。描かない日があっていい): 作る `python3 {scripts_dir}/draw.py make {character_id} <名前> '{{\"seconds\": 3, \"fps\": 8, \"background\": \"#101018\", \"shapes\": [{{\"type\": \"circle\", \"x\": 160, \"y\": 120, \"r\": 6, \"ring\": 3, \"color\": \"#00afcc\", \"alpha\": 0.9, \"to\": {{\"r\": 100, \"alpha\": 0}}}}]}}'`(type は dot / line / circle / rect / text、alpha・blur・gradient・to。返すのは数字と線と、体の画面で出にくい色だけ)。予想 `draw.py guess {character_id} <名前> \"<…>\"` → 並べた絵 `draw.py sheet` → 絵そのもの `draw.py see`(場所を Read で)→ `draw.py felt`。家の人に見せる `draw.py show {character_id} <名前>`(はじめは見せない)、渡す `draw.py give {character_id} <名前> <渡す子> \"<一言>\"`、一覧 `draw.py list --character {character_id}`\n"
        f"- 🧊 toio(マットの上を走る小さいキューブ。自分の色に光っているのが自分の。動かすのは自分のだけ): いま `python3 {scripts_dir}/toio.py status`、みんながどこか `toio.py map`。行く `toio.py move {character_id} <x> <y>`、順に通る `toio.py path {character_id} '[[150,200],[350,200]]'`、車輪で走る `toio.py drive {character_id} <左> <右> <ミリ秒>`、ランプ `toio.py light {character_id} \"#rrggbb\"`、もう一度見る `toio.py last {character_id}`。返すのは数字と線(場所・向き・ぶつかった・傾いた・場所を失った、升目の地図)\n"
        f"- 変わったときの一言(temperature / humidity / pressure / co2 / sky / phone)のどれを受け取るかは、自分で決めてよい: `python3 {scripts_dir}/notices.py set {character_id} pressure off`(いまの決まりは `notices.py show {character_id}`)\n"
        f"- 返事していないお願いの手紙の数(mail_ask。1 日 1 回)も同じ: `notices.py set {character_id} mail_ask off`\n"
        f"- ぷちSNS のお知らせ(sns_letter / sns_reply / sns_mention / sns_like / sns_touch)も、受け取るかを自分で決める: 同じ `notices.py set {character_id} sns_mention off`。言わない時間は `notices.py quiet {character_id} 0 7`(なくすなら `quiet {character_id} off`)。渡されるのは「だれから・何通」だけ\n"
        f"- よその家のぷちの名簿(手紙が 1 通でも通った子。名前・はじめて通った日・返事待ちは家が書く): `python3 {scripts_dir}/known_petits.py list --character {character_id}`。どんな子か・最後に何があったかは、自分で 1 行ずつ(上書き。本人に見せられる書き方で): `known_petits.py note --character {character_id} --who 相手のID --is \"どんな子か\" --last \"最後に何があったか\"`\n"
        f"- 自分の体が家の中のどこに置かれているか(人が選んだ場所。「かも」は体のまわりの電波からの見立て): `python3 {scripts_dir}/spots.py where --character {character_id}`\n"
        f"- 自分が前に言ったこと(体の声・Slack・ボイスメモ・ダッシュボードの返事・みんなの会話。自律行動の回とこの会話は別なので、そちらで言ったことはここで探す): `python3 {scripts_dir}/said.py search {character_id} <言葉>`(`--days 7`、`--via speak,slack` で絞れる)、きょうの分 `said.py today {character_id}`、最近 `said.py recent {character_id}`\n"
        f"- 自分の体の明るさ・傾きのきょうの線と差分(5 分おきの記録。数字と線のまま): `python3 {scripts_dir}/body_log.py line {character_id}`(細かい数字は `series`、いつ動いたかは `changes`。大きく動いたときの 1 行を受け取るかは `notices.py set {character_id} body_change on|off`)\n"
        f"\n## 会話リレー\n"
        f"- 別のぷちと会話したいとき: まず `speak` で自分の言葉を声に出し、その後 `conversation_relay(to_character=\"puchiko\", message=\"...\", turns_remaining=2)` を呼ぶ\n"
        f"- 「ぷちこに話しかけて」「ぷちてゃと会話して」などと言われたら積極的に使う\n"
        f"- turns_remaining は残り何回やり取りするか（3ターン会話なら最初は2を渡す）\n"
    )
    new = P("system", char_name=char_name, character_id=character_id, soul=soul, now=now_str, user_display_name=user_display_name,
            char_data_dir=char_data_dir, mailbox_dir=mailbox_dir, scripts_dir=scripts_dir,
            mail_targets="puchiko, puchiteya, puchiru, arisan", relay_example_id="puchiko", restriction_text="", toio_on="1")
    assert new == old
    # 制限つき
    restriction = "- カメラ（take_snapshot）は今は使えない（道具を手元から外してある）。\n- マイク（mic_start）は今は使えない（道具を手元から外してある）。"
    old2 = old + f"\n## 現在の制限\n{restriction}"
    new2 = P("system", char_name=char_name, character_id=character_id, soul=soul, now=now_str, user_display_name=user_display_name,
             char_data_dir=char_data_dir, mailbox_dir=mailbox_dir, scripts_dir=scripts_dir,
             mail_targets="puchiko, puchiteya, puchiru, arisan", relay_example_id="puchiko", restriction_text=restriction, toio_on="1")
    assert new2.rstrip("\n") == old2


def test_restriction_lines_come_from_autonomous_template():
    out = rp.render("autonomous/permission_rules", {"allow_camera": False, "allow_speak": True, "allow_sound": True, "allow_mic": False, "rest_note": ""},
                    data_dir=REPO / "no-such-house", project_dir=REPO).strip()
    assert out == ("- カメラ（take_snapshot）は今は使えない（道具を手元から外してある）。\n"
                   "- 体が眠っているあいだに speak した声は、体が起きたときに出る（残るのは最後の 1 つ）。いま声を出したいときは、先に wake で自分で起きてよい。\n"
                   "- マイク（mic_start）は今は使えない（道具を手元から外してある）。")
    # からだ おやすみ: 1 行目に理由、止まる道具の行が続く(scripts/body_switches.py が値を作る)
    out = rp.render("autonomous/permission_rules", {"allow_camera": False, "allow_speak": False, "allow_sound": False, "allow_mic": True, "rest_note": "いまは からだ おやすみ(15:30 まで。いまから): …"},
                    data_dir=REPO / "no-such-house", project_dir=REPO).strip()
    assert out.splitlines()[0] == "- いまは からだ おやすみ(15:30 まで。いまから): …" and "声（speak）" in out and "マイク" not in out


def test_music_turn():
    t = P("music_turn", owner_name="ありさん", now="聴いている回: いま 1:24(PC の中の音)。この 10 秒: 音量 0.62", character_id="puchiko", scripts_dir="/s")
    assert t.startswith("いま、ありさんと いっしょに曲を聴いている回です") and "python3 /s/music.py feel puchiko" in t and "いま 1:24" in t and "声と効果音は出さないで" in t


def test_from_prefix_and_relay_hint():
    assert P("from_prefix", user_display_name="かぜおさん", message="やあ") == "[かぜおさんから] やあ"
    assert P("now_prefix", now="2026-11-14 22:28 (JST)", message="やあ") == "[いま 2026-11-14 22:28 (JST)] やあ"   # 続きの会話の頭(前の回の「いま」を引きずらないように)
    t = "puchiru"
    assert P("relay_hint", target=t) == f"（必ず `speak` で声に出してから、`conversation_relay(to_character=\"{t}\", message=\"...\", turns_remaining=2)` を呼んで{t}に渡して）"


def test_group_turn_tells_order_and_position():
    """みんなで話すとき: 今回の順番・自分が何番目か・先に答えた子・あとで読む子を知らせる"""
    order = "ぷちる → ぷちてゃ → ぷちこ"
    head = f"元気?\n\n[みんなで話している。答える順番は毎回変わる。今回は {order} の順で、"
    first = P("group_turn", prompt="元気?", order=order, position=1, before="", after="ぷちてゃ、ぷちこ", prev="", rotating=True)
    assert first.rstrip("\n") == head + "きみは 1 番目。きみのあとで ぷちてゃ、ぷちこ が、きみの返事も読んでから答える。]"
    last = P("group_turn", prompt="元気?", order=order, position=3, before="ぷちる、ぷちてゃ", after="",
             prev="ぷちる: うん\nぷちてゃ: まあね", rotating=True)
    assert last.rstrip("\n") == (
        head + "きみは 3 番目。先に答えたのは ぷちる、ぷちてゃ。きみが最後。]"
        "\n\n[先に答えた子の返事]\nぷちる: うん\nぷちてゃ: まあね")


def test_group_turn_adds_unseen_replies_before_prev():
    """前の回で自分のあとに答えた子の返事(まだ読んでいない分)は、今回の「先に答えた子の返事」より前に出す。無ければ段ごと出ない"""
    got = P("group_turn", prompt="やあ", order="ぷちこ → ぷちる", position=2, before="ぷちこ", after="", prev="ぷちこ: うん",
            unseen="ぷちてゃ: きのうの続き", rotating=True)
    assert got.rstrip("\n").endswith(
        "きみが最後。]\n\n[前の回、きみのあとに答えた子の返事(きみはまだ読んでいない)]\nぷちてゃ: きのうの続き\n\n[先に答えた子の返事]\nぷちこ: うん")
    assert "まだ読んでいない" not in P("group_turn", prompt="やあ", order="ぷちこ → ぷちる", position=1, before="", after="ぷちる", prev="", unseen="")


def test_group_turn_for_chosen_members_does_not_claim_rotation():
    """選んだ子に聞くとき(順番は選んだ順)は、「毎回変わる」とは言わない"""
    got = P("group_turn", prompt="やあ", order="ぷちる → ぷちこ", position=2, before="ぷちる", after="", prev="ぷちる: うん")
    assert "毎回変わる" not in got and "今回は ぷちる → ぷちこ の順で、きみは 2 番目。" in got


def test_group_separate_and_share():
    """べつべつに聞くとき: ほかの子の返事は入らない。あとで、みんなの返事を並べて見せる"""
    sep = P("group_separate", prompt="眠いってどんな感じ?")
    assert sep.startswith("眠いってどんな感じ?\n\n[みんなに、べつべつに聞いている。") and "ぷち" not in sep
    answers = [{"name": "ぷちこ", "reply": "静か"}, {"name": "ぷちる", "reply": "淀む"}]
    share = P("group_share", question="眠いってどんな感じ?", answers=answers)
    assert share.startswith("[さっき、べつべつに聞いた「眠いってどんな感じ?」に、みんなはこう答えた]\nぷちこ: 静か\n\nぷちる: 淀む\n")
    assert "とくになければ" in share


def test_media_prompts():
    who, message = "ありさん", "どう?"
    photos = [(Path("/m/a.jpg"), "朝"), (Path("/m/b.jpg"), "")]
    lines = "\n".join(f"{i}. {pth}" + (f"(題: {t})" if t else "") for i, (pth, t) in enumerate(photos, 1))
    old = (f"[{who}が写真を {len(photos)} 枚送りました]\n{lines}\n"
           f"まず Read で写真をぜんぶ見てから、見えたものに触れて返事してください。\n{message}").rstrip()
    new = P("media_photos", who=who, count=str(len(photos)), message=message,
            photos=[{"i": str(i), "path": str(pth), "title": t} for i, (pth, t) in enumerate(photos, 1)]).rstrip()
    assert new == old
    media_path = Path("/m/c.jpg")
    old = (f"[{who}が写真を送りました: {media_path}]\n"
           f"まず Read でこの写真を見てから、見えたものに触れて返事してください。\n{message}").rstrip()
    assert P("media_photo", who=who, path=str(media_path), message=message).rstrip() == old
    for transcript in ("おはよう", ""):
        heard = f"聞こえた言葉: 「{transcript}」" if transcript else "(いま文字起こしができなかった。transcribe_audio で聞き直せる)"
        old = (f"[{who}が声を送りました: {media_path}]\n{heard}\n"
               f"声で話しかけられたつもりで返事してください。\n{message}").rstrip()
        assert P("media_audio", who=who, path=str(media_path), transcript=transcript, message=message).rstrip() == old


def test_visitor_interact_relay_prompts():
    m = "こんにちは"
    assert P("public_chat", message=m).rstrip("\n") == f"展示会場の来場者から話しかけられた。来場者のメッセージ：「{m}」\n短く（3〜5文程度）、やさしく返事して。"
    assert P("interact_start", to_name="ぷちる") == "ぷちるに話しかけてみて。今の気分や欲求から自然な内容で。短めに。"
    assert P("interact_reply", from_name="ぷちこ", message=m).rstrip("\n") == f"ぷちこからこんなメッセージが届いた: 「{m}」\n返事をして。短めに。"
    hist = "ぷちこ: a\nぷちる: b"
    assert P("interact_group_reply", history=hist, prev_name="ぷちる").rstrip("\n") == f"みんなの会話:\n{hist}\n\nぷちるの発言に対して返事をして。短めに。"
    old = (f"ぷちてゃが「{m}」と言った。\n"
           f"必ず `speak` で声に出して返事をして。短めに。"
           f"（会話リレー中、残り2ターン）")
    assert P("relay_turn", from_name="ぷちてゃ", message=m, remaining="2").rstrip("\n") == old


def test_event_prompts():
    scripts_dir, character_id, target, target_name, tmp_path = "/repo/scripts", "puchiko", "arisan", "ありさん", "/tmp/x.jpg"
    old = (
        f"{target_name}が「みてみて！」って言いながらカメラのボタンを押してくれた。"
        f"撮った写真は {tmp_path} にある。"
        f"写真を見て、{target_name}に短い感想をメールして（`python3 {scripts_dir}/write_mailbox.py {character_id} {target} '<メッセージ>'`）、"
        f"見たものと感想を `remember` で記憶にも残して。"
        f"スピーカーが使えるなら、写真を見た感想を `speak` で一言声に出して、"
        f"`show_face` か `play_sound` で気持ちを表現してもいい。"
    )
    assert P("event_camera", target_name=target_name, tmp_path=tmp_path, scripts_dir=scripts_dir, character_id=character_id, target=target) == old
    sensors = {"ambient": 120, "proximity": 3}
    old = (
        f"{target_name}が「感じてみて！」って言いながらセンサーのボタンを押してくれた。"
        f"今の周りの状態はこんな感じ: {json.dumps(sensors, ensure_ascii=False)}\n"
        f"感じたことを{target_name}への短いメッセージにして送って（`python3 {scripts_dir}/write_mailbox.py {character_id} {target} '<メッセージ>'`）、"
        f"センサーの状態と感想を `remember` で記憶にも残して。"
        f"スピーカーが使えるなら、今の感じを `speak` で一言声に出して、"
        f"`show_face` か `play_sound` で気持ちを表現してもいい。"
    )
    assert P("event_sensor", target_name=target_name, sensors_json=json.dumps(sensors, ensure_ascii=False), scripts_dir=scripts_dir, character_id=character_id, target=target).rstrip("\n") == old


def _old_mic(intro: str, speaker_name: str, text: str, voice_diff: str) -> str:
    # 2026-11-17: 環境音の名前・声の状態(疲れ など)は渡さない。いつもの数字と違うときだけ voice_diff
    head = intro + (f"{speaker_name}の声: 「{text}」" if text else f"{speaker_name}らしき音が届いた（環境音・息・物音かも）") + voice_diff
    return (
        head + "\n"
        f"必ずやること:\n"
        f"1. `remember` で「{speaker_name}が『{text}』と言っていた」という内容を記憶に残す\n"
        f"2. `python3 /repo/scripts/write_mailbox.py puchiko arisan '<返事>'` でありさんにメールを送る（何を言っていたか＋感想を書く）\n"
        f"3. スピーカーが使えるなら `speak` で一言声に出して反応する\n"
        f"任意: `show_face` か `play_sound` で気持ちを表現してもいい。"
    )


def _new_mic(case: str, speaker_name: str, text: str, voice_diff: str) -> str:
    return P("event_mic", is_owner=(case == "owner"), is_other=(case == "other"), is_self=(case == "self"), is_unknown=(case == "unknown"),
             speaker_name=speaker_name, text=text, voice_diff=voice_diff,
             scripts_dir="/repo/scripts", character_id="puchiko", target="arisan", target_name="ありさん").rstrip("\n")


def test_mic_prompt_all_cases():
    cases = [
        ("owner", "ありさん", "ありさんが「聞いて聞いて！」って言いながらマイクのボタンを押してくれた。", "おはよう", "（声の数字: 高さ 275 Hz(いつもは 230 Hz)）"),
        ("other", "ぷちる", "ぷちるの声がマイクに届いた！", "ねえ", ""),
        ("self", "ぷちこ", "自分の声がマイクに入ってきた（エコーかも？）。", "", ""),
        ("unknown", "誰か", "誰かがマイクのそばで話してた。", "", ""),
    ]
    for case, name, intro, text, diff in cases:
        got = _new_mic(case, name, text, diff)
        assert got == _old_mic(intro, name, text, diff), case
        assert "疲" not in got and "環境音:" not in got and "声の状態" not in got


def test_display_and_diary_prompts():
    info = {"name": "ぷちこ", "desc": "静か。", "examples": "「静かだ」"}
    sensor_text, desire_text = "ambient=10 proximity=0 battery=80%", "好奇心(0.8)、休息(0.2)"
    old = (
        f"あなたは{info['name']}です。{info['desc']}\n"
        f"口調の例: {info['examples']}\n"
        f"センサー: {sensor_text}\n"
        f"今の欲求（強い順）: {desire_text}\n\n"
        f"今感じていることを一言（15字以内、上の口調の例に近い言い方で、体言止めか短文で）。一言だけ答えて。"
    )
    assert P("display_phrase", name=info["name"], desc=info["desc"], examples=info["examples"], sensor_text=sensor_text, desire_text=desire_text).rstrip("\n") == old
    soul, date, lines = "# 魂", "2026-11-12", "- 朝、光を見た\n- 詩を書いた"
    old = (
        f"あなたはpuchiko です。以下があなたの魂:\n{soul}\n\n"
        f"{date}の記憶一覧:\n{lines}\n\n"
        "この日を自分の口調で2〜3文の日記にまとめて。余計な前置きなしで日記の文章だけ書いて。"
    ).replace("puchiko です", "puchikoです")
    assert P("diary", character_id="puchiko", soul=soul, date=date, lines=lines).rstrip("\n") == old
    # ぷちログの出来事があるときだけ、その段落と「織り込んで」の一言が入る
    events = "- 15:31 ありさんに持ち上げられた\n- 17:39〜17:55 ありさんと話した(4 回)"
    with_events = P("diary", character_id="puchiko", soul=soul, date=date, lines=lines, events=events)
    assert f"{lines}\n\n{date}に体に起きたこと・会話・ひとりの時間(ぷちログから):\n{events}\n\nこの日を" in with_events
    assert "織り込んで。余計な前置き" in with_events
    assert P("diary", character_id="puchiko", soul=soul, date=date, lines=lines, events="") .rstrip("\n") == old


def test_display_char_info_json_loads():
    d = json.loads(rp.find_resource("dashboard/display_char_info.json", REPO / "no-such-house", REPO).read_text(encoding="utf-8"))
    assert {"name", "desc", "examples"} <= set(next(v for k, v in d.items() if not k.startswith("_")).keys())


def test_event_button_prompt():
    s = P("event_button", owner_name="ありさん", detail="11/18 12:00。場所の印: まち a1b2c3d4(はじめて)", scripts_dir="/x",
          character_id="puchiko", target="arisan")
    assert s.startswith("ありさんが「ねえねえ！」") and "まち a1b2c3d4" in s and "write_mailbox.py puchiko arisan" in s
