# 短视频成片合规专家团

专家包已按 WorkBuddy 专家规范生成。

## 结构
- `.codebuddy-plugin/plugin.json` — 元信息、展示字段、成员配置
- `agents/` — Agent 人设与工作流（frontmatter 无 tools 字段）
- `skills/` — 随包附带的本地技能
- `avatars/` — 头像（PNG，512×512，≤500KB）
- `settings.json` — Team 型主理人指向（仅团队包）

## 校验与打包
```bash
python scripts/validate_expert.py <expert-dir>
python scripts/register_expert.py <expert-dir>
python scripts/package_expert.py <expert-dir> <output-dir>
```

## 合规
不编造案例与引用；不承诺必过审核、必上推荐或固定排名；不删改 AI 生成标识。
