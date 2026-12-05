#!/usr/bin/env python3
"""生成《红军长征路线图》Scratch 3 项目骨架 (.sb3)。

用法: python3 build.py
产出: 长征路线图.sb3
"""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "长征路线图.sb3"

# ---------- 数据 ----------
NAMES = ["瑞金出发", "血战湘江", "遵义会议", "四渡赤水", "巧渡金沙江",
         "强渡大渡河", "飞夺泸定桥", "爬雪山", "过草地", "吴起镇会师", "会宁会师"]
TIMES = ["1934年10月", "1934年11月", "1935年1月", "1935年1—3月", "1935年5月",
         "1935年5月", "1935年5月", "1935年6月", "1935年8月", "1935年10月", "1936年10月"]
INTRO = [
    "1934年10月，中央红军从江西瑞金出发，踏上长征路。",
    "红军血战湘江，突破敌人第四道封锁线，付出巨大牺牲。",
    "1935年1月，遵义会议召开，成为长征的伟大转折。",
    "红军四次渡过赤水河，声东击西，摆脱敌人围追堵截。",
    "红军巧渡金沙江，跳出了几十万敌军的包围圈。",
    "十七勇士强渡大渡河，为红军北上打开通路。",
    "二十二勇士攀着铁索夺下泸定桥，创造了奇迹。",
    "红军翻越终年积雪的夹金山，战胜严寒和缺氧。",
    "红军走过茫茫沼泽草地，克服饥饿、寒冷和泥潭。",
    "1935年10月，中央红军到达陕北吴起镇，与陕北红军会师。",
    "1936年10月，红一、二、四方面军在会宁会师，长征胜利结束。",
]
QUESTIONS = [
    "【瑞金出发】1934年10月，中央红军从江西瑞金出发。问题：长征从哪个省出发？ A. 江西 B. 湖南 C. 陕西",
    "【血战湘江】1934年11月，红军血战湘江。问题：红军突破的是敌人第几道封锁线？ A. 第二道 B. 第三道 C. 第四道",
    "【遵义会议】1935年1月，遵义会议召开。问题：遵义会议的意义是什么？ A. 红军会师 B. 长征的伟大转折 C. 长征结束",
    "【四渡赤水】1935年1—3月，红军四次渡过赤水河。问题：红军一共几次渡过赤水河？ A. 两次 B. 三次 C. 四次",
    "【巧渡金沙江】1935年5月，红军靠小船渡过金沙江。问题：巧渡金沙江后，红军跳出了什么？ A. 敌人的包围圈 B. 草地 C. 雪山",
    "【强渡大渡河】1935年5月，红军强渡大渡河。问题：强渡大渡河的勇士有多少人？ A. 十七勇士 B. 二十二勇士 C. 三十勇士",
    "【飞夺泸定桥】1935年5月，二十二勇士夺下泸定桥。问题：勇士们是攀着什么过桥的？ A. 竹筏 B. 铁索 C. 云梯",
    "【爬雪山】1935年6月，红军翻越终年积雪的雪山。问题：红军翻越的雪山叫什么？ A. 夹金山 B. 井冈山 C. 六盘山",
    "【过草地】1935年8月，红军走过茫茫草地。问题：过草地时，红军主要克服哪些困难？ A. 饥饿、寒冷和泥潭 B. 台风 C. 沙尘暴",
    "【吴起镇会师】1935年10月，中央红军到达陕北吴起镇。问题：吴起镇会师发生在哪一年？ A. 1934年 B. 1935年 C. 1936年",
    "【会宁会师】1936年10月，三大主力在会宁会师。问题：会宁会师标志着什么？ A. 长征开始 B. 长征胜利结束 C. 抗日战争开始",
]
ANSWERS = ["A", "C", "B", "C", "A", "A", "B", "A", "A", "B", "B"]
XS = [84, 16, -23, -48, -102, -114, -108, -114, -75, -33, 51]
YS = [-62, -56, -25, 1, -6, 25, 50, 62, 67, 72, 69]

VAR_NAME, VAR_ID = "当前站", "var_zhan"
SCORE_NAME, SCORE_ID = "得分", "var_score"
CHOICE_NAME, CHOICE_ID = "选择", "var_choice"
LISTS = {
    "names": ("站点名", "list_names", NAMES),
    "times": ("时间", "list_times", TIMES),
    "intro": ("介绍", "list_intro", INTRO),
    "questions": ("题目", "list_questions", QUESTIONS),
    "answers": ("正确答案", "list_answers", ANSWERS),
    "x": ("X坐标", "list_x", XS),
    "y": ("Y坐标", "list_y", YS),
}
BC = {
    "start": ("开始", "bc_start"),
    "next": ("前进请求", "bc_next"),
    "update": ("更新", "bc_update"),
    "ask": ("出题", "bc_ask"),
    "judge": ("判分", "bc_judge"),
    "answered": ("答完", "bc_answered"),
    "done": ("完成", "bc_done"),
}


def bcast(key):
    """control_broadcast 用的广播输入"""
    name, bid = BC[key]
    return [1, [11, name, bid]]


def num(v):
    return [1, [4, str(v)]]


def text(v):
    return [1, [10, v]]


class Code:
    """一个角色/舞台身上的积木集合"""

    def __init__(self):
        self.blocks = {}
        self.n = 0

    def new_id(self):
        self.n += 1
        return f"b{self.n:03d}"

    def raw(self, opcode, inputs=None, fields=None, shadow=False):
        bid = self.new_id()
        self.blocks[bid] = {
            "opcode": opcode,
            "next": None,
            "parent": None,
            "inputs": inputs or {},
            "fields": fields or {},
            "shadow": shadow,
            "topLevel": False,
        }
        return bid

    def chain(self, steps, parent=None):
        ids = [self.raw(op, inputs, fields) for op, inputs, fields in steps]
        for i, bid in enumerate(ids):
            if i:
                self.blocks[bid]["parent"] = ids[i - 1]
            if i + 1 < len(ids):
                self.blocks[bid]["next"] = ids[i + 1]
        if ids and parent:
            self.blocks[ids[0]]["parent"] = parent
        for bid in ids:
            for val in self.blocks[bid]["inputs"].values():
                ref = val[1] if isinstance(val, list) and len(val) > 1 and isinstance(val[1], str) else None
                if ref in self.blocks:
                    self.blocks[ref]["parent"] = bid
        return ids

    def script(self, steps, x=0, y=0):
        ids = self.chain(steps)
        first = ids[0]
        self.blocks[first]["topLevel"] = True
        self.blocks[first]["x"] = x
        self.blocks[first]["y"] = y
        return first

    # ---- 积木/表达式 ----
    def station_var(self):
        return self.raw("data_variable", fields={"VARIABLE": [VAR_NAME, VAR_ID]})

    def item_at_station(self, list_key):
        name, lid, _ = LISTS[list_key]
        var = self.station_var()
        item = self.raw("data_itemoflist",
                        inputs={"INDEX": [3, var, [4, "1"]]},
                        fields={"LIST": [name, lid]})
        self.blocks[var]["parent"] = item
        return item

    def equals_station(self, value):
        var = self.station_var()
        eq = self.raw("operator_equals",
                      inputs={"OPERAND1": [3, var, [10, ""]],
                              "OPERAND2": [1, [10, str(value)]]})
        self.blocks[var]["parent"] = eq
        return eq

    def score_var(self):
        return self.raw("data_variable", fields={"VARIABLE": [SCORE_NAME, SCORE_ID]})

    def choice_var(self):
        return self.raw("data_variable", fields={"VARIABLE": [CHOICE_NAME, CHOICE_ID]})

    def join(self, left, right):
        return self.raw("operator_join", inputs={"STRING1": left, "STRING2": right})


def fix_parents(blocks):
    """把每个输入里引用的积木的 parent 指向使用它的积木。"""
    for bid, b in blocks.items():
        for val in b["inputs"].values():
            ref = val[1] if isinstance(val, list) and len(val) > 1 and isinstance(val[1], str) else None
            if ref in blocks:
                blocks[ref]["parent"] = bid


# ---------- 素材 ----------
ASSET_FILES = {}


def md5_name(path: Path):
    data = path.read_bytes()
    digest = hashlib.md5(data).hexdigest()
    return digest, f"{digest}{path.suffix}", data


def png_costume(name, path, rc_x, rc_y, resolution=1):
    digest, fname, _ = md5_name(path)
    ASSET_FILES[fname] = path
    return {
        "name": name,
        "dataFormat": "png",
        "assetId": digest,
        "md5ext": fname,
        "rotationCenterX": rc_x,
        "rotationCenterY": rc_y,
        "bitmapResolution": resolution,
    }


def svg_costume(name, path, rc_x, rc_y):
    digest, fname, _ = md5_name(path)
    ASSET_FILES[fname] = path
    return {
        "name": name,
        "dataFormat": "svg",
        "assetId": digest,
        "md5ext": fname,
        "rotationCenterX": rc_x,
        "rotationCenterY": rc_y,
    }


def write_svg(name, width, height, body):
    p = ASSETS / name
    p.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">{body}</svg>',
        encoding="utf-8",
    )
    return p


DOT_SVG = write_svg(
    "dot.svg", 20, 20,
    '<circle cx="10" cy="10" r="7" fill="#d62828" stroke="#ffffff" stroke-width="3"/>',
)
FLAG_SVG = write_svg(
    "flag.svg", 60, 80,
    '<rect x="9" y="4" width="4" height="72" rx="2" fill="#7f5539"/>'
    '<path d="M13 7 C26 1, 36 15, 54 7 L54 32 C36 40, 26 26, 13 32 Z" '
    'fill="#d62828" stroke="#9d0208" stroke-width="1.5"/>'
    '<polygon points="31,10 33.6,16.4 40.4,16.9 35.2,21.2 36.8,27.9 31,24.4 '
    '25.2,27.9 26.8,21.2 21.6,16.9 28.4,16.4" fill="#ffd166"/>',
)

BACKDROP = png_costume("长征路线图", ASSETS / "backdrop.png", 240, 180, 1)
BTN_START = png_costume("开始长征", ASSETS / "btn_start.png", 120, 44, 2)
BTN_NEXT = png_costume("下一站", ASSETS / "btn_next.png", 120, 44, 2)
BTN_OPT = {
    letter: png_costume(letter, ASSETS / f"btn_{letter.lower()}.png", 80, 56, 2)
    for letter in ("A", "B", "C")
}


# ---------- 舞台 ----------
def build_stage():
    code = Code()

    # 绿旗：回到初始状态
    code.script([
        ("event_whenflagclicked", {}, {}),
        ("data_setvariableto", {"VALUE": num(0)}, {"VARIABLE": [VAR_NAME, VAR_ID]}),
        ("data_setvariableto", {"VALUE": num(0)}, {"VARIABLE": [SCORE_NAME, SCORE_ID]}),
        ("data_setvariableto", {"VALUE": text("")}, {"VARIABLE": [CHOICE_NAME, CHOICE_ID]}),
    ], x=0, y=0)

    # 收到“开始”：从第一站出发
    code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["start"])}),
        ("data_setvariableto", {"VALUE": num(1)}, {"VARIABLE": [VAR_NAME, VAR_ID]}),
        ("data_setvariableto", {"VALUE": num(0)}, {"VARIABLE": [SCORE_NAME, SCORE_ID]}),
        ("event_broadcast", {"BROADCAST_INPUT": bcast("update")}, {}),
    ], x=0, y=150)

    # 收到“前进请求”：到下一站，或结束
    head = code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["next"])}),
        ("control_if_else", {}, {}),
    ], x=0, y=300)
    if_id = code.blocks[head]["next"]

    eq = code.equals_station(11)
    sub_done = code.chain([
        ("event_broadcast", {"BROADCAST_INPUT": bcast("done")}, {}),
    ], parent=if_id)
    sub_else = code.chain([
        ("data_changevariableby", {"VALUE": num(1)}, {"VARIABLE": [VAR_NAME, VAR_ID]}),
        ("event_broadcast", {"BROADCAST_INPUT": bcast("update")}, {}),
    ], parent=if_id)

    code.blocks[if_id]["inputs"] = {
        "CONDITION": [2, eq],
        "SUBSTACK": [2, sub_done[0]],
        "SUBSTACK2": [2, sub_else[0]],
    }
    code.blocks[eq]["parent"] = if_id

    variables = {VAR_ID: [VAR_NAME, 1], SCORE_ID: [SCORE_NAME, 0],
                 CHOICE_ID: [CHOICE_NAME, ""]}
    lists = {lid: [name, values] for name, lid, values in LISTS.values()}
    broadcasts = {bid: name for name, bid in BC.values()}

    return {
        "isStage": True,
        "name": "Stage",
        "variables": variables,
        "lists": lists,
        "broadcasts": broadcasts,
        "blocks": code.blocks,
        "comments": {},
        "currentCostume": 0,
        "costumes": [BACKDROP],
        "sounds": [],
        "volume": 100,
        "layerOrder": 0,
        "tempo": 60,
        "videoTransparency": 50,
        "videoState": "off",
        "textToSpeechLanguage": None,
    }


# ---------- 角色 ----------
def sprite(name, costumes, x=0, y=0, layer=1, code=None, size=100, visible=True):
    return {
        "isStage": False,
        "name": name,
        "variables": {},
        "lists": {},
        "broadcasts": {},
        "blocks": (code.blocks if code else {}),
        "comments": {},
        "currentCostume": 0,
        "costumes": costumes,
        "sounds": [],
        "volume": 100,
        "layerOrder": layer,
        "visible": visible,
        "x": x,
        "y": y,
        "size": size,
        "direction": 90,
        "draggable": False,
        "rotationStyle": "all around",
    }


def build_flag():
    code = Code()

    # 绿旗：先藏起来，等“开始长征”
    code.script([
        ("event_whenflagclicked", {}, {}),
        ("looks_hide", {}, {}),
    ], x=0, y=-120)

    item_question = code.item_at_station("questions")
    item_answer = code.item_at_station("answers")
    item_answer2 = code.item_at_station("answers")
    item_x = code.item_at_station("x")
    item_y = code.item_at_station("y")

    # 判题：选择 = 当前站正确答案
    choice = code.choice_var()
    eq = code.raw("operator_equals", inputs={
        "OPERAND1": [3, choice, [10, ""]],
        "OPERAND2": [3, item_answer, [10, ""]],
    })
    code.blocks[choice]["parent"] = eq

    # 答对：+1 分，报分
    score_yes = code.score_var()
    yes_unit = code.join([3, score_yes, [10, ""]], text(" 分"))
    yes_text = code.join(text("答对了！当前得分 "), [3, yes_unit, [10, ""]])

    # 答错：显示正确答案和当前得分
    score_no = code.score_var()
    no_unit = code.join([3, score_no, [10, ""]], text(" 分"))
    no_tail = code.join(text("。当前得分 "), [3, no_unit, [10, ""]])
    no_mid = code.join([3, item_answer2, [10, ""]], [3, no_tail, [10, ""]])
    no_text = code.join(text("答错了，正确答案是 "), [3, no_mid, [10, ""]])

    if_id = code.raw("control_if_else")
    sub_yes = code.chain([
        ("data_changevariableby", {"VALUE": num(1)}, {"VARIABLE": [SCORE_NAME, SCORE_ID]}),
        ("looks_say", {"MESSAGE": [3, yes_text, [10, ""]]}, {}),
    ], parent=if_id)
    sub_no = code.chain([
        ("looks_say", {"MESSAGE": [3, no_text, [10, ""]]}, {}),
    ], parent=if_id)
    code.blocks[if_id]["inputs"] = {
        "CONDITION": [2, eq],
        "SUBSTACK": [2, sub_yes[0]],
        "SUBSTACK2": [2, sub_no[0]],
    }
    code.blocks[eq]["parent"] = if_id

    # 收到“判分”：判分 → 报分 → 广播“答完”（显示“下一站”）
    judge_hat = code.raw("event_whenbroadcastreceived",
                         fields={"BROADCAST_OPTION": list(BC["judge"])})
    code.blocks[judge_hat]["topLevel"] = True
    code.blocks[judge_hat]["x"] = 0
    code.blocks[judge_hat]["y"] = 200
    done_now = code.raw("event_broadcast", {"BROADCAST_INPUT": bcast("answered")})
    code.blocks[judge_hat]["next"] = if_id
    code.blocks[if_id]["parent"] = judge_hat
    code.blocks[if_id]["next"] = done_now
    code.blocks[done_now]["parent"] = if_id

    # 更新：出现 → 滑到当前站 → 说题目 → 广播“出题”（显示 A/B/C 按钮）
    code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["update"])}),
        ("looks_show", {}, {}),
        ("motion_glidesecstoxy",
         {"SECS": num(0.8), "X": [3, item_x, [4, "0"]], "Y": [3, item_y, [4, "0"]]}, {}),
        ("looks_say", {"MESSAGE": [3, item_question, [10, ""]]}, {}),
        ("data_setvariableto", {"VALUE": text("")}, {"VARIABLE": [CHOICE_NAME, CHOICE_ID]}),
        ("event_broadcast", {"BROADCAST_INPUT": bcast("ask")}, {}),
    ], x=0, y=0)

    # 完成：总分
    score_end = code.score_var()
    end_inner = code.join([3, score_end, [10, ""]], text(" 分（满分 11 分）"))
    end_text = code.join(text("长征胜利！你一共答对 "), [3, end_inner, [10, ""]])
    code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["done"])}),
        ("looks_say", {"MESSAGE": [3, end_text, [10, ""]]}, {}),
    ], x=0, y=400)

    return sprite("红旗", [svg_costume("红旗", FLAG_SVG, 10, 76)],
                  layer=12, code=code, visible=False)


def build_start_button():
    code = Code()
    code.script([
        ("event_whenflagclicked", {}, {}),
        ("looks_show", {}, {}),
    ], x=0, y=0)
    code.script([
        ("event_whenthisspriteclicked", {}, {}),
        ("event_broadcast", {"BROADCAST_INPUT": bcast("start")}, {}),
        ("looks_hide", {}, {}),
    ], x=0, y=200)
    code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["done"])}),
        ("looks_hide", {}, {}),
    ], x=0, y=400)
    return sprite("开始按钮", [BTN_START], x=160, y=-120, layer=13, code=code)


def build_next_button():
    code = Code()
    code.script([
        ("event_whenflagclicked", {}, {}),
        ("looks_hide", {}, {}),
    ], x=0, y=0)
    code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["answered"])}),
        ("looks_show", {}, {}),
    ], x=0, y=200)
    code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["update"])}),
        ("looks_hide", {}, {}),
    ], x=0, y=300)
    code.script([
        ("event_whenthisspriteclicked", {}, {}),
        ("event_broadcast", {"BROADCAST_INPUT": bcast("next")}, {}),
    ], x=0, y=400)
    code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["done"])}),
        ("looks_hide", {}, {}),
    ], x=0, y=600)
    return sprite("下一站按钮", [BTN_NEXT], x=160, y=-120, layer=14,
                  code=code, visible=False)


def build_option(letter, x):
    """A/B/C 选项按钮：点一下就把答案写进变量“选择”，再广播“判分”。"""
    code = Code()
    code.script([
        ("event_whenflagclicked", {}, {}),
        ("looks_hide", {}, {}),
    ], x=0, y=0)
    code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["ask"])}),
        ("looks_show", {}, {}),
    ], x=0, y=150)
    # 第一份选择锁定本题，快速连点也只判一次。
    unanswered = code.raw("operator_equals", inputs={
        "OPERAND1": [3, code.choice_var(), [10, ""]], "OPERAND2": text(""),
    })
    submit = code.chain([
        ("data_setvariableto", {"VALUE": text(letter)}, {"VARIABLE": [CHOICE_NAME, CHOICE_ID]}),
        ("event_broadcast", {"BROADCAST_INPUT": bcast("judge")}, {}),
    ])
    code.script([
        ("event_whenthisspriteclicked", {}, {}),
        ("control_if", {"CONDITION": [2, unanswered], "SUBSTACK": [2, submit[0]]}, {}),
    ], x=0, y=300)
    code.script([
        ("event_whenbroadcastreceived", {}, {"BROADCAST_OPTION": list(BC["judge"])}),
        ("looks_hide", {}, {}),
    ], x=0, y=550)
    return sprite(f"选项{letter}", [BTN_OPT[letter]], x=x, y=-140,
                  layer=15 + "ABC".index(letter), code=code, visible=False)


def build_station(index):
    return sprite(
        f"站点{index + 1}",
        [svg_costume("红点", DOT_SVG, 10, 10)],
        x=XS[index], y=YS[index], layer=index + 1,
    )


# ---------- 打包 ----------
def main():
    targets = [build_stage(), build_flag(), build_start_button(), build_next_button()]
    targets += [build_option(letter, x) for letter, x in zip("ABC", (-150, -60, 30))]
    targets += [build_station(i) for i in range(11)]
    for t in targets:
        fix_parents(t["blocks"])

    project = {
        "targets": targets,
        "monitors": [],
        "extensions": [],
        "meta": {"semver": "3.0.0", "vm": "0.2.0", "agent": ""},
    }

    assets = {}
    for t in targets:
        for c in t["costumes"]:
            p = ASSET_FILES.get(c["md5ext"])
            if p is None or not p.exists():
                raise SystemExit(f"缺少素材: {c['md5ext']}")
            assets[c["md5ext"]] = p.read_bytes()

    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("project.json", json.dumps(project, ensure_ascii=False, indent=1))
        for name, data in assets.items():
            z.writestr(name, data)

    # 自检
    with zipfile.ZipFile(OUT) as z:
        names = set(z.namelist())
        assert "project.json" in names
        data = json.loads(z.read("project.json"))
        block_total = 0
        for t in data["targets"]:
            for bid, b in t["blocks"].items():
                block_total += 1
                for val in b["inputs"].values():
                    ref = val[1] if isinstance(val, list) and len(val) > 1 and isinstance(val[1], str) else None
                    if ref:
                        assert ref in t["blocks"], f"{t['name']}: 输入引用了不存在的积木 {ref}"
                if b["next"]:
                    assert b["next"] in t["blocks"], f"{t['name']}: next 指向不存在的积木"
                if b["parent"]:
                    assert b["parent"] in t["blocks"], f"{t['name']}: parent 指向不存在的积木"
            for c in t["costumes"]:
                assert c["md5ext"] in names, f"缺少素材 {c['md5ext']}"
        print(f"OK  {OUT.name}")
        print(f"targets={len(data['targets'])}  blocks={block_total}  assets={len(assets)}")
        print(f"size={OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
