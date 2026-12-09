"""Build the industry deck for the v31 Agentic Runtime paper.

Run `python3 build_industry_deck.py` from this directory. deckkit.py must sit
next to this file; the illustrations come from the 2026-10-26 Agent Calibration
deck (override the folder with DECK_ASSETS).

Every statement is taken from the v31 manuscript at the commit recorded in the
notes. Numbers reported by other papers are labelled as such. No slide presents
a proposed experiment as completed.
"""

import os
from pathlib import Path

from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

import deckkit as dk
from deckkit import BLUE, COPPER, GRAY, MINT, NAVY, P_BLUE, P_GREEN, P_LILAC, P_ROSE, P_SAND, RED, TEAL, WHITE

HERE = Path(__file__).resolve().parent
OUT = HERE / "agentic-runtime-v31-industry-zh-20261209.pptx"
OLD = HERE / "agentic-runtime-v31-harness-scaffold-zh.pptx"
ASSETS = Path(os.environ.get(
    "DECK_ASSETS",
    "/Users/yaxiaoyliu/Documents/github-repos/obsidian-vault/Agent Calibration/"
    "presentations/2026-10-26-industry-visual/assets"))

SHA = "5a7e13690730fd4f2226f3cea458c38fe31fb8b8"
SRC = (f"https://github.com/rootliu/agentic-scaling-architecture/blob/{SHA}"
       "/academy/agentic-runtime-preprint/manuscript-v31/source/main.tex")
CAT = SRC.replace("main.tex", "tool-catalogue.tex")
FOOT = "AGENTIC RUNTIME  /  v31  /  INDUSTRY"
NOTE_TABLE = "v31 表 6，按原编号摘编。常见实现举例说明职责，采用率待测。"

prs = dk.new_deck()

old = Presentation(OLD)


def rows_of(index):
    t = next(sh.table for sh in old.slides[index - 1].shapes if sh.has_table)
    return [[c.text.strip() for c in r.cells] for r in t.rows]


# 1 Cover: title above the industrial panorama, one-line summary over the water.
s = dk.blank(prs)
dk.picture(s, ASSETS / "industrial-landscape.png", 0, 1.3, dk.W, 6.2,
           crop={"top": 0.07, "bottom": 0.104})
dk.textbox(s, 0.60, 0.24, 9.0, 0.38,
           [("面向工业交付的参考架构  /  v31 修订稿", 17.25, True, TEAL)], label="cover kicker")
dk.textbox(s, 0.60, 0.66, 10.0, 0.82, [("三层 Agentic Runtime", 40.5, True, NAVY)],
           label="cover title")
dk.textbox(s, 9.0, 0.30, 3.75, 0.3, [("工业界讲解版  ·  2026.12.09", 13.5, False, GRAY)],
           align=PP_ALIGN.RIGHT, label="cover version")
dk.tag(s, 0.58, 6.62, 9.6, 0.52,
       "Skill 规定交付物  ·  Harness 准入与验收  ·  Scaffold 隔离执行",
       fill=WHITE, color=NAVY, size=17.25)
dk.footer(s, "")
dk.set_notes(s, "这一版按论文现状讲解。先说论文要回答的问题，再看三层结构、契约、六项可测义务和四种研究结论；"
                "已核实的只有两项有限的一致性检查，其余仍是设计。", SRC + " 摘要")

# 2 The question
s = dk.slide(prs, "论文要回答的问题  /  摘要与 §1", "换了模型、加了工具，能力和容量能否分开扩展？", FOOT,
             "论文沿两条轴看变化：任务获准的能力，和运行这些能力的容量。中心假设是两句问话，"
             "文末明确写明尚未经过实证检验。", sources=SRC + " 摘要、§1")
dk.card(s, 0.58, 1.62, 5.89, 2.05, [
    ("两条变化轴", 20.25, True, NAVY),
    ("能力：本次任务获准调用哪些行为。", 17.25, False, NAVY, 8),
    ("容量：有多少算力与实例可以运行它们。", 17.25, False, NAVY, 6),
], fill=P_SAND, label="axes")
dk.card(s, 6.86, 1.62, 5.89, 2.05, [
    ("中心假设", 20.25, True, NAVY),
    ("兼容的容量变化，是否保持语义结果不变？", 17.25, False, NAVY, 8),
    ("能力变化，是否在声明的容差和执法预算内，", 17.25, False, NAVY, 4),
    ("保持容量响应？", 17.25, False, NAVY, 2),
], fill=P_BLUE, label="hypothesis")
dk.card(s, 0.58, 3.95, 12.17, 1.0, [
    ("论文自己的结论：可分离性假设尚未经过实证检验。已经完成的只是两项有限的一致性检查。", 18, False, NAVY)],
    fill=P_LILAC, label="untested", anchor=MSO_ANCHOR.MIDDLE)
dk.textbox(s, 0.58, 5.25, 12.17, 0.9, [
    ("论文的贡献是一项设计：让业务能力、运行治理、物理执行和数据治理保持可区分，"
     "并由 Harness 解析一份类型化契约。", 18, False, TEAL)], label="contribution")

# 3 Three layers over the stacked-plates illustration
s = dk.blank(prs)
dk.picture(s, ASSETS / "calibration-layers.png")
dk.textbox(s, dk.LEFT, 0.29, 6.0, 0.31, [("三层结构  /  摘要与 §4", 12.75, True, TEAL)], label="kicker")
dk.textbox(s, dk.LEFT - 0.02, 0.78, 6.0, 0.69, [("三层各管一件事", 33.75, True, NAVY)], label="title")
layers = [
    (COPPER, "SKILL", "Skill-as-Code", ["规定交付物：声明业务能力与验收条件"]),
    (TEAL, "HARNESS", "Harness", ["逻辑准入与验收", "判定动作能否执行，核验结果"]),
    (BLUE, "SCAFFOLD", "Scaffold", ["物理执行：隔离执行，记录证据"]),
]
for k, (color, label, name, desc) in enumerate(layers):
    y = 1.80 + k * 1.42
    dk.box(s, 0.62, y, 0.07, 1.08, color)
    dk.textbox(s, 0.84, y - 0.02, 3.5, 0.26, [(label, 12.75, True, color)], label=f"label {k}")
    dk.textbox(s, 0.82, y + 0.22, 3.7, 0.46, [(name, 24, True, NAVY)], label=f"name {k}")
    dk.textbox(s, 0.82, y + 0.70, 3.7, 0.6, [(d, 15, False, GRAY) for d in desc], label=f"desc {k}")
dk.textbox(s, 0.62, 6.30, 3.9, 0.6, [("三层之外，是受治理的外部数据底座：版本化的输入、制品与回执。",
                                        13.5, False, GRAY)], label="substrate")
dk.footer(s, FOOT)
dk.set_notes(s, "Skill 是业务能力，规定交付物和验收条件；Harness 负责逻辑上的准入与验收；Scaffold 负责物理执行和留证。"
                "论文把三者与外部数据底座分开，是为了让每一层的变化可以单独检验。", SRC + " 摘要、§4")

# 4 The contract
s = dk.slide(prs, "Harness 契约  /  §4.1", "一次获准的运行，由一份契约钉住", FOOT,
             "契约有六个字段。每个字段可序列化、可检查、可单独拒绝；准入被拒时给出原因，且不产生外部效果。",
             lead="对每次获准的运行，Harness 给出一份已解析的契约 C =〈I, O, G, A, B, V〉。",
             sources=SRC + " §4.1")
fields = [
    ("I / O", "类型化输入与输出", "运行层面的输入、输出，以及输出所表达的验收条件"),
    ("G", "激活的 Skill 图", "本次运行实际走的路径"),
    ("A", "权限与效果集合", "允许哪些外部效果，各自需要什么证据"),
    ("B", "资源与放置约束", "资源、时间、token、成本、并发、放置与隔离"),
    ("V", "回放所需的版本", "策略、模型、注册表、数据快照、校验器与轨迹"),
]
for k, (code, name, desc) in enumerate(fields):
    x = 0.58 + (k % 3) * 4.13
    y = 2.10 + (k // 3) * 1.50
    dk.card(s, x, y, 3.91, 1.38, [(f"{code}   {name}", 17.25, True, NAVY), (desc, 14, False, NAVY, 4)],
            fill=P_BLUE, label=f"field {code}", anchor=MSO_ANCHOR.MIDDLE)
dk.card(s, 8.84, 3.60, 3.91, 1.38, [
    ("准入被拒时", 17.25, True, NAVY),
    ("给出原因，并且不产生任何外部效果。每个字段都可单独拒绝。", 14, False, NAVY, 4)],
    fill=P_SAND, label="rule card", anchor=MSO_ANCHOR.MIDDLE)
dk.strip(s, 5.25, "契约是可检查的单位：完全中介、回放，以及能力到容量的绑定，都在它上面接受检验。",
         h=0.9, fill=P_LILAC, size=18, label="c-strip")
dk.set_notes(s, "契约把一次运行钉住：输入输出、激活的 Skill 图、权限与效果、资源约束，以及回放所需的版本。"
                "六个字段都可以单独拒绝，这是后面所有检查能够成立的前提。", SRC + " §4.1")

# 5 Worker replacement
s = dk.slide(prs, "能力到容量的绑定  /  §4.2", "什么时候可以换一台机器执行同一个节点？", FOOT,
             "同一个信任区内增加 worker 可以缩短排队；但读了更新的账本、换了分词器或重复发布，就改变了任务。"
             "退出码区分不了这些情况，所以要在派发时比较，并在执行后留证。", sources=SRC + " §4.2")
dk.card(s, 0.58, 1.62, 5.89, 3.3, [
    ("例子：月度对账", 20.25, True, NAVY),
    ("读取两份账本快照，发布一份差异表。", 16.5, False, NAVY, 8),
    ("在同一信任区增加一个 worker：可以缩短排队时间。", 16.5, False, NAVY, 8),
    ("读了更新的账本、换了分词器、或发布了第二次：任务变了。", 16.5, False, NAVY, 8),
    ("进程退出码为 0，区分不了这三种情况。", 16.5, True, NAVY, 8),
], fill=P_SAND, label="worker-left")
dk.card(s, 6.86, 1.62, 5.89, 3.3, [
    ("谁来判定", 20.25, True, NAVY),
    ("Harness 规定哪些物理替换不改变获准的节点。", 16.5, False, NAVY, 8),
    ("Scaffold 返回实际运行该节点的 worker 的证据。", 16.5, False, NAVY, 6),
    ("派发时逐项比较：", 16.5, True, NAVY, 8),
    ("隔离区与局部性 · 当前租约纪元 · 未过期的证明 · 已加载的制品摘要 · 允许的模型配置", 15, False, NAVY, 4),
], fill=P_BLUE, label="worker-right")
dk.strip(s, 5.15, "选择记录写的是 v1，实际执行的可能是 v0。所以核对的是加载时的摘要，不只是被选中的版本。",
         h=0.95, fill=WHITE, outline=GRAY, color=NAVY, size=17.25, label="w-strip")

# 6 Recovery example over the two-rail illustration
s = dk.blank(prs)
dk.picture(s, ASSETS / "trajectory-repair.png")
dk.textbox(s, dk.LEFT, 0.29, 8.0, 0.31, [("恢复示例  /  §5.2", 12.75, True, TEAL)], label="kicker")
dk.textbox(s, dk.LEFT - 0.02, 0.78, 9.0, 0.69, [("发布超时后，恢复到哪里才可以继续？", 33.75, True, NAVY)],
           label="title")
dk.tag(s, 3.25, 2.58, 4.2, 0.5, "写入超时：上一次提交了吗？", fill=WHITE, color=NAVY, size=16.5)
dk.tag(s, 8.30, 3.38, 3.6, 0.5, "受影响的下游步骤暂缓", fill=WHITE, color=NAVY, size=16.5)
dk.tag(s, 1.20, 5.60, 4.6, 0.55, "H10 检查点：恢复哪一步？", fill=NAVY, color=WHITE, size=16.5)
dk.tag(s, 6.40, 5.60, 4.8, 0.55, "S11 环境快照：恢复哪台机器？", fill=MINT, color=NAVY, size=16.5)
dk.textbox(s, 0.58, 6.33, 12.17, 0.4, [
    ("确认首次写入已终止且不会提交，或目标系统能按同一键和载荷原子去重，才可考虑重试。", 18, False, TEAL)],
    label="retry rule")
dk.textbox(s, 0.58, 6.70, 12.17, 0.32, [
    ("状态不明且无法去重时，暂停核对；新派发还需要有效绑定和剩余预算。", 13.5, False, GRAY)], label="retry note")
dk.footer(s, FOOT)
dk.set_notes(s, "发布超时之后，要分别回答三个问题：工作流恢复到哪一步，环境恢复到哪台机器，上一次写入到底有没有提交。"
                "前两项由检查点和环境快照解决，第三项要靠外部系统的权威回执；回执不明时不能直接重发。",
             SRC + " §5.2（工作流恢复、环境恢复与写入回执）")

# 7 Six obligations
s = dk.slide(prs, "六项可测义务  /  §5", "六项条件都要测量，不能靠架构图打分", FOOT,
             "六项义务各由插桩来度量。每项都要事先声明覆盖下限、违规上限和监测灵敏度的下限。"
             "覆盖不足就判为无法判定，未被覆盖的事件按违规处理。", sources=SRC + " §5")
dk.table(s, 0.58, 1.5, [2.35, 5.0, 4.82], [
    ["义务", "它检查什么", "什么算违规"],
    ["类型化闭合", "激活路径上的节点、输入、输出、工具、数据源、权限和外部效果，逐项列入清单并与契约关联",
     "出现类型化包里没有的操作，包括未单独获准的动态节点"],
    ["完全中介", "在工具派发、凭据发放、网络出口、持久写入、消息发送等产生效果的边界设插桩",
     "没有当前契约的授权就到达边界；执行身份缺失记为未覆盖"],
    ["效果互不干扰", "给写入、消息、缓存和外部效果打上契约与租户标签，并记录读取方",
     "一次获准的运行经未声明的路径，改变了另一次运行的效果或输入"],
    ["共享状态隔离", "按分配的状态分区，记录每次读写、锁、缓存、会话和检查点",
     "越出契约分区，或治疗单元之间存在未声明的争用"],
    ["资源不变", "对可见的语义输入做哈希：模型设置、token 上限、工具模式、数据快照等",
     "更换兼容的容量配置时，改变了未声明的语义输入"],
    ["调度器独立", "记录队列状态、优先级、重试、扩缩容信号和放置提示",
     "存在未声明的「调度器到语义」或「能力到放置」反馈边"],
], size=12.75, head_size=14, min_h=0.5, pad_v=0.05, limit=5.66, label="obligations", alt_fill=WHITE)
dk.strip(s, 5.86, "每项义务都要交出五样结果：插桩覆盖、观测到的违规、不确定性、执法成本、适用区域的排除。",
         h=0.8, fill=P_LILAC, size=16.5, label="o-strip")

# 8 Four verdicts
s = dk.slide(prs, "P1 的判决  /  §3.4", "研究结论有四种，不是简单的成立或不成立", FOOT,
             "P1 用等效检验判定：交互项的 90% 置信区间须整体落在预先声明的容差之内，同时语义下界和执法开销上界达标。"
             "四种结论里，作者预计最可能出现的是无法判定。", sources=SRC + " §3.3–§3.4")
dk.textbox(s, 0.58, 1.48, 12.17, 0.85, [
    ("P1 是一个等效检验：能力与容量交互项的 90% 置信区间，须整体落在预先声明的容差 Δ 之内；", 16.5, False, NAVY),
    ("同时，语义下界和执法开销上界都要达标。", 16.5, False, NAVY)], label="v-intro")
states = [
    (P_GREEN, "在 Δ 内得到支持", ["六项义务全部通过覆盖、校准灵敏度和最坏违规上界；交互区间落在 Δ 内；语义与开销两项也都达标。"]),
    (P_BLUE, "在 Δ 内被证伪", ["覆盖与校准足够作决定，但交互区间整体落在 Δ 之外，或语义上界、开销下界越线。"]),
    (P_SAND, "条件性工程结果", ["覆盖与校准达标，但有一项或多项义务的违规下界超限。", "此时只报告实测结果，不对 P1 下结论。"]),
    (P_LILAC, "无法判定", ["覆盖不足、校准不够、重置失败或无法估计。作者预计这是首次研究最可能出现的结果。"]),
]
for k, (fill, name, desc) in enumerate(states):
    dk.card(s, 0.58 + k * 3.08, 2.50, 2.93, 2.55, [(name, 18, True, NAVY)] + [(d, 14, False, NAVY, 6) for d in desc],
            fill=fill, label=f"state {name}")
dk.strip(s, 5.30, "只把「六项同时满足」当作唯一入口，会让研究对 P1 无话可说。第四种状态为此而设。",
         h=0.8, fill=WHITE, outline=GRAY, color=TEAL, size=17.25, bold=False, label="v-strip")

# 9 What the checks established
s = dk.slide(prs, "已完成的检查  /  §4.5、§6", "已经核实的：两项有限的一致性检查", FOOT,
             "两项检查都是合成的有限组合，结果与各自的判定基准一致。它们证明的是在可信输入下的有限一致性，不是可扩展性。",
             sources=SRC + " 摘要、§4.5 与 §6")
dk.card(s, 0.58, 1.62, 5.89, 3.1, [
    ("绑定与写入恢复", 20.25, True, NAVY),
    ("256 个合成的绑定组合，全部与判定基准一致。", 16.5, False, NAVY, 8),
    ("兼容副本对照通过。", 16.5, False, NAVY, 6),
    ("10 项写入恢复检查通过。", 16.5, False, NAVY, 6),
], fill=P_BLUE, label="checked-a")
dk.card(s, 6.86, 1.62, 5.89, 3.1, [
    ("数据边界的参考模型", 20.25, True, NAVY),
    ("10 个二元故障维度取全组合，共 1,024 个合成故障组合，全部与判定基准一致。", 16.5, False, NAVY, 8),
    ("5 项生命周期检查通过。", 16.5, False, NAVY, 6),
], fill=P_LILAC, label="checked-b")
dk.strip(s, 4.95, "两项检查都只在可信输入下证明有限的一致性。数据边界模型是单进程的，没有语言模型、检索、多源连接、分布式调度器或沙箱。",
         h=1.1, fill=P_SAND, size=17.25, label="k-strip")

# 10 Stated gaps
s = dk.slide(prs, "论文自述的边界  /  §9", "还没有的：论文自己列出的缺口", FOOT,
             "这一页照录论文的局限一节。把这些缺口留在这里，是为了不让有限的一致性检查被读成运行时已经得到验证。",
             sources=SRC + " §9")
dk.card(s, 0.58, 1.62, 12.17, 3.35, [
    ("没有完整的运行时实现，没有实测的执法预算。", 17.25, False, NAVY),
    ("没有自然任务的评测数据集，没有运行时的基准结果。", 17.25, False, NAVY, 8),
    ("没有关于业务价值、语义连接质量、遥测完整性、可移植性、安全性或任何 Scaffold 质量属性的结论。", 17.25, False, NAVY, 8),
    ("没有展示从 0 到 10 万个 agent 的运行。", 17.25, False, NAVY, 8),
    ("即使判为「得到支持」，也不等于证明了独立性；它只说明在预先登记的容差、把握度与仪表条件下没有被证伪。", 17.25, False, NAVY, 8),
], fill=WHITE, outline=GRAY, label="missing")
dk.strip(s, 5.20, "论文给自己的定位：一份参考架构、两项有限的合成一致性研究，以及一组待执行的验证实验。",
         h=0.9, fill=P_LILAC, size=17.25, label="m-strip")

# 11 Planned studies
s = dk.slide(prs, "计划中的研究  /  §6–§7", "要把主张变成证据，需要两类研究", FOOT,
             "留出数据研究测检索质量；整群周期随机交叉测能力与容量的交互、语义非劣和执法开销。"
             "作者还给出一个刻意做小的首项研究配置。", sources=SRC + " 摘要、§6.6 与 §7.7")
dk.card(s, 0.58, 1.62, 3.91, 3.1, [
    ("留出数据研究", 19, True, NAVY),
    ("在留出数据上测量检索质量，用来判断数据贡献能否成立。", 15.5, False, NAVY, 8),
], fill=P_BLUE, label="study-a")
dk.card(s, 4.71, 1.62, 3.91, 3.1, [
    ("整群周期随机交叉", 19, True, NAVY),
    ("估计能力与容量的交互、语义非劣和执法开销。", 15.5, False, NAVY, 8),
    ("不把预期中的 Scaffold 主效应当作可分离的证据。", 15.5, False, NAVY, 6),
], fill=P_SAND, label="study-b")
dk.card(s, 8.84, 1.62, 3.91, 3.1, [
    ("最小可行的首项研究", 19, True, NAVY),
    ("单一租户、一个工作负载族、一个模型与分词器版本、一个策略快照。", 15.5, False, NAVY, 8),
    ("恰好两个兼容的 Scaffold 类，加上为实验专门编写的合成 Skill。", 15.5, False, NAVY, 6),
], fill=P_GREEN, label="study-c")
dk.strip(s, 4.95, "作者给出的理由：这条线最大的风险，是证据要求重到让所有证据无限期推迟。",
         h=1.0, fill=WHITE, outline=GRAY, color=NAVY, size=17.25, bold=False, label="s-strip")

# 12 External evidence behind the controls
s = dk.slide(prs, "设计所依据的外部证据  /  实现附录", "几项控制为什么存在", FOOT,
             "表中数字均为其他论文作者报告的结果，用来说明各项检查的来由，不进入本文的结果。",
             sources=SRC + " 实现附录表 6 及其说明段")
dk.table(s, 0.58, 1.5, [6.3, 5.87], [
    ["外部论文的观察（作者报告）", "由此要求的控制"],
    ["GAUGE：盲评为「满意」的对话中，57.5% 任务失败，与 57.3% 的基线失败率相当",
     "H06：验收不能只靠一个判定器。机械与语义覆盖分开报，并报判定器的双向错误"],
    ["SPILLWAY：标准模板评测下没有成功的重定向；放开环重放攻击者后为 0.6%",
     "H03、H13：权限判定放在模型之外；派发前核查目标值的来源"],
    ["SkillLifeBench：被选中的版本与实际加载的代码可能不同",
     "S09、H10：把选择记录与加载摘要、执行轨迹关联起来"],
    ["Skillware：同种子重放的分数仍有离散度", "H12：跨模型版本重跑同一批样例，报告一致率"],
    ["Ratchet：判定器的错误会影响技能的退役", "H09：退役前每次只屏蔽一项可选 Skill，做对照"],
], size=13.5, head_size=14, min_h=0.5, label="external", alt_fill=WHITE)
dk.textbox(s, 0.58, 5.85, 12.17, 0.5, [
    ("其中 H12 的跨模型检查是本文提出的做法，尚无实测结果。", 15, False, GRAY)], label="x-note")

# 13 Next steps
s = dk.slide(prs, "下一步  /  §7.7 与工作台账", "接下来要做什么", FOOT,
             "前两项是论文已经写明的后续工作；第三项需要作者决定。本稿只反映现状，没有把任何未执行的实验写成已完成。",
             sources=SRC + " §7.7；2026-12-08 工作台账")
dk.card(s, 0.58, 1.62, 3.91, 3.1, [
    ("补实现与仪表", 19, True, NAVY),
    ("实现运行时，并建立独立的清单。", 15.5, False, NAVY, 8),
    ("六项义务各自声明覆盖下限、违规上限和监测灵敏度的下限。", 15.5, False, NAVY, 6),
], fill=P_BLUE, label="next-a")
dk.card(s, 4.71, 1.62, 3.91, 3.1, [
    ("先跑最小可行研究", 19, True, NAVY),
    ("按最小配置先取得与 P1 相关的工程证据，再逐步扩大。", 15.5, False, NAVY, 8),
], fill=P_SAND, label="next-b")
dk.card(s, 8.84, 1.62, 3.91, 3.1, [
    ("待作者裁决", 19, True, NAVY),
    ("H13 是否升为正文中的一项独立义务。", 15.5, False, NAVY, 8),
    ("与另两篇论文重叠内容的归属：数据契约和双子目标。", 15.5, False, NAVY, 6),
], fill=P_LILAC, label="next-c")
dk.strip(s, 4.95, "未执行的实验，均未写成已完成。", h=1.0, fill=WHITE, outline=GRAY,
         color=TEAL, size=17.25, bold=False, label="n-strip")

# 14 Closing
s = dk.blank(prs)
dk.textbox(s, 0.60, 1.05, 8.0, 0.4, [("AGENTIC RUNTIME  /  v31", 15, True, TEAL)], label="closing kicker")
dk.textbox(s, 0.60, 1.65, 11.6, 1.1, [("三层 Agentic Runtime", 52.5, True, NAVY)], label="closing title")
dk.textbox(s, 0.60, 2.80, 11.6, 1.4, [
    ("一份参考架构、两项有限的合成一致性研究，", 30, True, NAVY),
    ("以及一组待执行的验证实验。", 30, True, NAVY)], label="closing statement")
for k, (num, label) in enumerate([("6 项", "可测义务（§5）"), ("2 项", "有限的一致性检查（§4.5、§6）"),
                                  ("4 种", "研究结论（§3.4）")]):
    x = 0.60 + k * 4.05
    dk.textbox(s, x, 4.55, 3.8, 0.85, [(num, 40.5, True, TEAL)], label=f"stat {k}")
    dk.textbox(s, x, 5.40, 3.8, 0.4, [(label, 16.5, False, GRAY)], label=f"stat label {k}")
dk.textbox(s, 0.60, 6.10, 11.6, 0.45, [
    ("可分离性假设尚未经过实证检验。", 20.25, True, COPPER)], label="closing caveat")
dk.footer(s, FOOT)
dk.set_notes(s, "小结：三层结构由一份契约钉住，六项义务都可以测量；目前核实的是两项有限的一致性检查，"
                "中心假设仍待检验。", SRC + " §9")

# 15 Responsibility index
s = dk.slide(prs, "职责索引  /  论文表 5 与表 6", "Harness 与 Scaffold 的职责对应哪些工具？", FOOT,
             "左侧按表 6 的编号归并，便于查阅；右侧保留表 5 的六项职责。同一工具可以支撑多项职责。",
             sources=CAT + "；" + SRC + " 表 5、表 6")
dk.table(s, 0.58, 1.5, [3.75, 2.2, 3.8, 2.42], [
    ["Harness · 运行治理", "编号", "Scaffold · 物理执行", "编号"],
    ["发现、校验、授权与内容准入", "H01–H03、H13", "隔离", "S01、S02"],
    ["编排、审批与验收", "H04–H06", "沙箱内执行", "S03、S04"],
    ["计划、上下文与记忆", "H07–H09", "模型路由", "S05、S06"],
    ["工作流检查点与重放", "H10", "工具路由", "S06、S08"],
    ["调用预算与停止", "H11", "容量与生命周期", "S07、S11"],
    ["工具测试与发布", "H12", "制品与遥测治理", "S08–S10"],
], size=16.5, head_size=15, min_h=0.5, limit=5.55, label="index", bold_first=True)
dk.textbox(s, 0.58, 5.70, 12.17, 0.9, [
    ("S06 支撑模型和工具路由。S08 将工作负载身份关联到工具目的地与制品治理。", 15, False, GRAY),
    ("左侧按表 6 编号归并以便查阅；右侧是表 5 的六项职责。", 15, False, GRAY, 4)], label="index note")

# 16–19 Tool tables, copied cell by cell from the earlier deck
tool_pages = [
    (4, "Harness 工具表  /  H01–H06", "Harness 如何准入一次调用并验收结果？",
     "H03 决定本次操作的授权范围，H06 用返回的证据判断任务是否完成。"),
    (5, "Harness 工具表  /  H07–H13", "Harness 如何保存进度、控制重放与发布？", ""),
    (6, "Scaffold 工具表  /  S01–S06", "Scaffold 如何隔离执行并约束访问？",
     "Playwright 操作页面属于 T10。承载这次操作的 Chromium 会话属于 S04。"),
    (7, "Scaffold 工具表  /  S07–S11", "Scaffold 如何调度实例并留下执行证据？",
     "Firecracker 同时出现在 S02 和 S11。前者核查隔离边界，后者核查恢复的环境状态。"),
]
for index, kicker, title, lead in tool_pages:
    y = 1.5 if lead else 1.5
    s = dk.slide(prs, kicker, title, NOTE_TABLE,
                 "这一页按原编号摘编论文表 6。常见实现只用来举例说明职责，采用率尚未测量。",
                 lead=lead or None, sources=CAT + "；" + SRC + " 表 6")
    dk.table(s, 0.58, 2.08 if lead else 1.5, [0.9, 2.1, 3.3, 5.87], rows_of(index),
             size=13 if index != 5 else 12.5, head_size=14, min_h=0.46, label=f"table {index}",
             alt_fill=WHITE, bold_first=True)

# 20 Worked example
s = dk.slide(prs, "分类示例  /  T01、T10、T03", "读 PDF、操作网页和运行 Bash 时，分别查什么？", FOOT,
             "PDF 引文核验的交付物包括文档版本、页码和原文。工具成功退出后，Harness 仍要核对这三项。",
             lead="PDF 案例来自 v31 §5.2；浏览器与 Shell 两行按同一分类原则举例。",
             sources=SRC + " §5.2；" + CAT)
dk.table(s, 0.58, 2.08, [3.0, 4.3, 4.87], [
    ["任务动作", "Harness 核查的决定", "Scaffold 留下的证据"],
    ["T01   PDF 阅读\nPoppler 提取第 13 页引文。", "H03、H06\n批准文档访问，再对照页图验收引文。",
     "S01、S03\n记录只读挂载、程序版本、执行实例及输出。"],
    ["T10   浏览器操作\nPlaywright 点击按钮并读取页面。", "H02、H03\n校验参数，决定是否允许本次动作。",
     "S04、S06\n提供 Chromium 会话，约束出口目的地。"],
    ["T03   Shell 命令\nBash 运行获准的命令。", "H03、H11\n核对身份和命令范围，检查剩余预算。",
     "S02、S03\n示例部署以 Firecracker 隔离，记录资源限制与退出码。"],
], size=15, head_size=15, min_h=0.5, limit=6.0, label="example", alt_fill=WHITE)

dk.finish(prs, OUT, title="三层 Agentic Runtime：工业界讲解版（v31）")
