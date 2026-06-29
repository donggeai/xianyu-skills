---
name: xianyu-explore
description: 闲鱼商品发现与分析技能。搜索商品、读取商品列表、查看商品详情、查看卖家主页、获取我的商品列表。当用户要求搜索闲鱼、查看商品详情、分析竞品商品、查看商品浏览/想要数据时触发。
---

# xianyu-explore

用于搜索、读取和分析闲鱼商品数据。所有命令通过：

```bash
python scripts/cli.py <command>
```

## 适用场景

- 搜索某类商品或服务。
- 查看商品详情、价格、卖家、浏览数、想要数。
- 查看当前账号的商品列表。
- 发布后反查商品状态。
- 为竞品分析或发布优化收集样本。

## 常用命令

```bash
python scripts/cli.py search-items --keyword "PPT代做" --limit 20
python scripts/cli.py get-item-detail --item-id ITEM_ID
python scripts/cli.py get-item-detail --url "https://www.goofish.com/item?id=..."
python scripts/cli.py user-profile
python scripts/cli.py list-my-items
python scripts/cli.py get-item-stats --item-id ITEM_ID
```

## 推荐流程

### 搜索竞品

1. 选定关键词，例如品类词、场景词、服务词。
2. 运行 `search-items --keyword ... --limit N`。
3. 从结果中优先关注标题清晰、价格明确、想要数高的商品。
4. 对重点商品运行 `get-item-detail`。
5. 总结价格带、卖点、标题关键词、图片方向和服务承诺。

### 发布后反查

1. 发布成功后记录商品 ID。
2. 运行 `get-item-stats --item-id ITEM_ID`。
3. 记录价格、浏览数、想要数和 URL。
4. 后续复盘时重复读取，比较浏览/想要/咨询变化。

## 输出字段

- `id` / `item_id`：商品 ID。
- `title`：商品标题或页面标题。
- `price`：价格，可能来自列表或详情页。
- `wanted`：想要数；新商品可能为 `null`。
- `views`：浏览数；可能为数字或带 `万`。
- `seller`：卖家信息。
- `url`：商品详情页。
- `raw_text` / `text`：页面原始文本摘要，供诊断和人工提炼。

## 注意事项

- 搜索结果受登录状态、地区、排序和平台推荐影响，不保证每次完全一致。
- 不要一次抓取过多页面；批量分析时分批执行并保留合理间隔。
- 详情页可能包含“为你推荐”区域；分析时优先使用脚本解析出的主商品字段。
- 如果 `wanted` 为 `null`，表示页面未展示主商品想要数，不要误读推荐商品数据。

## 失败处理

- 搜索为空：换关键词、减少限制条件，或确认闲鱼页面是否加载成功。
- 商品详情读取失败：尝试用完整 URL，或确认商品是否已下架。
- 我的商品列表不含刚发布商品：可能处于审核、下架或刷新延迟，稍后重试并检查消息通知。
