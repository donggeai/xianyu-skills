---
name: xianyu-publish
description: 闲鱼商品发布技能。支持填写商品发布表单、上传图片、设置价格、分类、计价方式、应用场景、发货方式，以及确认发布或一步发布。当用户要求发布闲鱼商品、上架商品、修改发布草稿、上传商品图片时触发。
---

# xianyu-publish

发布商品时只使用本项目 CLI：

```bash
python scripts/cli.py <command>
```

## 适用场景

- 用户要求发布、上架、测试发布、填写发布草稿。
- 用户提供商品标题、描述、价格、图片素材，需要上传到闲鱼。
- 用户要求先填表检查，再确认发布。
- 用户明确要求一步发布。

## 素材来源策略

正式发布优先使用用户提供的真实商品图片素材。

- 本地图片：直接把绝对路径传给 `--images`。
- 图片 URL：先下载到本地临时目录，再把本地路径传给 `--images`。
- 设计工具或其他 Agent 生成的图片：也必须先保存为本地图片路径，再上传。
- ImageGen 不是本 Skill 的必需依赖；只有当前 Agent 明确可用且用户需要生成素材时才可使用。
- 不要上传含二维码、手机号、微信号、外部链接、明显水印、平台外导流、夸张承诺或敏感文字的图片。

CLI 当前通过浏览器文件上传控件上传图片，所以 `--images` 最终必须是本地文件路径。

## 推荐发布流程

1. 执行 `check-login`。
2. 准备描述文件和本地图片路径。
3. 执行 `fill-publish`，只填写表单不点击发布。
4. 读取返回的 `category_resolution`、`selected`、`unsupported_category_marker` 和页面提示。
5. 让用户在 Chrome 里确认图片、描述、价格、分类和平台提示。
6. 用户确认后执行 `click-publish`。
7. 发布后用 `get-item-detail` 或 `get-item-stats` 反查商品。

```bash
python scripts/cli.py fill-publish \
  --description-file D:/abs/desc.txt \
  --price 29.9 \
  --images D:/abs/cover.png D:/abs/detail.png \
  --shipping "无需邮寄"

python scripts/cli.py click-publish
python scripts/cli.py get-item-stats --item-id ITEM_ID
```

## 一步发布

用户明确要求直接发布时使用：

```bash
python scripts/cli.py publish \
  --description-file D:/abs/desc.txt \
  --price 29.9 \
  --images D:/abs/cover.png D:/abs/detail.png \
  --shipping "无需邮寄"
```

一步发布仍会返回最终 URL、标题、分类结果和发布状态。若未检测到商品详情页，不要声称发布成功。

## 关键参数

- `--description`：直接传入商品描述。
- `--description-file`：从本地 UTF-8 文本文件读取描述，推荐用于正式发布。
- `--price`：商品价格。
- `--original-price`：原价，可选。
- `--images`：一个或多个本地图片路径。
- `--category`：分类名，或 `auto-safe` / `auto` / `next-supported`；默认 `auto-safe`。
- `--pricing-unit`：计价方式，例如 `元/次`。
- `--scenario`：应用场景，例如 `PPT`。
- `--shipping`：发货方式，服务类商品常用 `无需邮寄`。

## 分类策略

默认使用 `--category auto-safe`。不要在 Skill 或脚本里硬编码“某个不支持网页发布的分类应该映射到哪个分类”。

脚本按页面反馈处理分类：

- 先接受闲鱼自动识别分类。
- 如果用户显式传入 `--category "分类名"`，先选择该分类。
- 检查页面是否出现“网页版暂不支持发布此分类”“请使用闲鱼APP扫码继续发布”等提示。
- 若出现提示，打开分类下拉，从当前分类后面的相邻候选分类开始依次尝试。
- 每次切换后重新检查页面提示；提示消失后保留该分类。
- 若连续尝试仍不支持，返回尝试列表，让用户人工确认。

返回结果里的 `category_resolution` 用于解释分类过程：

- `requested`：用户请求的分类或 `auto-safe`。
- `initial`：页面初始/自动识别分类。
- `final`：最终保留分类。
- `changed`：是否发生切换。
- `attempted`：尝试过的候选分类及是否支持。
- `unsupported_marker_seen`：是否检测到网页端不支持提示。
- `reason`：切换或未切换原因。

## 输出解读

- `success: true` 只表示命令执行成功，不一定表示商品已发布；是否发布成功以 `click-publish` / `publish` 的最终 URL 和状态为准。
- `selected.category` 为 `true` 表示已读到最终分类。
- `selected.pricing_unit` / `selected.scenario` 为 `false` 可能是该分类没有对应字段，不一定是失败。
- `unsupported_category_marker: true` 表示页面仍有不支持提示，发布前必须处理。
- `page_text_preview` 中若出现图片违规、二维码、描述风险、必填字段缺失，应先修正再发布。

## 失败处理

- 图片被识别为二维码：更换图片，删除二维码状图形、联系方式和密集码块。
- 分类不支持网页端发布：使用默认 `auto-safe` 或重新选择更合适分类。
- 发布按钮点击后未进入商品详情页：返回页面提示，不要伪造成功。
- 商品发布后很快消失：可能进入审核、被下架或触发风控，检查消息和我的商品列表。
- 图片 URL 无法上传：先下载到本地路径后再传入 `--images`。

## 确认策略

与 `xiaohongshu-skills` 保持一致：文档层要求确认，CLI 层保留完整能力。发布前应让用户确认最终描述、价格、图片和分类；用户明确要求直接发布时，可以执行 `publish`。
