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

## 怎么保证数字可用

- 源：OpenRouter 公开接口 `https://openrouter.ai/api/v1/models`，每天自动拉取并提交（`.github/workflows/update-dataset.yml`）。
- 规范化：per-token → per-1M-token；负值哨兵置空；按输入价排序。
- 门禁：行数 > 400、有固定价格的条目 > 300、CSV 与 JSON 条数一致，否则不提交。
- 已知局限：这是**挂牌价**，不含折扣、缓存命中价、阶梯价；厂商调价当天可能滞后一次运行；按次计费的模型没有单价可比。

## 引用

> AI Model Prices (2026). Daily snapshot of AI model pricing. https://github.com/unclekfckfc/ai-model-prices

- 数据 CC BY 4.0（署名即可商用）；代码 MIT。
- 需要历史变动、变动告警、全量商用授权与 SLA：https://unclekfckfc.github.io/price/site/order.html
- 同源网站（按真实用量算月成本）：https://unclekfckfc.github.io/price/site/

## 支持这个项目 · Support

这份表如果帮你省了时间，可以订阅：每周变更摘要（谁涨价、谁降价、幅度多少）+ 定制字段导出。

- 爱发电（￥68/月）：https://afdian.com/a/ai-model-prices
- 项目主页：https://unclekfckfc.github.io/price/site/

## 本地重建

```bash
python3 make_dataset.py   # 无依赖，只用标准库
```
