# 投资温度计 InvestTemp° — 公开方法论与 73 项官方数据源白皮书

**Open（算法公开 · 数据源公开 · 历史可回溯） × 服务于价值投资（安全边际 · 长期真实赔率）**

- 在线工具主站：https://investtemp.com/
- 网页版算法与规则说明：https://investtemp.com/methodology/
- 全部 73 项官方底层指标：https://investtemp.com/indicators/
- 多资产 20 年历史走势对比：https://investtemp.com/compare/
- AI / 机器可读纯文本索引：https://investtemp.com/llms.txt

---

## 仓库定位

本仓库是 **投资温度计 InvestTemp°** 的官方开源文档伴生仓（**MIT 协议**），专注于以纯白盒文档形式公开产品的方法论、数学口径与全部上游官方数据源目录：

1. **白盒估值方法论与风控规则规范**（[docs/METHODOLOGY.md](./docs/METHODOLOGY.md)）：完整阐述 `70% / 30% / 0%` 三档权重架构、零未来函数 20 年因果滚动分位公式、三种投资风格 5 档行动代码、保守型一票否决护栏、未来 12 个月历史赔率口径与多版本并行回溯机制。
2. **73 项官方数据源总目录**（[docs/INDICATORS-73.md](./docs/INDICATORS-73.md)）：逐项列明美联储 FRED、CFTC 官方持仓周报、耶鲁大学 Robert Shiller 数据库、美国财政部、EIA 与公开行情的指标代码、维度归属、冷热方向与官方直达链接。

> 官网每一个资产页与单指标页均内置「一键导出 CSV」功能，投资者可直接下载原始历史时间序列，对照本目录中的上游官方源与数学定义自行复核。

---

## 覆盖的核心资产与 `70 / 30 / 0` 权重架构（`v1.0`）

| 资产温度计 | 在线地址 | 权重结构（强相关 / 弱相关 / 观测） | 指标总数（强 / 弱 / 观） | 核心官方数据源 |
| :--- | :--- | :--- | :---: | :--- |
| **标普 500 温度计** | https://investtemp.com/sp500/ | 70% / 30% / 0% | 18（6 / 6 / 6） | FRED · Shiller CAPE · CFTC |
| **纳斯达克 100 温度计** | https://investtemp.com/nasdaq-100/ | 70% / 30% / 0% | 18（6 / 6 / 6） | FRED · NASDAQ · CFTC |
| **黄金温度计** | https://investtemp.com/gold/ | 70% / 30% / 0% | 17（6 / 6 / 5） | FRED · CFTC COT · LBMA |
| **10 年期美债温度计** | https://investtemp.com/us-treasury/ | 70% / 30% / 0% | 17（6 / 6 / 5） | FRED · US Treasury |
| **原油温度计** | https://investtemp.com/crude-oil/ | 70% / 30% / 0% | 16（6 / 6 / 4） | FRED · EIA · CFTC |

---

## 三种投资风格与 5 档标准行动代码速览

| 标准代码 | 中文含义 | 平衡型阈值（综合温度 $T$） | 激进型阈值（综合温度 $T$） | 保守型附加防线（一票否决） |
| :--- | :--- | :--- | :--- | :--- |
| `STRONG_BUY` | 极度低估 · 积极分批买 | $T \le 25^\circ\text{C}$ | $T \le 35^\circ\text{C}$ | 须满足 $T \le 20^\circ\text{C}$ 且零高危红旗 |
| `ACCUMULATE` | 偏冷便宜 · 适当多买 | $25^\circ\text{C} < T \le 42^\circ\text{C}$ | $35^\circ\text{C} < T \le 55^\circ\text{C}$ | 须满足 $T \le 35^\circ\text{C}$ 且零高危红旗 |
| `WAIT_HOLD` | 温度适中 · 持有 / 正常定投 | $42^\circ\text{C} < T \le 65^\circ\text{C}$ | $55^\circ\text{C} < T \le 75^\circ\text{C}$ | 任意强相关 $> 65\%$、弱相关 $> 85\%$ 或萨姆触发，强制禁止买入 |
| `TRIM` | 明显偏贵 · 分批减仓 | $65^\circ\text{C} < T \le 80^\circ\text{C}$ | $75^\circ\text{C} < T \le 88^\circ\text{C}$ | 综合温度 $65^\circ\text{C} < T \le 75^\circ\text{C}$ 提示分批降低敞口 |
| `AVOID` | 严重过热 · 暂停买入并止盈 | $T > 80^\circ\text{C}$ | $T > 88^\circ\text{C}$ | 综合温度 $T > 75^\circ\text{C}$ 严控追高 |

完整数学定义、20 年因果滚动分位口径与未来 12 个月历史赔率规则详见 [docs/METHODOLOGY.md](./docs/METHODOLOGY.md)。

---

## English Overview

**InvestTemp°** ([investtemp.com](https://investtemp.com/)) is a free, zero-login, zero-ad multi-asset valuation thermometer (`0–100°C`) built strictly for long-term value investors.

This MIT-licensed public documentation repository publishes our transparent valuation specification ([docs/METHODOLOGY.md](./docs/METHODOLOGY.md)) — covering the `70% / 30% / 0%` weighting model, zero-lookahead 20-year causal rolling percentiles, three-persona five-tier action rules, and conservative single-indicator veto guardrails — alongside the complete catalog of **73 public official data series** ([docs/INDICATORS-73.md](./docs/INDICATORS-73.md)) sourced from FRED, CFTC COT, Yale Robert Shiller, US Treasury, and EIA.

---

## 免责声明与联络

- 本仓库与官网所有算法、数据源目录与历史统计仅供宏观与价值投资研究参考，不构成任何证券、基金或衍生品的投资建议。
- 数据纠错、方法论探讨或新资产建议欢迎联系：`support@investtemp.com`。
