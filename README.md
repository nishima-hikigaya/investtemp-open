# 投资温度计 InvestTemp° — 公开算法、73 项官方数据源与独立验算库

**Open（算法公开 · 数据源公开 · 回测可验算） × 服务于价值投资（安全边际 · 长期真实赔率）**

- 在线工具主站：https://investtemp.com/
- 完整算法与 5 档判定规则：https://investtemp.com/methodology/
- 全部 73 项官方底层指标：https://investtemp.com/indicators/
- 多资产 20 年走势对比：https://investtemp.com/compare/
- AI / 机器可读纯文本索引：https://investtemp.com/llms.txt

---

## 为什么公开这个验算仓库？

市面上的「恐慌贪婪指数」或黑箱评分工具往往只输出一个看不见底层的分数，投资者既无法核实数据真伪，也无法确认历史回测有没有偷看未来数据（Lookahead Bias）。

本仓库是 **投资温度计 InvestTemp°** 的官方开源伴生项目，采用 **MIT 协议**，提供：

1. **零第三方依赖的 Python 3 验算脚本**（[verify_thermometer.py](./verify_thermometer.py)）：任何人都可以直接对主站导出的 CSV 或线上公开 JSON 序列独立复算 20 年滚动分位、三档加权综合温度、三种投资风格行动代码与未来 12 个月历史赔率。
2. **完整 73 项官方数据源目录**（[docs/INDICATORS-73.md](./docs/INDICATORS-73.md)）：逐项列出美联储 FRED、CFTC 官方持仓周报、耶鲁大学 Robert Shiller 数据库、美国财政部及公开复权行情的上游机构代码与直达链接。
3. **可复现单元测试**（[tests/test_verifier.py](./tests/test_verifier.py)）：用自动化测试锁定「零未来函数」「反向指标映射」「保守型一票否决」等核心数学不变式。

---

## 核心覆盖资产与 `70 / 30 / 0` 权重架构（`v1.0`）

| 资产温度计 | 在线地址 | 权重结构（强相关 / 弱相关 / 观测） | 指标数量 | 核心官方数据源 |
| :--- | :--- | :--- | :---: | :--- |
| **标普 500 温度计** | https://investtemp.com/sp500/ | 70% / 30% / 0% | 18 | FRED · Shiller CAPE · CFTC |
| **纳斯达克 100 温度计** | https://investtemp.com/nasdaq-100/ | 70% / 30% / 0% | 16 | FRED · NASDAQ · CFTC |
| **黄金温度计** | https://investtemp.com/gold/ | 70% / 30% / 0% | 16 | FRED · CFTC COT · LBMA |
| **10 年期美债温度计** | https://investtemp.com/us-treasury/ | 70% / 30% / 0% | 14 | FRED · US Treasury |
| **原油温度计** | https://investtemp.com/crude-oil/ | 70% / 30% / 0% | 14 | FRED · EIA · CFTC |

### 1. 零未来函数 20 年滚动分位公式

对每个交易日或披露日 $t$，只使用 $[t - 20\text{年},\; t]$ 历史窗口内的真实可见样本计算经验分位数：

- 正向指标（数值越高越贵，如席勒 CAPE、修正巴菲特指标）：$\text{Heat}_t = \text{Percentile}_t$
- 反向指标（数值越高越便宜，如实际股权风险溢价 ERP、信用利差）：$\text{Heat}_t = 100 - \text{Percentile}_t$
- 严禁使用全样本事后最大值/最小值做归一化，杜绝事后诸葛亮偏差。

### 2. 三种投资风格与 5 档标准行动代码

| 标准代码 | 中文含义 | 平衡型阈值（综合温度 $T$） | 激进型阈值（综合温度 $T$） | 保守型附加防线（一票否决） |
| :--- | :--- | :--- | :--- | :--- |
| `STRONG_BUY` | 极度低估 · 积极分批买 | $T \le 25^\circ$ | $T \le 35^\circ$ | 须满足 $T \le 20^\circ$ 且零高危红旗 |
| `ACCUMULATE` | 偏冷便宜 · 适当多买 | $25^\circ < T \le 42^\circ$ | $35^\circ < T \le 55^\circ$ | 须满足 $T \le 35^\circ$ 且零高危红旗 |
| `WAIT_HOLD` | 温度适中 · 持有 / 正常定投 | $42^\circ < T \le 65^\circ$ | $55^\circ < T \le 75^\circ$ | 任意强相关指标 $> 65\%$ 或弱相关 $> 85\%$ 或萨姆触发，强制禁止买入 |
| `TRIM` | 明显偏贵 · 分批减仓 | $65^\circ < T \le 80^\circ$ | $75^\circ < T \le 88^\circ$ | 综合温度 $> 65^\circ$ 提示逐步降低风险敞口 |
| `AVOID` | 严重过热 · 暂停买入并止盈 | $T > 80^\circ$ | $T > 88^\circ$ | 综合温度 $> 75^\circ$ 严控追高 |

---

## 快速开始：本地独立验算

本仓库无需安装任何第三方依赖，仅需标准库 **Python 3.10+**。

### 1. 运行内置数学不变式单元测试

```bash
python3 -m unittest discover -s tests -v
```

### 2. 直连线上公开 JSON 数据复算任意资产（如标普 500、黄金）

```bash
python3 verify_thermometer.py --fetch-live sp500
python3 verify_thermometer.py --fetch-live gold
```

### 3. 验算从官网任意单指标页导出的 CSV 原始序列

```bash
# 正向指标（如席勒 CAPE）
python3 verify_thermometer.py --csv shiller-cape-ratio.csv --direction same

# 反向指标（如标普 500 实际股权风险溢价 ERP）
python3 verify_thermometer.py --csv sp500-equity-risk-premium.csv --direction inverse
```

---

## English Summary

**InvestTemp°** ([investtemp.com](https://investtemp.com/)) is a free, zero-login, zero-ad multi-asset valuation thermometer (`0–100°C`) designed for long-term value investors.

This companion MIT-licensed repository publishes the transparent `70% / 30% / 0%` weighting methodology, the complete catalog of **73 public official data series** (FRED, CFTC COT, Robert Shiller, US Treasury), and a zero-dependency Python verifier (`verify_thermometer.py`) so anyone can independently audit causal 20-year rolling percentiles and zero-lookahead 12-month forward return odds.

---

## 免责声明与联络

- 本项目全部算法、数据与回测统计仅供宏观与价值投资研究参考，不构成任何证券、基金或衍生品的投资建议。
- 数据纠错、公式探讨或新资产建议欢迎联系：`support@investtemp.com`。
