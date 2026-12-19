---
name: renwei-publish-check
description: Run a local pre-publish compliance self-check for Chinese short-video copy across Douyin, Xiaohongshu, WeChat Channels, Weibo, Toutiao and Kuaishou, returning per-platform risk flags and rewrite suggestions; use before publishing to catch absolute claims, efficacy promises and misleading hooks.
version: 1.0.0
display_name: 发布前合规体检
display_name_en: Pre-Publish Compliance Check
description_zh: 发布前给中文文案做六平台合规自查：定位极限词、功效承诺与诱导话术，按抖音、小红书、视频号、微博、头条、快手分别给出风险等级与安全改写建议。
description_en: Run a local pre-publish compliance self-check for Chinese short-video copy across Douyin, Xiaohongshu, WeChat Channels, Weibo, Toutiao and Kuaishou, returning per-platform risk flags and rewrite suggestions; use before publishing to catch absolute claims, efficacy promises and misleading hooks.
agent_created: true
---
# 发布前合规体检

## 概述

上传视频、粘贴文案，30 秒内知道这条能不能发、会被哪个平台卡。本技能把该流程做成**本地可复现**的自查：文案扫描 + 平台差异提示 + 结构化报告。默认六平台口径：**抖音 → 小红书 → 视频号 → 微博 → 头条 → 快手**（不含 B 站）。

## 何时使用

- 一条视频/一组文案要发多个平台，发布前想知道哪个平台风险更高
- 文案里有「最」「第一」「100%」「稳赚」「根治」等可疑表述，需要定位并改写
- 需要一份可留存的体检报告，标出风险词、位置、原因与替换建议

不适用：需要平台官方审核结论的场景；本技能不替代平台审核，也不保证通过。

## 工作流程

### 1. 收集输入
- **平台**：让用户选择要发布的平台（默认六个全选）。
- **视频**：可选。在手机上本地读取，不上传服务器。本技能只读取文件名/时长等元数据与用户提供的字幕文本，不解析视频画面。
- **文案**：可选，但强烈建议填写。平台审核不只看标题，口播说的、字幕写的都算。若用户在剪映里已有字幕：文本 → 智能字幕 → 识别字幕 → 复制文字；带时间轴、带序号都会自动去掉。

### 2. 运行扫描
```bash
echo '{"text":"文案全文","platforms":["抖音","小红书","视频号","微博","头条","快手"],"video_path":""}' | python scripts/run.py
```
扫描器 `scripts/compliance_scan.py` 为零依赖 Python，输出 JSON：每个平台的风险等级、命中词与位置、原因、替换建议、以及平台专属提醒。

### 3. 人工复核
- 机器命中只是**提示**，需结合上下文判断：如「最」出现在「最后」不是极限词。
- 检查口播与字幕是否一致：两处都过审核。
- 检查是否保留 AI 生成标识与必要的资质声明（医疗、金融、教育等行业）。

### 4. 出具报告
按 `templates/report-template.md` 输出：总判定、分平台结果、命中明细表、修改建议、复审清单。结论用「建议修改后再发 / 低风险可发 / 需人工确认」三档，不使用绝对化承诺。

## 输出规范

- 分平台表格：平台 | 风险等级 | 命中数 | 主要问题 | 建议
- 命中明细：原词 | 位置 | 类别 | 为什么会被卡 | 安全替换
- 结尾固定声明：本结果仅为发布前自查提示，不代表平台审核结论，不保证通过或不被限流。

## 边界与合规（铁律）

- 不提供绕过审核、规避检测的方法；不承诺「必过」「必上推荐」「固定排名」。
- 不处理、不删改任何 AI 生成标识；《人工智能生成合成内容标识办法》要求 AI 生成内容主动标识，发布时照常声明。
- 不编造引用、案例、资质或数据。
- 涉及政治、违法、色情暴力和其他高风险内容，直接提示停止发布并走平台官方渠道，不做「优化通过」建议。

## 参考文件

- `references/platform-rules.md` — 六平台审核关注点差异
- `references/risk-categories.md` — 风险分类词表与替换原则
- `templates/report-template.md` — 报告模板
