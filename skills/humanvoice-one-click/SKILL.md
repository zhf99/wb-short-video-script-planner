---
name: humanvoice-one-click
description: 'Run the full local human-voice pipeline in one step: diagnose, auto-select rewrite strength, rewrite, re-diagnose, generate spoken script and SRT, and optionally prescribe video fixes; use when one draft must become a publish-ready package.'
version: 1.0.0
display_name: 一键出成品流水线
display_name_en: One-Click Production Pipeline
description_zh: 一次跑完整条流水线：诊断、改写、复诊打分、口播稿与 SRT 字幕，可选画面处方，直接输出可发布成品包。
description_en: 'Run the full local human-voice pipeline in one step: diagnose, auto-select rewrite strength, rewrite, re-diagnose, generate spoken script and SRT, and optionally prescribe video fixes; use when one draft must become a publish-ready package.'
agent_created: true
---
# 一键出成品流水线

## 概述

一键出成品：粘一段稿子，自动诊断、选力度、改词拆骨架、复查、出字幕；要出片就连 ffmpeg 处方一起给。

本技能封装了「人味引擎 v2.1」的对应模块。引擎是**纯本地、零依赖、零接口**的规则实现：所有计算在本机完成，不联网、不上传、不调用任何付费接口，原稿不落盘。

## 何时使用

- 手上只有一段原始中文稿，想一次跑完诊断→选力度→改写→复查打分→出字幕，直接拿到可发布成品包。
- 不想逐个调用指纹、诊断、口播、画面等单个工具，只要一个入口给出改动前后分数对照和下一步建议。
- 同一段稿子还要配画面：勾选画面问题后，连 ffmpeg 真实感处方一并输出。

不适用：英文稿、少于 20 字的片段、法律/学术等不容改动的正式文档；只想做其中一步时应改用对应单项技能。

## 快速开始

脚本位于 `scripts/`，Node.js 直接运行，从 stdin 传入 JSON：

```bash
# 1) 查看引擎版本
echo '{"fn":"version"}' | node scripts/run.js

# 2) 调用本技能主函数（pipeline）
echo '{"fn":"pipeline","text":"把你的中文稿粘在这里","opts":{}}' | node scripts/run.js
```

> `version` 为字符串属性，直接读取 `scripts/engine.js` 中的 `E.version` 即可；主函数用法见下方「输入与输出」。

在对话中调用时，优先使用 `scripts/engine.js` 提供的函数，不要凭记忆重写规则；引擎导出到 `window.HumanVoice` 与 `module.exports`，可在 Node 中 `require('./scripts/engine.js')` 后直接调用。

## 工作流程

### 1. 接收输入
确认输入为中文文本（画面处方例外，接收问题 ID 列表）。空输入、过短输入、英文稿按引擎返回的 `ok:false / msg` 原样告知用户，不要强行处理。

### 2. 选择函数与参数

| 函数 | 用途 | 关键参数 |
| --- | --- | --- |
| `fingerprint(text)` | 提取风格指纹 | text ≥ 120 字中文，500 字以上更准 |
| `spokenRewrite(text, level)` | 书面词换口语词 | level 1=轻 / 2=标准 / 3=狠 |
| `speakScript(text, opts)` | 口播稿 + SRT | level、wpm(默认240)、maxLen(默认24)、stress |
| `diagnose(text)` | AI 味诊断 | text ≥ 20 字 |
| `autoFix(text, level)` | 安全替换 | level 1-3 |
| `buildFixPrompt(result, original, profile)` | 生成修复指令 | 诊断结果 + 原文 + 可选指纹 |
| `videoPrescribe(opts)` | 画面处方 | opts.issues = 问题 ID 数组 |
| `pipeline(text, opts)` | 一键流水线 | opts.video / issues / wpm / maxLen / stress |

画面处方的问题 ID：`smooth`(太干净)、`float`(运镜飘)、`light`(光无来处)、`hand`(动作穿模)、`talk`(口型对不上)、`text`(画面文字糊)、`skin`(塑料感)、`sound`(无环境声)、`fps`(帧率不对)、`loop`(一镜到底太长)。

### 3. 解释结果
- 诊断分档：≥70 很重 / ≥50 明显 / ≥30 有点 / <30 干净。
- 口播标记：`／` 是气口，`‖` 是较长停顿，`「」` 是重音。
- 一键流水线会给出`改动前分数 → 改动后分数`，并给出下一步建议（补素材还是可以开念）。

### 4. 交付
逐项给出可复制/可下载的文本；给出后续动作建议（例如先录指纹再写稿，或分数仍高时补一个真实细节）。

## 输出规范

- 先给结论，再给明细；分数与数字一律来自引擎，不估算、不编造。
- 字幕使用标准 SRT 格式（序号 / 时间轴 / 文本 / 空行）。
- ffmpeg 命令原样给出，提醒用户先把 `in.mp4` 换成自己的文件名。
- 涉及数字、事实、引语时，只使用用户提供的信息；缺失处用 `[待你补：…]` 占位。

## 边界与合规

- 这是**规则引擎**，不是大模型；依据中文写作的可测量特征，会有误判。
- **不做绕过检测**：不上传、不接第三方检测、不承诺任何检测分数。
- **不碰 AI 生成标识**：《人工智能生成合成内容标识办法》（2025-09-01 施行）禁止删除、篡改、隐匿 AI 生成标识。本技能只做风格自然化与真实素材注入；发布时该声明仍要声明。
- 不编造原文没有的经历、数字、引语或案例。

## 参考文件

- `references/engine-api.md` — 完整函数签名、返回字段与参数说明
- `references/rules-and-boundaries.md` — 词库、诊断规则、力度分档与边界
