# 发布前合规体检

六平台发布前自查技能。默认平台：抖音、小红书、视频号、微博、头条、快手（不含 B 站）。

## 目录
- `SKILL.md` — 工作流与判定口径
- `scripts/compliance_scan.py` — 零依赖本地文案扫描器
- `scripts/run.py` — JSON 入口
- `references/` — 平台规则要点与风险分类
- `templates/report-template.md` — 体检报告模板

## 调用
```bash
echo '{"text":"你的文案","platforms":["抖音","小红书"],"video_path":"可留空"}' | python scripts/run.py
```

## 边界
仅作发布前自查提示，不保证平台审核结果；不提供绕过审核的方法；不处理、不删改任何 AI 生成标识。
