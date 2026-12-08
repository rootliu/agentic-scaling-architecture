"""Build the v31 status deck from the existing harness/scaffold deck.

Run `python3 build_status_deck.py` from this directory.

The deck reports the paper as it stands: its claim, the contract, the six
measured obligations, the four-state decision rule, what the two finite
conformance checks established, what the paper says is still missing, and the
studies it proposes. Slides 2 and 9 and the tool tables of the earlier deck are
kept unchanged; the cover is rewritten and ten slides are added.

Every statement is taken from the v31 manuscript (main.tex at the commit recorded
in the notes). Numbers reported by other papers are labelled as such. No slide
presents a proposed experiment as completed.
"""

import subprocess

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

BASE = "agentic-runtime-v31-harness-scaffold-zh.pptx"
OUT = "agentic-runtime-v31-status-zh.pptx"
FONT = "PingFang SC"

BG = RGBColor(0xFF, 0xFC, 0xF5)
INK = RGBColor(0x18, 0x24, 0x2B)
GREY = RGBColor(0x46, 0x59, 0x60)
GREEN = RGBColor(0xBB, 0xEA, 0xCD)
BLUE = RGBColor(0xBB, 0xDF, 0xF6)
YELLOW = RGBColor(0xFF, 0xE5, 0x96)
CREAM = RGBColor(0xFF, 0xF7, 0xE5)
PURPLE = RGBColor(0xE7, 0xD1, 0xEE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RULE = RGBColor(0xC9, 0xCE, 0xCA)
GRID = RGBColor(0xCB, 0xD3, 0xD2)

ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                      text=True, check=True).stdout.strip()
SHA = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                     check=True).stdout.strip()
SOURCE = (f"https://github.com/rootliu/agentic-scaling-architecture/blob/{SHA}"
          "/academy/agentic-runtime-preprint/manuscript-v31/source/main.tex")

problems = []


# ---------- text helpers ----------

def style(run, size, bold=False, color=INK):
    f = run.font
    f.name, f.size, f.bold = FONT, Pt(size), bold
    f.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    prev = rpr.find(qn("a:latin"))
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = etree.SubElement(rpr, qn(tag))
            prev.addnext(el)
        el.set("typeface", FONT)
        prev = el


def lines_needed(text, size, width_in):
    per_line = width_in * 72 / size
    units = sum(1.0 if ord(ch) > 0x2E80 else 0.55 for ch in text)
    return max(1, int(-(-units // per_line)))


def para(tf, first, text, size, bold=False, color=INK, align=PP_ALIGN.LEFT, before=0):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    r = p.add_run()
    r.text = text
    style(r, size, bold, color)
    p.alignment = align
    if before:
        p.space_before = Pt(before)
    return p


def frame(shape, left, top, right, bottom, anchor=MSO_ANCHOR.TOP):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left, tf.margin_top = Inches(left), Inches(top)
    tf.margin_right, tf.margin_bottom = Inches(right), Inches(bottom)
    tf.vertical_anchor = anchor
    return tf


def textbox(slide, x, y, w, h, items, anchor=MSO_ANCHOR.TOP, label=""):
    """items: (text, size, bold, color) or (text, size, bold, color, align)."""
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = frame(shape, 0, 0, 0, 0, anchor)
    used = 0.0
    for i, item in enumerate(items):
        text, size, bold, color = item[:4]
        before = item[4] if len(item) > 4 else 0
        para(tf, i == 0, text, size, bold, color, before=before)
        used += lines_needed(text, size, w) * size * 1.45 + before
    if used > h * 72 + 1:
        problems.append(f"{label or text[:14]}: needs {used:.0f}pt, has {h * 72:.0f}pt")
    return shape


def card(slide, x, y, w, h, fill, items, pad=0.22, label="", anchor=MSO_ANCHOR.TOP):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
                                   Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = INK
    shape.line.width = Pt(1)
    shape.shadow.inherit = False
    shape.adjustments[0] = 0.07
    tf = frame(shape, pad, pad * 0.75, pad, pad * 0.75, anchor)
    used = 0.0
    for i, item in enumerate(items):
        text, size, bold, color = item[:4]
        before = item[4] if len(item) > 4 else 0
        para(tf, i == 0, text, size, bold, color, before=before)
        used += lines_needed(text, size, w - 2 * pad) * size * 1.45 + before
    if used > (h - 1.5 * pad) * 72 + 1:
        problems.append(f"{label or items[0][0][:14]}: needs {used:.0f}pt, has {(h - 1.5 * pad) * 72:.0f}pt")
    return shape


def strip(slide, y, h, fill, text, size=16.5, label=""):
    return card(slide, 0.52, y, 12.29, h, fill, [(text, size, False, INK)], label=label,
                anchor=MSO_ANCHOR.MIDDLE)


def header(slide, kicker, title):
    textbox(slide, 0.52, 0.28, 12.29, 0.31, [(kicker, 13.5, True, GREY)], label="kicker")
    textbox(slide, 0.5, 0.67, 12.4, 0.69, [(title, 32.25, True, INK)], label="title")


def footer(slide, text):
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.52), Inches(6.86),
                                  Inches(12.29), Emu(9525))
    line.fill.solid()
    line.fill.fore_color.rgb = RULE
    line.line.fill.background()
    line.shadow.inherit = False
    textbox(slide, 0.52, 6.94, 11.56, 0.31, [(text, 12, False, GREY)], label="footer")
    textbox(slide, 11.98, 6.94, 0.83, 0.31, [("0", 12, True, GREY, PP_ALIGN.RIGHT)], label="page")


def set_page(slide, n):
    for shape in slide.shapes:
        if shape.has_text_frame and abs(shape.left - Inches(11.98)) < Emu(30000):
            t = shape.text_frame.text.strip()
            if t.isdigit():
                shape.text_frame.paragraphs[0].runs[0].text = str(n)
                return


def borders(cell, sides):
    tcpr = cell._tc.get_or_add_tcPr()
    for side in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for el in tcpr.findall(qn(side)):
            tcpr.remove(el)
    for side in ("a:lnB", "a:lnT", "a:lnR", "a:lnL"):
        if side[3:] not in sides:
            continue
        ln = etree.Element(qn(side))
        ln.set("w", "9525")
        fill = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(fill, qn("a:srgbClr")).set("val", "CBD3D2")
        etree.SubElement(ln, qn("a:prstDash")).set("val", "solid")
        tcpr.insert(0, ln)


def table(slide, x, y, widths, rows, head_h, row_h, head_fill, size=13.5, label=""):
    shape = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y),
                                   Inches(sum(widths)), Inches(head_h + row_h * (len(rows) - 1)))
    t = shape.table
    tblpr = t._tbl.tblPr
    for a in ("firstRow", "bandRow", "firstCol", "bandCol", "lastRow", "lastCol"):
        tblpr.set(a, "0")
    sid = tblpr.find(qn("a:tableStyleId"))
    if sid is not None:
        tblpr.remove(sid)
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(head_h if i == 0 else row_h)
        for j, text in enumerate(row):
            cell = t.cell(i, j)
            cell.margin_left, cell.margin_right = Emu(104775), Emu(95250)
            cell.margin_top, cell.margin_bottom = Emu(47625), Emu(47625)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = head_fill if i == 0 else WHITE
            borders(cell, "LRTB" if i == 0 else "RB")
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = text
            style(r, 15 if i == 0 else size, i == 0, INK)
            need = lines_needed(text, 15 if i == 0 else size, widths[j] - 0.22)
            if need * (15 if i == 0 else size) * 1.45 > (head_h if i == 0 else row_h) * 72 - 6:
                problems.append(f"{label} r{i}c{j}: {need} lines")
    return shape


def new_slide(prs, kicker, title, foot, notes):
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    header(slide, kicker, title)
    footer(slide, foot)
    slide.notes_slide.notes_text_frame.text = f"{notes}\n\n[Sources]\n{SOURCE}"
    return slide


# ---------- build ----------

prs = Presentation(BASE)
old = list(prs.slides)
e_cover, e_layers, e_index, e_h1, e_h2, e_s1, e_s2, e_examples, e_recovery = old

# Cover: same layout, new wording.
def retext(shape, new):
    p = shape.text_frame.paragraphs[0]
    p.runs[0].text = new
    for r in p.runs[1:]:
        r.text = ""


retext(e_cover.shapes[0], "Agentic Runtime   /   v31 现状")
retext(e_cover.shapes[2], "的现状：主张与证据")
cover_paras = e_cover.shapes[3].text_frame.paragraphs
cover_paras[0].runs[0].text = "哪些已用有限一致性检查核实，"
cover_paras[1].runs[0].text = "哪些仍只是设计。以 v31 修订稿为准。"
for sh in e_cover.shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("基于 v31"):
        retext(sh, "基于 v31 修订稿摘要、§3–§7 与表 6 · 2026-12-08")
e_cover.notes_slide.notes_text_frame.text = (
    "这一版按论文现状讲解：先说主张，再说哪些已核实、哪些仍是设计，最后看工具表。\n\n[Sources]\n" + SOURCE)

s_question = new_slide(prs, "论文要回答的问题 / 摘要与 §1",
                       "换了模型、加了工具，能力和容量能否分开扩展？",
                       "依据 v31 摘要与 §1 · 2026-12-08",
                       "论文沿两条轴看变化：任务获准的能力，和运行这些能力的容量。中心假设是两句问话，文末明确写明尚未经过实证检验。")
card(s_question, 0.52, 1.65, 5.95, 2.75, CREAM, [
    ("两条变化轴", 20.25, True, INK),
    ("能力：本次任务获准调用哪些行为。", 17.25, False, INK, 8),
    ("容量：有多少算力与实例可以运行它们。", 17.25, False, INK, 6),
], label="axes")
card(s_question, 6.86, 1.65, 5.95, 2.75, BLUE, [
    ("中心假设", 20.25, True, INK),
    ("兼容的容量变化，是否保持语义结果不变？", 17.25, False, INK, 8),
    ("能力变化，是否在声明的容差和执法预算内保持容量响应？", 17.25, False, INK, 6),
], label="hypothesis")
card(s_question, 0.52, 4.75, 12.29, 1.0, CREAM, [
    ("论文自己的结论：可分离性假设尚未经过实证检验。已经完成的只是两项有限的一致性检查。", 16.5, False, INK)],
    label="untested2")

s_contract = new_slide(prs, "Harness 契约 / §4.1", "一次获准的运行，由一份契约钉住",
                       "依据 v31 §4.1 · 2026-12-08",
                       "契约有六个字段。每个字段可序列化、可检查、可单独拒绝；准入被拒时给出原因，且不产生外部效果。")
textbox(s_contract, 0.52, 1.5, 12.29, 0.45,
        [("对每次获准的运行，Harness 给出一份已解析的契约 C =〈I, O, G, A, B, V〉。", 17.25, False, INK)], label="c-intro")
fields = [
    ("I / O", "类型化输入与输出", "运行层面的输入、输出，以及输出所表达的验收条件"),
    ("G", "激活的 Skill 图", "本次运行实际走的路径"),
    ("A", "权限与效果集合", "允许产生哪些外部效果，各自需要什么证据"),
    ("B", "资源与放置约束", "资源、时间、token、成本、并发、放置与隔离"),
    ("V", "回放所需的版本", "策略、模型、注册表、数据快照、校验器与轨迹"),
]
# Five cards fill a 3 + 2 grid; the sixth cell holds the rejection rule.
for k, (code, name, desc) in enumerate(fields):
    x = 0.52 + (k % 3) * 4.14
    y = 2.1 + (k // 3) * 1.5
    card(s_contract, x, y, 3.81, 1.35, BLUE, [
        (f"{code}   {name}", 17.25, True, INK), (desc, 14, False, INK, 4)], label=f"field {code}",
        anchor=MSO_ANCHOR.MIDDLE)
card(s_contract, 8.8, 3.6, 4.01, 1.35, CREAM, [
    ("准入被拒时", 17.25, True, INK),
    ("给出原因，并且不产生任何外部效果。每个字段都可单独拒绝。", 14, False, INK, 4)], label="rule card",
    anchor=MSO_ANCHOR.MIDDLE)
strip(s_contract, 5.3, 1.1, CREAM,
      "契约是可检查的单位：完全中介、回放，以及能力到容量的绑定，都在它上面接受检验。", label="c-strip")

s_worker = new_slide(prs, "能力到容量的绑定 / §4.2", "什么时候可以换一台机器执行同一个节点？",
                     "依据 v31 §4.2 · 2026-12-08",
                     "同一个信任区内增加 worker 可以缩短排队；但读了更新的账本、换了分词器或重复发布，就改变了任务。退出码区分不了这些情况，所以要在派发时比较，并在执行后留证。")
card(s_worker, 0.52, 1.65, 5.95, 3.0, CREAM, [
    ("例子：月度对账", 20.25, True, INK),
    ("读取两份账本快照，发布一份差异表。", 16.5, False, INK, 8),
    ("在同一信任区增加一个 worker：可以缩短排队时间。", 16.5, False, INK, 8),
    ("读了更新的账本、换了分词器、或发布了第二次：任务变了。", 16.5, False, INK, 8),
    ("进程退出码为 0，区分不了这三种情况。", 16.5, True, INK, 8),
], label="worker-left")
card(s_worker, 6.86, 1.65, 5.95, 3.0, YELLOW, [
    ("谁来判定", 20.25, True, INK),
    ("Harness 规定哪些物理替换不改变获准的节点。", 16.5, False, INK, 8),
    ("Scaffold 返回实际运行该节点的 worker 的证据。", 16.5, False, INK, 6),
    ("派发时逐项比较：", 16.5, True, INK, 8),
    ("隔离区与局部性 · 当前租约纪元 · 未过期的证明 · 已加载的制品摘要 · 允许的模型配置", 15, False, INK, 4),
], label="worker-right")
strip(s_worker, 4.9, 1.1, WHITE,
      "选择记录写的是 v1，实际执行的可能是 v0。所以核对的是加载时的摘要，不只是被选中的版本。", label="w-strip")

s_oblig = new_slide(prs, "六项可测义务 / §5", "六项条件都要测量，不能靠架构图打分",
                    "依据 v31 §5 · 2026-12-08",
                    "六项义务各由插桩来度量。每项都要事先声明覆盖下限、违规上限和监测灵敏度的下限。")
table(s_oblig, 0.52, 1.45, [2.35, 5.0, 4.94], [
    ["义务", "它检查什么", "什么算违规"],
    ["类型化闭合", "激活路径上的节点、输入、输出、工具、数据源、权限和外部效果，逐项列入清单并与契约关联", "出现类型化包里没有的操作，包括未单独获准的动态节点"],
    ["完全中介", "在工具派发、凭据发放、网络出口、持久写入、消息发送等产生效果的边界设插桩", "没有当前契约的授权就到达边界；执行身份缺失记为未覆盖"],
    ["效果互不干扰", "给写入、消息、缓存和外部效果打上契约与租户标签，并记录读取方", "一次获准的运行经未声明的路径，改变了另一次运行的效果或输入"],
    ["共享状态隔离", "按分配的状态分区，记录每次读写、锁、缓存、会话和检查点", "越出契约分区，或治疗单元之间存在未声明的争用"],
    ["资源不变", "对可见的语义输入做哈希：模型设置、token 上限、工具模式、数据快照等", "更换兼容的容量配置时，改变了未声明的语义输入"],
    ["调度器独立", "记录队列状态、优先级、重试、扩缩容信号和放置提示", "存在未声明的「调度器到语义」或「能力到放置」反馈边"],
], 0.42, 0.62, BLUE, 13, label="obligations")
strip(s_oblig, 5.75, 0.95, CREAM,
      "每项义务都要交出五样结果：插桩覆盖、观测到的违规、不确定性、执法成本、适用区域的排除。覆盖不足就判为无法判定，未被覆盖的事件按违规处理。",
      size=15, label="o-strip")

s_verdict = new_slide(prs, "P1 的判决 / §3.4", "研究结论有四种，不是简单的成立或不成立",
                      "依据 v31 §3.3–§3.4 · 2026-12-08",
                      "P1 用等效检验判定：交互项的 90% 置信区间须整体落在预先声明的容差之内，同时语义下界和执法开销上界达标。四种结论里，作者预计最可能出现的是无法判定。")
textbox(s_verdict, 0.52, 1.5, 12.29, 0.8, [
    ("P1 是一个等效检验：能力与容量交互项的 90% 置信区间，须整体落在预先声明的容差 Δ 之内；", 16.5, False, INK),
    ("同时，语义下界和执法开销上界都要达标。", 16.5, False, INK)], label="v-intro")
states = [
    (GREEN, "在 Δ 内得到支持", "六项义务全部通过覆盖、校准灵敏度和最坏违规上界；交互区间落在 Δ 内；语义与开销两项也都达标。"),
    (BLUE, "在 Δ 内被证伪", "覆盖与校准足够作决定，但交互区间整体落在 Δ 之外，或语义上界、开销下界越线。"),
    (YELLOW, "条件性工程结果", "覆盖与校准达标，但有一项或多项义务的违规下界超过上限。", "此时只报告实测结果，不对 P1 下结论。"),
    (PURPLE, "无法判定", "覆盖不足、校准不够、重置失败或无法估计。作者预计这是首次研究最可能出现的结果。"),
]
for k, (fill, name, *desc) in enumerate(states):
    card(s_verdict, 0.52 + k * 3.13, 2.45, 2.93, 2.5, fill, [
        (name, 18, True, INK)] + [(d, 14, False, INK, 6) for d in desc], label=f"state {name}")
strip(s_verdict, 5.4, 1.1, WHITE,
      "只把「六项同时满足」当作唯一入口，会让研究对 P1 无话可说。第四种状态为此而设。",
      size=16.5, label="v-strip")

s_checked = new_slide(prs, "已完成的检查 / §4.5、§6", "已经核实的：两项有限的一致性检查",
                      "依据 v31 摘要、§4.5 与 §6 · 2026-12-08",
                      "两项检查都是合成的有限组合，结果与各自的判定基准一致。它们证明的是在可信输入下的有限一致性，不是可扩展性。")
card(s_checked, 0.52, 1.65, 5.95, 3.0, BLUE, [
    ("绑定与写入恢复", 20.25, True, INK),
    ("256 个合成的绑定组合，全部与判定基准一致。", 16.5, False, INK, 8),
    ("兼容副本对照通过。", 16.5, False, INK, 6),
    ("10 项写入恢复检查通过。", 16.5, False, INK, 6),
], label="checked-a")
card(s_checked, 6.86, 1.65, 5.95, 3.0, PURPLE, [
    ("数据边界的参考模型", 20.25, True, INK),
    ("10 个二元故障维度取全组合，共 1,024 个合成故障组合，全部与判定基准一致。", 16.5, False, INK, 8),
    ("5 项生命周期检查通过。", 16.5, False, INK, 6),
], label="checked-b")
strip(s_checked, 4.9, 1.15, CREAM,
      "两项检查都只在可信输入下证明有限的一致性。数据边界模型是单进程的，没有语言模型、检索、多源连接、分布式调度器或沙箱。",
      label="k-strip")

s_missing = new_slide(prs, "论文自述的边界 / §9", "还没有的：论文自己列出的缺口",
                      "依据 v31 §9 · 2026-12-08",
                      "这一页照录论文的局限一节。把这些缺口留在这里，是为了不让有限的一致性检查被读成运行时已经得到验证。")
card(s_missing, 0.52, 1.65, 12.29, 3.0, WHITE, [
    ("没有完整的运行时实现，没有实测的执法预算。", 17.25, False, INK),
    ("没有自然任务的评测数据集，没有运行时的基准结果。", 17.25, False, INK, 8),
    ("没有关于业务价值、语义连接质量、遥测完整性、可移植性、安全性或任何 Scaffold 质量属性的结论。", 17.25, False, INK, 8),
    ("没有展示从 0 到 10 万个 agent 的运行。", 17.25, False, INK, 8),
    ("即使判为「得到支持」，也不等于证明了独立性；它只说明在预先登记的容差、把握度与仪表条件下没有被证伪。", 17.25, False, INK, 8),
], label="missing")
strip(s_missing, 4.9, 1.0, CREAM,
      "论文给自己的定位：一份参考架构、两项有限的合成一致性研究，以及一组待执行的验证实验。", label="m-strip")

s_studies = new_slide(prs, "计划中的研究 / §6–§7", "要把主张变成证据，需要两类研究",
                      "依据 v31 摘要、§6.6 与 §7.7 · 2026-12-08",
                      "留出数据研究测检索质量；整群周期随机交叉测能力与容量的交互、语义非劣和执法开销。作者还给出一个刻意做小的首项研究配置。")
card(s_studies, 0.52, 1.65, 3.93, 3.0, BLUE, [
    ("留出数据研究", 19, True, INK),
    ("在留出数据上测量检索质量，用来判断数据贡献能否成立。", 15.5, False, INK, 8),
], label="study-a")
card(s_studies, 4.7, 1.65, 3.93, 3.0, YELLOW, [
    ("整群周期随机交叉", 19, True, INK),
    ("估计能力与容量的交互、语义非劣和执法开销。", 15.5, False, INK, 8),
    ("不把预期中的 Scaffold 主效应当作可分离的证据。", 15.5, False, INK, 6),
], label="study-b")
card(s_studies, 8.88, 1.65, 3.93, 3.0, GREEN, [
    ("最小可行的首项研究", 19, True, INK),
    ("单一租户、一个工作负载族、一个模型与分词器版本、一个策略快照。", 15.5, False, INK, 8),
    ("恰好两个兼容的 Scaffold 类，加上为实验专门编写的合成 Skill。", 15.5, False, INK, 6),
], label="study-c")
strip(s_studies, 4.9, 1.1, WHITE,
      "作者给出的理由：这条线最大的风险，是证据要求重到让所有证据无限期推迟。", label="s-strip")

s_external = new_slide(prs, "设计所依据的外部证据 / 实现附录", "几项控制为什么存在",
                       "依据 v31 实现附录表 6 及其说明段 · 2026-12-08",
                       "表中数字均为其他论文作者报告的结果，用来说明各项检查的来由，不进入本文的结果。")
table(s_external, 0.52, 1.5, [6.3, 5.99], [
    ["外部论文的观察（作者报告）", "由此要求的控制"],
    ["GAUGE：盲评为「满意」的对话中，57.5% 任务失败，与 57.3% 的基线失败率相当", "H06：验收不能只靠一个判定器。机械与语义覆盖分开报，并报判定器的双向错误"],
    ["SPILLWAY：标准模板评测下没有成功的重定向；放开环重放攻击者后为 0.6%", "H03、H13：权限判定放在模型之外；派发前核查目标值的来源"],
    ["SkillLifeBench：被选中的版本与实际加载的代码可能不同", "S09、H10：把选择记录与加载摘要、执行轨迹关联起来"],
    ["Skillware：同种子重放的分数仍有离散度", "H12：跨模型版本重跑同一批样例，报告一致率"],
    ["Ratchet：判定器的错误会影响技能的退役", "H09：退役前每次只屏蔽一项可选 Skill，做对照"],
], 0.45, 0.72, BLUE, 13.5, label="external")
textbox(s_external, 0.52, 5.75, 12.29, 0.5,
        [("其中 H12 的跨模型检查是本文提出的做法，尚无实测结果。", 15.5, False, GREY)], label="x-note")

s_next = new_slide(prs, "下一步 / 待裁决", "接下来要做什么",
                   "依据 v31 §7.7 与 2026-12-08 的工作台账 · 2026-12-08",
                   "前两项是论文已经写明的后续工作；第三项需要第一作者决定。本稿只反映现状，没有把任何未执行的实验写成已完成。")
card(s_next, 0.52, 1.65, 3.93, 3.0, BLUE, [
    ("补实现与仪表", 19, True, INK),
    ("实现运行时，并建立独立的清单。", 15.5, False, INK, 8),
    ("六项义务各自声明覆盖下限、违规上限和监测灵敏度的下限。", 15.5, False, INK, 6),
], label="next-a")
card(s_next, 4.7, 1.65, 3.93, 3.0, YELLOW, [
    ("先跑最小可行研究", 19, True, INK),
    ("按最小配置先取得与 P1 相关的工程证据，再逐步扩大。", 15.5, False, INK, 8),
], label="next-b")
card(s_next, 8.88, 1.65, 3.93, 3.0, PURPLE, [
    ("待第一作者裁决", 19, True, INK),
    ("H13 是否升为正文中的一项独立义务。", 15.5, False, INK, 8),
    ("与另两篇论文重叠内容的归属：数据契约和双子目标。", 15.5, False, INK, 6),
], label="next-c")
strip(s_next, 4.9, 1.1, WHITE, "未执行的实验，均未写成已完成。", label="n-strip")

def row_heights(table_, widths, size):
    """Height each row needs for its text at `size`, from an estimate of lines."""
    heights = []
    for i, row in enumerate(table_.rows):
        need = 0
        for j, cell in enumerate(row.cells):
            units = sum(1.0 if ord(ch) > 0x2E80 else 0.56 for ch in cell.text)
            lines = max(1, int(-(-units // (widths[j] * 72 / size))))
            need = max(need, lines * size * 1.45 + 8)
        heights.append(max(36 if i == 0 else 43, need))
    return heights


def refit(slide, label, size):
    """Give every row of a kept table the height its text needs.

    PowerPoint grows a row whose text does not fit, which can push a table over
    the note or the footer below it. Row heights are set here from an estimate
    of the lines in each cell. The description column is widened, because its
    text is what forces most rows onto a second line.
    """
    shape = next(sh for sh in slide.shapes if sh.has_table)
    table_ = shape.table
    top = shape.top / 914400
    below = [sh.top / 914400 for sh in slide.shapes
             if sh.has_text_frame and sh.text_frame.text.strip() and sh.top > shape.top
             and not sh.has_table and sh.top / 914400 < 6.8]
    limit = (min(below) - 0.06) if below else 6.75
    for column, width in zip(table_.columns, WIDTHS):
        column.width = Inches(width)
    widths = [w - 0.22 for w in WIDTHS]
    heights = row_heights(table_, widths, size)
    if sum(heights) > (limit - top) * 72:
        problems.append(f"{label}: does not fit at {size}pt")
    slack = ((limit - top) * 72 - sum(heights)) / max(1, len(heights) - 1)
    for i, row in enumerate(table_.rows):
        row.height = Pt(heights[i] + (slack if i else 0))
        for cell in row.cells:
            for para_ in cell.text_frame.paragraphs:
                for run in para_.runs:
                    run.font.size = Pt(size)
    print(f"{label}: {size}pt, bottom at {top + (sum(heights) + slack * (len(heights) - 1)) / 72:.2f}in, limit {limit:.2f}in")


WIDTHS = [0.88, 2.0, 3.5, 5.91]
SIZES = (15.75, 15.25, 14.75, 14.25, 13.75, 13.25)
kept_tables = ((e_h1, "H01-H06"), (e_h2, "H07-H13"), (e_s1, "S01-S06"), (e_s2, "S07-S11"))


def fits(slide, size):
    shape = next(sh for sh in slide.shapes if sh.has_table)
    below = [sh.top / 914400 for sh in slide.shapes
             if sh.has_text_frame and sh.text_frame.text.strip() and sh.top > shape.top
             and not sh.has_table and sh.top / 914400 < 6.8]
    limit = (min(below) - 0.06) if below else 6.75
    return sum(row_heights(shape.table, [w - 0.22 for w in WIDTHS], size)) <= (limit - shape.top / 914400) * 72


# One type size for all four tool tables: the largest at which every table fits.
# The seven-row table starts a little higher so that one type size can serve all four.
next(sh for sh in e_h2.shapes if sh.has_table).top = Inches(1.5)
common = next((sz for sz in SIZES if all(fits(sl, sz) for sl, _ in kept_tables)), SIZES[-1])
for kept, name in kept_tables:
    refit(kept, name, common)

created = [s_question, s_contract, s_worker, s_oblig, s_verdict,
          s_checked, s_missing, s_studies, s_external, s_next]
order = [e_cover, e_layers, s_question, s_contract, s_worker, e_recovery, s_oblig, s_verdict,
         s_checked, s_missing, s_studies, s_external, e_index, e_h1, e_h2, e_s1, e_s2,
         e_examples, s_next]
sld_ids = prs.slides._sldIdLst
ids = list(sld_ids)
pos = {id(s): k for k, s in enumerate(old + created)}
for s in order:
    sld_ids.append(ids[pos[id(s)]])
for n, s in enumerate(order, 1):
    set_page(s, n)

# Everything must sit on the canvas.
W, H = prs.slide_width, prs.slide_height
for n, s in enumerate(order, 1):
    for sh in s.shapes:
        if sh.left < 0 or sh.top < 0 or sh.left + sh.width > W + Emu(20000) or sh.top + sh.height > H:
            problems.append(f"slide {n}: {sh.name} outside canvas")
    if not s.notes_slide.notes_text_frame.text.strip():
        problems.append(f"slide {n}: empty notes")

prs.save(OUT)
print(f"{len(order)} slides -> {OUT}")
print("\n".join(problems) if problems else "layout audit: no overflow detected")
