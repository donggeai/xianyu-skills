---
name: xianyu-auth
description: 闲鱼认证管理技能。检查闲鱼登录状态、打开登录页、确认当前账号。用户要求登录闲鱼、检查闲鱼是否已登录、查看当前闲鱼账号时触发。
---

# xianyu-auth

只使用本项目 CLI 处理认证：

```bash
python scripts/cli.py check-login
python scripts/cli.py login
```

## 适用场景

- 用户询问闲鱼是否已登录。
- 用户要求登录闲鱼或确认当前账号。
- 其他闲鱼操作前需要确认登录状态。

## 工作流程

1. 先运行 `check-login`。
2. 若返回 `logged_in: true`，向用户汇报昵称、页面 URL 和标题。
3. 若未登录，运行 `login` 打开闲鱼页面。
4. 让用户在 Chrome 中扫码或完成网页登录。
5. 登录完成后再次运行 `check-login`。

## 输出解读

- `logged_in`：是否识别为已登录。
- `nickname`：当前闲鱼账号昵称。
- `url` / `title`：当前页面状态，用于诊断是否在闲鱼页面。

## 边界

- 不要读取、展示、导出 cookies 或浏览器个人资料。
- 不要要求用户把验证码、密码等敏感信息发给 Agent。
- `get_cookies` 属于底层诊断能力，不作为常规认证输出。

## 失败处理

- Bridge 连接失败：确认 Xianyu Bridge 扩展已加载并连接本地服务。
- 登录后仍识别失败：刷新闲鱼页面，重新运行 `check-login`。
- Chrome 没有打开：运行 `login` 后等待浏览器启动，必要时让用户手动打开 Chrome。
