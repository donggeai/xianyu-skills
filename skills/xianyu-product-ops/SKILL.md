---
name: xianyu-product-ops
description: 闲鱼商品运营复合技能。组合搜索、商品详情、发布、消息、互动等能力完成商品运营工作流；支持竞品分析、价格带分析、商品标题/描述优化、商品流量复盘、发布测试和咨询话术辅助。当用户要求运营闲鱼商品、分析竞品、优化商品、测试流量、复盘浏览/想要/咨询转化时触发。
---

# xianyu-product-ops

这是闲鱼的复合运营技能，核心对象是商品，不是内容。它组合 `xianyu-explore`、`xianyu-publish` 和 `xianyu-interact` 完成运营闭环。

## 适用场景

- 用户要求分析某个闲鱼品类是否有需求。
- 用户要求参考竞品后发布商品测试流量。
- 用户要求优化标题、描述、价格、图片卖点。
- 用户要求复盘浏览、想要、咨询或成交线索。
- 用户要求辅助回复买家咨询。

## 常用命令

```bash
python scripts/cli.py analyze-competitors --keyword "PPT代做" --limit 10
python scripts/cli.py search-items --keyword "关键词" --limit 20
python scripts/cli.py get-item-detail --item-id ITEM_ID
python scripts/cli.py fill-publish --description-file D:/abs/desc.txt --price 29.9 --images D:/abs/cover.png
python scripts/cli.py click-publish
python scripts/cli.py get-item-stats --item-id ITEM_ID
python scripts/cli.py list-my-items
python scripts/cli.py list-messages
```

## 竞品分析流程

1. 明确关键词，优先同时覆盖品类词、场景词和交易词。
2. 运行 `analyze-competitors` 或 `search-items`。
3. 挑选想要数高、标题清晰、价格明确的商品。
4. 对重点商品运行 `get-item-detail`。
5. 输出价格带、标题高频词、服务场景、承诺方式、图片方向和潜在风险。

分析时优先提炼：

- 价格区间和中位数。
- 高想要商品的标题结构。
- 商品描述中的服务边界、交付周期、修改次数。
- 图片是否突出场景、结果、价格或服务流程。
- 平台风险提示，例如学术代写、外部导流、夸张承诺。

## 发布测试流程

1. 先做竞品搜索，不要闭门造标题和价格。
2. 使用用户提供的正式图片素材；若用户提供图片 URL，先下载为本地文件。
3. 生成或整理描述文件，避免联系方式、二维码和平台外导流。
4. 用 `fill-publish` 分步填表。
5. 检查 `category_resolution`、`unsupported_category_marker` 和 `selected`。
6. 用户确认后执行 `click-publish`，或用户明确授权时执行 `publish`。
7. 记录商品 ID、URL、价格、最终分类和发布时间。

## 流量复盘流程

1. 使用 `get-item-stats --item-id ITEM_ID` 读取浏览和想要。
2. 使用 `list-messages` 查看是否出现咨询。
3. 对比发布时间、价格、标题、图片和竞品数据。
4. 给出下一步调整建议：标题、首图、价格、描述、分类或下架重发。

复盘时不要只看浏览数。更有价值的是：

- 浏览 -> 想要
- 想要 -> 咨询
- 咨询 -> 需求明确
- 需求明确 -> 成交可能

## 咨询辅助流程

1. 用 `list-messages` 查看咨询摘要。
2. 总结买家问题：价格、交付时间、修改次数、资料要求、是否加急。
3. 生成回复草稿。
4. 用户确认后用 `send-message` 发送。

回复建议：

- 先确认需求，不直接承诺包过或保证结果。
- 询问用途、页数、截止时间、已有资料和风格偏好。
- 服务类商品优先把报价说成“按页数和复杂度确认”。
- 避免平台外导流和敏感承诺。

## 策略原则

- 功能完整暴露，文档层提示确认和频率，CLI 层不做硬性阉割。
- 高影响动作如发布、改价、私信、删除、下架应先确认。
- 运营分析优先基于真实搜索和商品详情，不只凭经验猜测。
- 正式发布优先使用用户真实素材，不把 ImageGen 作为跨 Agent 的必需能力。

## 失败处理

- 搜索结果少：换关键词，使用更宽泛的品类词或场景词。
- 竞品数据异常：重新搜索，避免把广告、无关商品或推荐区数据当样本。
- 发布测试后商品被下架：检查消息通知和商品详情，调整描述、图片或分类。
- 消息参数不足：先通过商品详情或页面链接获取 `itemId` / `peerUserId`。
