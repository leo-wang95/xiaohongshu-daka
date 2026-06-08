# xiaohongshu-daka · 小红书 AI 训练师打卡

一个 Claude Code / Claude Agent Skill。一键铺好一条小红书「AI 训练师」职业打卡：自动写一条 ≥50 字的打卡文案（结尾带固定标签串）、从文案反推 3 条“真实随手拍”风格的出图提示词、调火山引擎方舟（ARK）文生图生成 3 张配图，再用 web-access(CDP) 把图和文案铺进小红书创作发布页，**停在“待发布”，由用户检查后手动点发布**。

## 核心边界

- **绝不自动点发布**，永远把最后一下留给用户。
- 不做批量、不做定时、不做多平台，一次只出一条。

## 触发词

“出一条打卡”“发条小红书打卡”“来条 AI 训练师打卡语录”“帮我发个打卡”等。

## 依赖

- 配套 skill：`web-access`（CDP 驱动浏览器）
- 火山引擎方舟（ARK）文生图 API Key。**脚本不写死密钥**，从本地 env 文件读取，默认 `~/.volc_keys.env`，内含 `ARK_API_KEY=ark-xxxx`。

## 文件

- `SKILL.md` — skill 定义与完整流程。
- `scripts/gen_images.py` — 调用 ARK Doubao-Seedream 文生图、保存 PNG（纯标准库）。

## 说明

个人打卡历史（`post_history.md`）与历史配图（`posts/`）属于私人数据，**未包含在本仓库**。首次运行时按需在本地自行生成。
