---
name: xianyu-interact
description: 闲鱼社交互动技能。读取消息列表、打开聊天、发送消息、收藏商品、点击我想要。当用户要求查看闲鱼消息、回复买家/卖家、收藏商品、点击我想要、打开商品聊天时触发。
---

# xianyu-interact

用于消息和轻互动操作。所有命令通过：

```bash
python scripts/cli.py <command>
```

## 适用场景

- 查看闲鱼消息列表。
- 打开指定商品和卖家/买家的聊天。
- 发送咨询或回复消息。
- 收藏竞品或目标商品。
- 点击“我想要”以触发咨询链路。

## 常用命令

```bash
python scripts/cli.py list-messages
python scripts/cli.py open-chat --item-id ITEM_ID --peer-user-id USER_ID
python scripts/cli.py send-message --content-file D:/abs/message.txt
python scripts/cli.py send-message --content "你好，请问这个还在吗？"
python scripts/cli.py favorite-item --item-id ITEM_ID
python scripts/cli.py want-item --item-id ITEM_ID
```

## 推荐流程

### 查看和回复咨询

1. 运行 `list-messages` 查看消息摘要。
2. 判断是否需要进入具体会话。
3. 使用 `open-chat --item-id ... --peer-user-id ...` 打开会话。
4. 起草回复内容，让用户确认。
5. 执行 `send-message`。

### 竞品互动

1. 通过 `search-items` 找到目标商品。
2. 需要收藏时执行 `favorite-item`。
3. 需要进入咨询链路时执行 `want-item` 或 `open-chat`。
4. 不要批量高频互动；每次向用户汇报已执行动作。

## 输出解读

- `list-messages` 返回消息页文本摘要和当前 URL；当前不保证结构化联系人 ID。
- `open-chat` 返回聊天页 URL 和标题。
- `send-message` 返回 `success: true` 和 `status: 消息已发送` 表示消息已外发。
- `favorite-item` / `want-item` 返回动作类型、商品 ID 和当前 URL。

## 确认策略

- `send-message` 是真实外发动作，执行前应确认最终文本。
- `favorite-item` 和 `want-item` 会改变账号状态，用户明确要求时可执行。
- 批量互动、连续私信、重复点击想要等操作应保持合理间隔。
- 不要发送平台外导流、联系方式、诱导交易或违规承诺。

## 已知限制

- `list-messages` 当前主要返回文本摘要，不稳定提供 `item_id` / `peer_user_id`。
- 若缺少聊天参数，可从商品详情页、搜索结果或页面链接中获取，再调用 `open-chat`。
- 聊天页可能因平台改版导致输入框定位失败；失败时返回页面提示，不要声称已发送。

## 失败处理

- 消息未发送：检查是否已打开具体会话、输入框是否可见。
- 打开聊天失败：确认 `item-id` 和 `peer-user-id` 是否有效。
- 收藏/想要失败：确认商品未下架、页面可正常打开。
- 平台出现安全验证：停止自动操作，让用户在浏览器中处理。
