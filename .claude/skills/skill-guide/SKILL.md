---
name: skill-guide
description: Guide for creating Claude Code skills. Use when asking how to create a skill, how to structure skills, or learning about skills development.
---

# Claude Code Skills 构建指南

本指南帮助你创建符合官方标准的 Claude Code skills。

## Skill 文件结构

```
.claude/skills/<skill-name>/
├── SKILL.md              # 主技能文件（必需）
├── template.md           # Claude 要填写的模板（可选）
├── examples/
│   └── sample.md         # 示例输出（可选）
└── scripts/
    └── helper.sh         # Claude 可执行的脚本（可选）
```

## SKILL.md 格式

每个 skill 必须有一个 `SKILL.md` 文件，包含两部分：

### 1. YAML Frontmatter（必需）

```yaml
---
name: my-skill
description: What this skill does and when to use it
argument-hint: [optional-param]
allowed-tools: Read, Grep
disable-model-invocation: false
user-invocable: true
---
```

### 2. Markdown 内容（说明）

```markdown
# Skill 名称

## 功能描述
简要说明这个 skill 做什么

## 使用场景
- 场景1
- 场景2

## 输出格式
定义输出格式规范
```

## Frontmatter 字段说明

| 字段 | 必需 | 说明 |
|-----|------|------|
| `name` | 否 | Skill 名称，变成 `/slash-command`。省略时使用目录名 |
| `description` | 推荐 | 功能说明和触发条件，Claude 用它决定何时自动加载 |
| `argument-hint` | 否 | 参数提示，如 `[filename]` 或 `[issue-number]` |
| `disable-model-invocation` | 否 | `true` 时仅用户可调用，防止 Claude 自动触发 |
| `user-invocable` | 否 | `false` 时从菜单隐藏，仅 Claude 可调用 |
| `allowed-tools` | 否 | Skill 激活时无需授权的工具列表 |
| `model` | 否 | Skill 使用的模型 |
| `context` | 否 | `fork` 时在 subagent 中运行 |
| `agent` | 否 | `context: fork` 时使用的 subagent 类型 |
| `hooks` | 否 | 限定于此 skill 生命周期的 hooks |

## 参数传递

### 使用 $ARGUMENTS

```yaml
---
name: deploy
description: Deploy application to production
---

Deploy $ARGUMENTS to production:
1. Run tests
2. Build application
3. Push to deployment target
```

调用：`/deploy staging` → 将 `staging` 替换 `$ARGUMENTS`

### 使用位置参数

```yaml
---
name: migrate
description: Migrate component between frameworks
---

Migrate $0 from $1 to $2.
```

调用：`/migrate Button React Vue`

## 字符串替换

| 变量 | 说明 |
|-----|------|
| `$ARGUMENTS` | 所有参数 |
| `$ARGUMENTS[N]` 或 `$N` | 第 N 个参数（从 0 开始） |
| `${CLAUDE_SESSION_ID}` | 当前会话 ID |

## Skill 类型

### 参考型 Skill

提供知识供 Claude 应用：

```yaml
---
name: api-conventions
description: API design patterns for this codebase
---

When writing API endpoints:
- Use RESTful naming conventions
- Return consistent error formats
- Include request validation
```

### 任务型 Skill

执行特定操作，通常手动调用：

```yaml
---
name: deploy
description: Deploy the application to production
disable-model-invocation: true
---

Deploy $ARGUMENTS:
1. Run the test suite
2. Build the application
3. Push to the deployment target
```

## 支持文件的引用

在 SKILL.md 中引用支持文件：

```markdown
## Additional resources

- For complete API details, see [reference.md](reference.md)
- For usage examples, see [examples.md](examples.md)
- For the template, see [template.md](template.md)
```

保持 SKILL.md 在 500 行以下，将详细内容移到支持文件。

## Skills 的位置

| 位置 | 路径 | 适用于 |
|-----|------|--------|
| 企业 | 参阅托管设置 | 组织内所有用户 |
| 个人 | `~/.claude/skills/<skill-name>/SKILL.md` | 你的所有项目 |
| **项目** | `.claude/skills/<skill-name>/SKILL.md` | **仅此项目** |
| Plugin | `<plugin>/skills/<skill-name>/SKILL.md` | 启用 plugin 的位置 |

优先级：企业 > 个人 > 项目

## 示例：解释代码 Skill

```yaml
---
name: explain-code
description: Explains code with visual diagrams and analogies. Use when explaining how code works, teaching about a codebase, or when the user asks "how does this work?"
---

When explaining code, always include:

1. **Start with an analogy**: Compare the code to something from everyday life
2. **Draw a diagram**: Use ASCII art to show the flow, structure, or relationships
3. **Walk through the code**: Explain step-by-step what happens
4. **Highlight a gotcha**: What's a common mistake or misconception?

Keep explanations conversational. For complex concepts, use multiple analogies.
```

## 测试 Skill

### 方式1：让 Claude 自动调用

```
How does this code work?
```

### 方式2：直接调用

```
/explain-code src/auth/login.ts
```

## 最佳实践

1. **描述要具体**：包含用户可能说的关键词
2. **保持专注**：每个 skill 做一件事
3. **使用支持文件**：将详细内容移到单独文件
4. **添加参数提示**：用 `argument-hint` 帮助用户
5. **考虑触发条件**：
   - 需要手动控制？添加 `disable-model-invocation: true`
   - 仅背景知识？添加 `user-invocable: false`

## 常见问题

### Skill 未触发
- 检查描述是否包含相关关键词
- 尝试重新表述请求
- 使用 `/skill-name` 直接调用

### Skill 触发太频繁
- 使描述更具体
- 添加 `disable-model-invocation: true`

## 高级模式

### 动态上下文注入

使用 `!command`` 语法在运行前执行命令：

```yaml
---
name: pr-summary
description: Summarize pull request changes
---

## PR context
- Diff: !`gh pr diff`
- Comments: !`gh pr view --comments`

## Your task
Summarize this pull request...
```

### 在 Subagent 中运行

```yaml
---
name: deep-research
description: Research a topic thoroughly
context: fork
agent: Explore
---

Research $ARGUMENTS thoroughly:
1. Find relevant files using Glob and Grep
2. Read and analyze the code
3. Summarize findings
```

## 参考资源

- 官方文档：https://code.claude.com/docs/zh-CN/skills
- Subagents：用于专门的代理任务
- Hooks：自动化工作流
- Memory：持久上下文管理

---

**最后更新：2026-03-01**
