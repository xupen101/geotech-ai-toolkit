# Geotech AI Toolkit · 岩土与地下工程数值模拟 × AI Agent 实战工具箱

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green.svg)](https://www.python.org/)

面向 **岩土工程 / 地下工程 / 水利水文 / 深地储能 / 矿山边坡** 工程师与研究生的轻量化开源工具箱与实战指南。

> **核心理念**：`LLM 负责理解与拆解规则` + `Agent 负责调用本地工具与脚本` + `程序保证重复计算与格式零误差` + `最终工程判断由工程师负责`。

---

## 本仓库包含什么

| 模块 | 文件 | 解决什么工程痛点 |
|---|---|---|
| **实战方法论** | [guides/01_ai_agent_engineering_workflow.md](guides/01_ai_agent_engineering_workflow.md) | 传统工科生如何把大模型与终端 Agent 真正接进数值模拟、数据后处理与工程报告交付，避免“只会聊天不能落地” |
| **建模排错清单** | [guides/02_flac3d_gms_precheck_checklist.md](guides/02_flac3d_gms_precheck_checklist.md) | FLAC3D / ANSYS / GMS 建模与计算前的高频避坑 Checklist（共享拓扑、单位制、接触面、渗流边界、收敛核查） |
| **多工况后处理脚本** | [tools/sim_postprocess.py](tools/sim_postprocess.py) | 零第三方依赖（纯 Python 标准库）：批量清洗多工况 CSV/TXT 模拟结果、自动单位换算（Pa↔MPa / m↔mm）、输出统计对比表与高清 SVG 曲线图 |
| **网格拓扑体检脚本** | [tools/mesh_audit_template.py](tools/mesh_audit_template.py) | 通用节点/单元表与 ASCII 网格文件体检模板：自动核查坐标范围、重复节点、NaN/异常值、零长边风险并生成带 SHA-256 哈希的审计报告 |
| **脱敏测试样例** | [examples/](examples/) | 合成的通用地下洞室多工况位移/应力测试数据与网格样例，克隆后一条命令即可复现运行 |

---

## 快速体验（无需安装任何第三方库）

```bash
# 1. 克隆仓库
git clone https://github.com/xupen101/geotech-ai-toolkit.git
cd geotech-ai-toolkit

# 2. 运行多工况数值模拟后处理与自动出图示例（输出统计 CSV + SVG 对比曲线）
python tools/sim_postprocess.py \
  --input examples/sample_cavern_cases.csv \
  --out-dir examples/out_postprocess \
  --disp-scale 1000 --disp-unit mm \
  --stress-scale 1e-6 --stress-unit MPa

# 3. 运行通用网格节点体检与哈希留痕示例
python tools/mesh_audit_template.py \
  --nodes examples/sample_mesh_nodes.csv \
  --tol 1e-4 \
  --report examples/out_mesh_audit.json
```

---

## 为什么做这个项目？

在传统土木/岩土/地下/水利工程研发中，大量时间并没有花在力学思考上，而是消耗在：
- 跨软件导网格后出现隐蔽的非共形界面、重复导入或退化体，算了一整晚才发现异常；
- 多组工况导出的 TXT/CSV 列名、单位、步长不统一，手工贴 Excel 画图极易算错单位或对错工况；
- 长篇可行性研究/计算书文档里图表编号、术语、参数前后不一致。

本工具箱沉淀了我在地下洞室围岩稳定、地下水渗流模拟、边坡分析与工程报告交付中反复验证过的**脚本化核查 + AI Agent 协作模式**。所有代码与示例数据均已完全通用化与脱敏处理，欢迎岩土、水利、地质与能源领域的同行提 Issue 或交流。

## License

MIT License
