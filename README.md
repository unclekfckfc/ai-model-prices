# AI Model Prices · 每日更新的模型价格数据集

**473 models · USD per 1M tokens · updated daily · no API key**

一个每天自动重建的公开数据集：把 OpenRouter 公开接口里的模型价格整理成可直接用的表格。
原始价格是「每 token 的字符串」，还有 `-1` 这种表示「不按 token 计费」的哨兵值，直接算会得到 −$1,000,000/M 这种错数。这里统一换成 **每百万 token 美元**，不可比的一律置空。

## 直接取数据

| 文件 | 用途 |
| --- | --- |
| [`data/models.csv`](data/models.csv) | Excel / pandas / Sheets 直接打开 |
| [`data/models.json`](data/models.json) | 程序读取，含 `generated_at` / `count` / `unit` |

```bash
curl -sL https://raw.githubusercontent.com/unclekfckfc/ai-model-prices/main/data/models.csv -o models.csv
```

```python
import pandas as pd
df = pd.read_csv("https://raw.githubusercontent.com/unclekfckfc/ai-model-prices/main/data/models.csv")
print(df.nsmallest(10, "input_usd_per_mtok")[["id", "input_usd_per_mtok", "output_usd_per_mtok"]])
```

## 字段

| 字段 | 含义 |
| --- | --- |
| `id` | 模型标识（`vendor/model`），可直接当主键 |
| `name` | 展示名 |
| `vendor` | 厂商前缀，如 `openai` / `anthropic` / `qwen` |
| `input_usd_per_mtok` | 输入价，美元 / 百万 token；空 = 不按 token 固定计价 |
| `output_usd_per_mtok` | 输出价，同上 |
| `context` | 上下文长度（token） |
| `modality` | 输入→输出模态，如 `text+image->text` |

## 从这份数据里能直接看出的一件事

**「哪个模型便宜」没有唯一答案，因为输出/输入的定价倍率差了 82 倍。**

445 个同时有输入价和输出价的模型里，`output ÷ input` 的倍率从 **1.00**（Gemma 2 27B、Llama 3.1 70B：输入输出同价）一路到 **82.81**（Kimi Latest：输入 $0.192、输出 $15.90），中位数 **5.00**。

所以同一句话「月 1 亿 token 花多少钱」，换个输入输出比例，答案就变：

| 用量结构 | 最便宜的模型 | 月成本 | 中位模型月成本 |
| --- | --- | --- | --- |
| 检索问答 9:1 | Ling 3.0 Flash | $2.52 | $76.50 |
| 对话 7:3 | Mistral Nemo | $2.93 | $105.60 |
| 长文生成 3:7 | Mistral Nemo | $2.97 | $174.78 |

三行都是**同样的 1 亿 token**，只把输出占比从 10% 提到 70%，中位成本就从 $76.50 涨到 $174.78（**2.29 倍**），而且「最便宜」的第一名会换人。

口径：445 个有价模型中，`context ≥ 100k` 的 416 个；成本 = 输入量 × 输入价 + 输出量 × 输出价；不含缓存折扣、阶梯价、batch 折扣。复算脚本见下方。

```python
import csv, statistics as st
rows = [r for r in csv.DictReader(open("data/models.csv", encoding="utf-8"))
        if float(r["input_usd_per_mtok"] or 0) > 0 and float(r["output_usd_per_mtok"] or 0) > 0]
print("paid:", len(rows))  # 445
print("ratio median:", st.median(float(r["output_usd_per_mtok"]) / float(r["input_usd_per_mtok"]) for r in rows))
```

## 自己算：把月账单拆成三档

上面的表是「1 亿 token」的标准化结果，不是你的账。填自己的月输入/输出 token 数，直接出三档结构的对比：

**https://unclekfckfc.github.io/price/site/calculator.html?src=readme**

也可以带参数直达：`?u=70000000&o=30000000&src=readme`（u = 月输入 token，o = 月输出 token）。

想看「我现在这个模型一个月到底花多少」：选模型 + 填月用量，直接出含重试的真实月成本、年化，以及同模态更便宜的替代（带分层路由估算）—— **https://unclekfckfc.github.io/bill/?src=readme**

## 怎么保证数字可用

- 源：OpenRouter 公开接口 `https://openrouter.ai/api/v1/models`，每天自动拉取并提交（`.github/workflows/update-dataset.yml`）。
- 规范化：per-token → per-1M-token；负值哨兵置空；按输入价排序。
- 门禁：行数 > 400、有固定价格的条目 > 300、CSV 与 JSON 条数一致，否则不提交。
- 已知局限：这是**挂牌价**，不含折扣、缓存命中价、阶梯价；厂商调价当天可能滞后一次运行；按次计费的模型没有单价可比。

## 引用

> AI Model Prices (2026). Daily snapshot of AI model pricing. https://github.com/unclekfckfc/ai-model-prices

- 数据 CC BY 4.0（署名即可商用）；代码 MIT。
- 同源网站（按真实用量算月成本）：https://unclekfckfc.github.io/price/site/

## 想让我帮你算一遍

不想自己填表，也可以把账单丢过来。三档报价与交付物写在单独的页面上（价格、几天交、不包含什么，全都写明）：

**https://unclekfckfc.github.io/audit/**

自己做的活就不收钱：把你近一个月的**输入 token 数**和**输出 token 数**（账单上都有）发我，我按这 473 个模型的挂牌价复算一版，告诉你哪些调用换掉能省多少、换掉之后哪些不能用。交付一份对比表，不订阅、不自动续费。

联系方式：仓库 Issues，或报价页上的下单入口。

## 本地重建

```bash
python3 make_dataset.py   # 无依赖，只用标准库
```