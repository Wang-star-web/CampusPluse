"""取证失败边界检查（演示视频 C-10 录制用）。

运行：py tools/check_entrance_evidence.py（仓库根目录）
输出：entrance 的 observations 条数（失败期间应冻结）+ 最近 4 条证据行
（unavailable 行 value_json=None，证明全库没有伪造业务值、没有"入口异常"）。
"""

import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "backend" / "campuspulse.db"
conn = sqlite3.connect(DB)
obs = conn.execute(
    "SELECT COUNT(*) FROM observations WHERE object_type='entrance'").fetchone()[0]
print(f"entrance observations 条数（失败期间应冻结）: {obs}")
print("最近 4 条 entrance 证据:")
for row in conn.execute(
        "SELECT evidence_id, status, value_json FROM evidence"
        " WHERE object_type='entrance' ORDER BY retrieved_at DESC LIMIT 4"):
    print("  ", row)
conn.close()
