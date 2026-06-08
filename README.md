# claude-skills

我自制的一些 [Claude Code](https://claude.com/claude-code) / Claude Agent Skills，沉淀自真实工作流。

| Skill | 作用 |
|-------|------|
| [`vibe-coding`](./vibe-coding) | 0→1 用 AI 做新产品的黄金链路引导（brainstorming → PRD → 设计 → 代码 → 验证 → review → 部署 → 复盘 11 阶段），含对已有项目的事后 audit 双模 |
| [`usage-diary`](./usage-diary) | 把当前对话整理成结构化的「Claude 使用日记」（.md + 自动渲染 .html） |
| [`enterprise-ai-landing`](./enterprise-ai-landing) | 评估企业 AI / 大模型需求该不该做、怎么落地（需求验证 → 拆解 → build-vs-buy 选型 → ROI） |
| [`wrap-decision`](./wrap-decision) | 用 WRAP 决策法（Widen / Reality-test / Attain distance / Prepare to be wrong）教练式陪你过一个艰难选择 |

## 用法

把对应文件夹放进 `~/.claude/skills/` 即可被 Claude Code 识别；用触发词或 `/<skill-name>` 调用。

## 说明

- `vibe-coding` 与 `usage-diary` 是与 Claude 协作迭代出来的。
- 各 skill 的触发词、执行流程见其内的 `skill.md` / `SKILL.md`。
