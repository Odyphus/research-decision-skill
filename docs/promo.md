# 99% 的准确率，换批以后还准吗？

https://github.com/user-attachments/assets/d12217db-30e2-4f36-9ea6-826ba4fb7c88

[下载横版 MP4](https://github.com/Odyphus/research-decision-skill/releases/download/v0.8.0-preview/research-decision-skill-Film.mp4) · [下载竖版 MP4](https://github.com/Odyphus/research-decision-skill/releases/download/v0.8.0-preview/research-decision-skill-Vertical.mp4) · [视频校验值](https://github.com/Odyphus/research-decision-skill/releases/download/v0.8.0-preview/VIDEO-SHA256SUMS.txt)

40 秒，横版 1920 × 1080、竖版 1080 × 1920，30 fps。画面配有中文说明、配乐和动作音效，静音也能看懂。

## 片中的推理

| 时间 | 线索 |
| --- | --- |
| 0–4 秒 | 假设质检模型测试准确率为 99%。明天换一批零件，还准吗？ |
| 4–8 秒 | 从 29 Decisions 里挑出一个问题。这次测试能回答换批的问题吗？ |
| 8–12 秒 | 8 行合成数据里，测试日期全部晚于训练日期。 |
| 12–16 秒 | 再看批次。4 条测试记录里有 3 条来自训练时出现过的 A、B 批。 |
| 16–20 秒 | 未见过的只剩 D 批的 1 条记录。单凭它，很难判断换批后的表现。 |
| 20–24 秒 | 下一轮留出多个完整的新批次，保持训练早于测试，测试批次不参与调参。 |
| 24–28 秒 | 按批次记录测了多少、错了多少，分开看漏检和误报。 |
| 28–32 秒 | 分开检查两件事。同一批次会跨两边吗？训练用到了未来的信息吗？ |
| 32–36 秒 | 两周后重新打开研究接续单，找回依据、还缺的证据和重新判断的条件。 |
| 36–40 秒 | 回到自己的研究。先告诉 Agent 已有什么结果、现在想判断什么。 |

## 自己跑一遍

在 Skill 目录执行以下命令，需要 Python 3.10 或以上版本。

```sh
python -X utf8 scripts/audit_split.py examples/good/split-demo.csv --group batch --time day
```

[查看 8 行清单](../examples/good/split-demo.csv) · [逐行读结果](../examples/good/held-out-batches.md) · [生成自己的接续单](../QUICKSTART.md#接着上次的研究继续)

片头的 99% 是假设。清单没有预测和标签，只能复现日期、批次和记录数的检查。片中的卡片和连线用于解释检查结果。日常使用时，在 Agent 对话中提供研究背景，也可以直接运行脚本。

29 Decisions 源自 [Price 等人的研究](https://doi.org/10.1187/cbe.20-12-0276)，卡片文字是本项目的中文概括。方法索引见 scikit-learn 的[分组交叉验证](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data)和[时间序列划分](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)。本例用自带脚本核对给定的拆分。

## 旧版视频

[66 秒版及其独立工程、许可、校验值](promo-66s.md)保留在 v0.7.0-preview。首页静态封面沿用其中的卡片画面。上面的 40 秒版为本次重新制作。
