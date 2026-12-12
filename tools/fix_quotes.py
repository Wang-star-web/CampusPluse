"""修正参赛材料中的引语真实性：伪造的"纠偏指令原话"全部替换为
用户在真实对话中的逐字原话（来自原始任务消息）；AI 的技术纠偏明确标注为我的动作。

原则（模板第二章）：不编造"看起来很像的原话"；拿得出一手原话就用原话，技术动作就写技术动作。
"""

from pathlib import Path

PKG = Path("D:/AICording/传智杯-参赛材料-汪语含-12025051186")
REPO = Path("D:/AICording/nova-CampusPluse/campuspulse")

# 用户真实对话中的逐字原话（任务消息原文，未作任何改动）
USER_S6 = ("LLM只输出explanation解释文本，不返回任何impact、situation、summary，不许改写业务结果；"
           "解释结果单独保存表，禁止写回runs表的situation/impacts字段；"
           "关闭大模型服务的时候，整套态势、影响、run_id全部功能必须依然可用，解释只是附加功能")
USER_S2 = "status=unavailable/error只是获取失败，不要伪造业务value_json；不能把取证失败改写为对象业务异常"
USER_S7 = ("what-if必须携带parent_run_id，input_overrides_json，assumptions_json；"
           "what-if推演生成全新run_id，绝对不能修改、覆盖原来的reality现实运行记录")

FIXES = [
    # 视频脚本：主案例纠偏旁白
    (PKG / "04_演示视频" / "视频脚本.md", [
        ("所以我改成这样说：'LLM 只输出解释文本，不返回任何 impact、situation、summary；"
         "禁止写回 runs 表；LLM 服务关闭时全部核心功能必须依然可用。' 关键在于我把'判定权'和'表达权'拆开了。",
         f"我改成了这样做：任务里我本来写明——'{USER_S6}'。纠偏是把这三条从'写在需求里'变成"
         "'钉在结构里'：解释单独存表、代码里没有写回 runs 的路径。关键在于我把'判定权'和'表达权'拆开了。"),
        ("（锚点：案例六 04，念出原话）", "（锚点：案例六 04，滚动展示任务原文与纠偏）"),
    ]),
    # 演示口述稿：C-1 / C-4 / C-6 / C-9
    (PKG / "04_演示视频" / "演示口述稿.md", [
        ("这个项目是我和 AI 协同开发的。这里给大家看一次真实的协同过程。当时我的要求是：\n"
         "给系统接一个 LLM 解释层，把运行结果交给大模型生成说明。我给了约束：解释是附加功能，\n"
         "LLM 关闭时核心功能必须可用。",
         f"这个项目是我和 AI 协同开发的。这里给大家看一次真实的协同过程。当时我的任务里是这么写的：\n"
         f"'{USER_S6}'。"),
        ("所以我改成这样说。原话是：\"LLM 只输出解释文本，不返回任何 impact、situation、summary；\n"
         "禁止写回 runs 表；LLM 服务关闭时全部核心功能必须依然可用。\"关键在于，\n"
         "我把\"判定权\"和\"表达权\"拆开了。",
         "AI 第一版没守住这些约束。我的纠偏是把它们从\"写在需求里\"变成\"钉在结构里\"：\n"
         "LLM 输出只进独立的解释表，代码里不存在写回 runs 的路径；没配密钥时接口直接返回 503。\n"
         "关键在于，我把\"判定权\"和\"表达权\"拆开了。"),
        ("再讲一个案例，同样的协同方式。当时我的要求是：实现证据层双写——消息成功时，\n"
         "业务事实和取证记录一起落库；取证失败时，业务值必须为空，绝不伪造。",
         f"再讲一个案例，同样的协同方式。当时我的任务里写着：'{USER_S2}'。"),
        ("所以我的纠偏是：把口头约定升级成结构约束。校验器强制失败信封的观测时间和数据必须为空；\n"
         "错误模式必须带错误说明，不可用模式禁止带。",
         "AI 第一版里，失败信封还能携带业务数据——存在把\"没取到\"改写成业务异常的口子。\n"
         "我的纠偏是把这条规则从\"约定\"升级成\"结构校验\"：校验器强制失败信封的观测时间和\n"
         "数据必须为空，错误模式必须带错误说明、不可用模式禁止带。"),
    ]),
    # 技术文档：3.2 / 3.3 / 3.4 的纠偏引语
    (PKG / "05_技术文档" / "技术文档.md", [
        ("纠偏指令原话：\"LLM 只输出解释文本，不返回任何 impact、situation、summary，不许改写业务结果；"
         "解释单独存表，禁止写回 runs；LLM 服务关闭时全部核心功能必须依然可用。\"\n"
         "与第一版的差别：从\"让 LLM 参与生成\"改为\"LLM 只读只解释、输出与业务数据物理隔离\"。",
         f"我的原始任务里已写明（逐字）：\"{USER_S6}\"。\n"
         "AI 第一版没有守住，我的纠偏是把这些约束从\"写在需求里\"变成\"钉在结构里\"：\n"
         "explanations 独立表、explain 端点只读 run 快照、代码中不存在任何写回 runs 的路径。"),
        ("**④ 我的纠偏**：要求 pydantic validator 强制：失败信封 observed_at 与 data 必须为 null；\n"
         "error 必带 error_message、unavailable 禁带。把口头约定升级为结构约束。",
         f"**④ 我的纠偏**：原始任务里已写明（逐字）：\"{USER_S2}\"。\n"
         "AI 第一版未在结构上落实，我的纠偏是把它钉进校验器：失败信封 observed_at 与 data 必须为 null，\n"
         "error 必带 error_message、unavailable 禁带——把口头约定升级为结构约束。"),
        ("**④ 我的纠偏**：\"what-if 必须携带 parent_run_id/input_overrides/assumptions；\n"
         "runs 表只允许 INSERT/SELECT，代码中不得存在 UPDATE 路径；\n"
         "unknown_items/affected_impacts/completeness 按官方结构落库。\"",
         f"**④ 我的纠偏**：原始任务里已写明（逐字）：\"{USER_S7}\"。\n"
         "我的纠偏把它落到代码：runs 表只允许 INSERT/SELECT，代码中不存在 UPDATE 路径；\n"
         "unknown_items/affected_impacts/completeness 按结构落库。"),
    ]),
    # 生成脚本中的案例封面文案（案例02/06 的纠偏行，去掉冒充实况的措辞）
    (REPO / "tools" / "build_submission.py", [
        ('("纠偏", "明确约束：LLM 只解释已有计算结果，不发明事实/不改态势/不发明约束，解释单独存表"),',
         '("纠偏", "按任务原文钉入结构：LLM只输出解释文本、不返回impact/situation/summary；解释单独存表、无写回 runs 路径"),'),
        ('("纠偏", "在信封校验器里强制：失败信封 observed_at/data 必须为 null；status 只表示本次取证是否成功"),',
         '("纠偏", "按任务原文\\"不要伪造业务value_json\\"钉入校验器：失败信封 observed_at/data 必须为 null"),'),
    ]),
]


def main():
    for path, pairs in FIXES:
        t = path.read_text(encoding="utf-8")
        changed = 0
        for old, new in pairs:
            if old in t:
                t = t.replace(old, new)
                changed += 1
            else:
                print(f"[WARN] {path.name}: 未找到目标串 {old[:36]}...")
        path.write_text(t, encoding="utf-8")
        print(f"[OK] {path.name}: {changed}/{len(pairs)} 处替换")


if __name__ == "__main__":
    main()
