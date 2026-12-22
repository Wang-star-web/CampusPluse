# CampusPulse · 校园大型活动现场指挥舱（多对象态势工作台）

> 把多源现场状态放进显式约束，让整体态势"算得出来、追得回去、说得清边界"——LLM 只解释，不判定。

## 1. 它解决什么问题

| 项 | 内容 |
|---|---|
| 给谁用 | 校园大型活动（开放日/运动会）的现场指挥人员、值班老师 |
| 在什么场景 | 活动进行中，人数、入口、路线、支持人员等多对象状态持续变化的现场 |
| 解决什么 | 不用它：指挥人员靠经验零散判断，"现在整体怎样"说不清依据；用了：系统把 状态→证据→约束→派生结果→局部影响→整体态势 整条链算出来并逐层可追溯，任何结论都能回到证据 |
| 明确不做什么 | 不做自动控制设备、不做安全等级判定、不做任务管理；所有阈值与态势标签仅教学演示（见第 11 节） |

## 2. 核心功能

| 功能 | 当前状态 | 一句话说明 |
|---|---|---|
| 多对象现场数据链（crowd/entrance/main_route/support） | 已实现 | 模拟器→MQTT→FastAPI 内存态→WebSocket 实时看板，配置 API 单入口 |
| 证据层（observations/evidence 双表） | 已实现 | 成功双写、失败只记 evidence（value_json=null），status 只表示取证是否成功 |
| 约束→派生结果→局部影响→整体态势 | 已实现 | 纯 Python 规则计算，教学聚合规则，run_id 落库且永不覆盖 |
| 多源证据（天气 Web API/路线工具/本地 RAG/ML 预测） | 已实现 | 按 evidence_role 分层（current_fact/future_condition/knowledge_basis/model_output） |
| 条件推演 what-if 与可信降级（S5） | 已实现 | 父子 run_id、五维对比；证据退化时 unknown/partial，不编造业务状态 |
| LLM 解释层（DeepSeek） | 已实现 | 只解释已算好的 run 结果，服务关闭时核心功能不受影响 |
| 场地 3D 视图（Three.js） | 已实现 | 只读 run 结果做空间渲染，不参与计算；自动降级 2D SVG |
| 真实传感器接入 | 未实现 | 数据来自教学模拟器（设计范围内，见第 11 节） |

## 3. 10 分钟快速复现

### 路线 A：完整模式（依赖外部服务）

```bash
git clone https://github.com/Wang-star-web/CampusPluse.git
cd CampusPluse
py -m pip install -r requirements.txt        # Windows 下 pip 不在 PATH，用 py -m pip
copy .env.example .env                       # 填 LLM_API_KEY 可启用解释；不填核心功能照常
"C:\Program Files\mosquitto\mosquitto.exe" -c mosquitto\mosquitto.conf -v
py -m uvicorn backend.main:app --port 8000
py simulators\crowd_sim.py                   # 另开终端，entrance/main_route/support 同理共 4 个
```

期望结果：浏览器打开 http://127.0.0.1:8000/ 看到四个视图与场地 3D；点【执行现实运行】生成首个 run_id 与整体态势。

### 路线 B：最小可跑模式（无密钥 / 无外网 / 依赖不可用时）

```bash
git clone https://github.com/Wang-star-web/CampusPluse.git
cd CampusPluse
py -m pip install -r requirements.txt
"C:\Program Files\mosquitto\mosquitto.exe" -c mosquitto\mosquitto.conf -v
py -m uvicorn backend.main:app --port 8000
py simulators\crowd_sim.py
```

降级后的能力：不填 `.env` 时天气走真实 Open-Meteo（网络失败→status=error 证据并如实显示），
LLM 解释接口返回 503 明确提示"解释不可用（核心态势不受影响）"；态势/影响/run_id/证据/推演全部照常。
（依赖 mosquitto 本机已有安装路径；未安装时用任意 MQTT broker 均可，或临时改用 amqtt 库内置 broker。）

## 4. 环境与依赖

| 软件 | 要求版本 | 检查命令 | 我实测的版本 |
|---|---|---|---|
| Python | ≥ 3.10（相对导入与 pydantic 2 要求） | `py --version` | 3.12.10 |
| Mosquitto | 2.x（匿名本机监听即可） | `"C:\Program Files\mosquitto\mosquitto.exe" -h` | 2.x（Windows 服务安装） |
| 浏览器 | 支持 WebSocket 的现代浏览器 | — | Edge/Chrome 最新 |

依赖清单：见仓库 `requirements.txt`（fastapi / uvicorn[standard] / paho-mqtt），版本已给出下限；
前端无构建、无第三方库（Three.js 已本地化至 `frontend/vendor/three.min.js`，除 Three.js 本体外未引其他库）。

## 5. 环境变量

仓库根目录已提交 `.env.example`（提交包 `03_复现指南/.env.example` 为同内容副本）。

| 变量名 | 是否必填 | 作用 | 不填会怎样 |
|---|---|---|---|
| LLM_API_KEY | 可选 | LLM 解释层（DeepSeek 或任意 OpenAI 兼容） | 解释接口返回 503 明确提示，态势/影响/run_id 全部照常 |
| LLM_BASE_URL / LLM_MODEL | 可选 | LLM 服务地址与模型 | 同 LLM_API_KEY 默认值 |
| WEATHER_TEACHING_CONDITION | 可选 | 天气教学覆写：heavy_rain_expected / unavailable | 空=真实预报；S3/S4/S5 场景复现需要时设置 |
| ROUTE_TOOL_TEACHING_UNAVAILABLE | 可选 | 路线工具取证失败注入（S5） | 空=正常 |
| OPEN_METEO_BASE_URL / LATITUDE / LONGITUDE | 可选 | 天气 API 地址与场地坐标 | 用默认官方 API 与上海坐标 |
| RAG_KB_DIR / TOOL_TIMEOUT_S | 可选 | 知识库目录 / 外部请求超时 | 用默认 kb / 5 秒 |

```bash
cp .env.example .env
# 然后按注释填入你自己的值
```

## 6. 复现实测记录

| 项 | 内容 |
|---|---|
| 测试人 | 本人 |
| 机器 | Windows 11 Home（x64，16GB 内存） |
| 是否首次 | 开发机（已具备 Python 3.12 与 mosquitto，项目本身为本机开发环境） |
| 测试日期 | 2026-11-06 |
| 总耗时 | 见下（步骤逐条实测；全新机器首次 pip 安装依赖的耗时未实测，命令已在路线 A 列全） |

| 步骤 | 命令 | 实测耗时 | 备注（卡在哪） |
|---|---|---|---|
| 1. 拉代码 | `git clone https://github.com/Wang-star-web/CampusPluse.git` | 约 30 秒 | 国内网络偶发重置，重试一次成功 |
| 2. 装依赖 | `py -m pip install -r requirements.txt` | 已具备，跳过 | 全新机器需下载 fastapi/uvicorn/paho-mqtt |
| 3. 配环境变量 | `copy .env.example .env` | 10 秒 | 不填 LLM_API_KEY 也可启动 |
| 4. 初始化数据 | 无（SQLite 首次访问自动建表） | 0 秒 | 建表幂等，重启不丢历史 |
| 5. 启动 | broker + uvicorn + 4 模拟器 | 约 40 秒 | 全在仓库根目录执行 |
| 6. 打开页面 | 浏览器 http://127.0.0.1:8000/ | 3 秒 | 首次渲染含 3D 与四视图 |

## 7. 验收清单（跑起来该看到什么）

- [x] 服务启动，终端无报错 → 期望看到：`Application startup complete.`（证据：证据目录 `阶段0/uvicorn 启动成功的终端窗口.png`）
- [x] 打开首页 → 期望看到：标题"CampusPulse · 校园开放日"、视图一整体态势区、场地 3D
- [x] 核心功能 1 → 操作：点【执行现实运行】；期望：生成 run_id、summary 显示"当前主要条件稳定"
- [x] 核心功能 2 → 操作：视图四选 S4 场景点运行；期望：summary=组织压力上升、四类主要影响可点击追溯
- [x] 异常 / 降级场景 → 操作：清空 .env 的 LLM_API_KEY 重启后点解释；期望：503 明确提示"核心态势不受影响"
- [x] 数据留下记录 → 操作：视图四加载运行列表；期望：reality/what-if 父子关系与每次 run_id

## 8. 排错 FAQ

**Q：后端启动报 10048（端口被占用）**
- 原因：已有一个 uvicorn 在跑（开发期常见：AI 助手的后台实例占着 8000）。
- 解决：`netstat -ano | findstr :8000` 找到 PID，`taskkill /F /PID <pid>` 后重启；或直接刷新浏览器使用现有实例。
- AI 协同记录：问"端口报错"，AI 定位到 --reload 子进程继承 socket 的坑（父进程杀掉端口仍被持有），最终清理双实例进程树解决。

**Q：页面一直"等待数据"**
- 原因：mosquitto 或 4 个模拟器未启动（后端单独在跑时 WS 快照为空对象）。
- 解决：按路线 A 顺序补齐 broker 与模拟器；页面已加"暂无对象数据"提示指明缺失环节。
- AI 协同记录：现象排查由 AI 提出"先看快照是否空对象"的路径，我确认数据链三环节缺一不可并落地页面提示。

**Q：explain 返回 503 LLM_API_KEY not configured**
- 原因：`.env` 未填 key——这是设计行为，不是故障（解释是附加功能）。
- 解决：填 key 后重启；不填则演示"关闭 LLM 核心照常"这一验收点。
- AI 协同记录：此降级路径是案例 01 的纠偏成果：LLM 只解释不判定，服务下线核心链路零依赖。

**Q：测试报 No module named 'tests'**
- 原因：终端不在仓库根目录（cd 到了外层目录）。
- 解决：`cd 00_作品源码`（提交包内源码副本）或你 clone 的仓库目录后再跑。

**Q：PowerShell 里 curl 报错/JSON 解析失败**
- 原因：PowerShell 5.1 的 `curl` 是 Invoke-WebRequest 别名；且向原生 exe 传参会把 JSON 双引号转义成 `\"`。
- 解决：用 `curl.exe --%` + `\"` 写法，或直接用 `Invoke-RestMethod`；/docs 页面 Try it out 零命令最稳。

## 9. AI 协同说明

| 项 | 内容 |
|---|---|
| 使用的工具 | Claude Code（CLI 与 VS Code 插件） |
| 怎么用的 | 由我按 A00 八阶段拆解任务并给出约束边界，AI 生成初版方案与代码，我逐条审查、用真实数据验证、发现问题后以纠偏指令约束重做 |
| 对话记录 | 每日会话快照存仓库 `docs/ai-sessions/`（随提交同日入库）；整理后的三个案例见提交包 `02_AI对话快照/` |
| 人工把关 | 涉及态势/影响/派生结果的代码一律由显式规则实现且人工审查（AI 生成后逐行核对阈值与文案）；LLM 输出永不回写业务字段（结构上禁止）；失败语义（value_json=null）由 pydantic 校验器强制而非口头约定 |

## 10. 目录结构

```text
CampusPluse/
├── backend/        # FastAPI 后端：证据/约束/影响/态势/推演/解释 全链路
├── simulators/     # 4 个 MQTT 模拟数据源（每 2s 轮询后端配置）
├── frontend/       # 单页四视图 + 3D 场地（无构建，Three.js 本地 vendor）
├── kb/             # 本地知识库（RAG 活动规范文档）
├── tests/          # 五组单元测试 + S1-S5 回归脚本
├── mosquitto/      # 本机 broker 配置文件
├── config.json     # 教学约束参数（capacity/entrance_total/support_reference）
└── .env.example    # 环境变量模板（密钥不提交）
```

## 11. 已知限制

| 限制 | 影响 | 后续打算 |
|---|---|---|
| 数据来自教学模拟器，非真实传感器 | 所有结论仅用于教学演示，不构成真实活动指挥依据 | 不会改（设计范围；接口已为真实数据源预留 source_type 扩展） |
| 教学参数与态势标签非行业标准 | capacity=1000 等阈值、"组织压力上升"等文案仅为软件验证设计，不等同于现实安全等级 | 不会改（官方教学场景定义） |
| 单机部署、单进程内存态 | 无多用户并发；重启后实时状态从 MQTT 重建（历史/运行记录持久） | 视后续需求 |
| LLM 解释依赖外部服务 | 服务关闭时解释不可用（核心功能不受影响） | 设计行为，保持 |
