# Skill 模板

复制此模板创建新的 skill。

## YAML Frontmatter 模板

```yaml
---
name: my-skill
description: Brief description of what this skill does and when to use it. Include keywords that might trigger it automatically.
argument-hint: [optional-param]
disable-model-invocation: false
user-invocable: true
allowed-tools: Read, Grep, Glob
---

# Skill 名称

## 功能描述

描述这个 skill 的功能。

## 使用场景

- 场景描述 1
- 场景描述 2
- 场景描述 3

## 执行步骤

1. 第一步
2. 第二步
3. 第三步

## 输出格式

描述输出应该是什么格式。

## 注意事项

列出重要的注意事项和限制。
```

## 完整模板

```yaml
---
name: skill-name
description: A clear description of what this skill does. Use when [scenario 1], [scenario 2], or [scenario 3].
argument-hint: [param1] [param2]
allowed-tools: Tool1, Tool2
disable-model-invocation: false
user-invocable: true
---

# [Skill 显示名称]

## 功能说明

简要描述这个 skill 的功能和用途。

## 触发条件

Claude 会在以下情况下自动使用此 skill：
- 用户提到关键词1
- 用户提到关键词2
- 执行相关任务时

## 使用方法

### 自动调用
用户输入与描述相关的内容时自动触发。

### 手动调用
```
/skill-name [参数]
```

## 执行流程

1. **步骤一**: 描述第一步做什么
2. **步骤二**: 描述第二步做什么
3. **步骤三**: 描述第三步做什么

## 输出规范

输出的内容应该：
- 格式清晰
- 包含必要细节
- 突出重点信息

示例输出格式：
```
[输出模板]
```

## 相关资源

- [相关文档链接](reference.md)
- [示例](examples.md)

## 限制和注意事项

1. 限制1
2. 限制2

---
```

## 不同类型模板

### 参考型模板

```yaml
---
name: conventions
description: Coding conventions and patterns for this project
---

## 命名规范

- 变量: camelCase
- 常量: UPPER_SNAKE_CASE
- 类: PascalCase
- 文件: kebab-case

## 代码结构

- 每个函数最多 50 行
- 每个文件最多 300 行
- 使用明确的导出/导入

## 注释规范

- 公共 API 必须有 JSDoc
- 复杂逻辑需要注释解释
- 注释说明"为什么"而不是"是什么"
```

### 任务型模板

```yaml
---
name: task-name
description: Description of what task this performs
disable-model-invocation: true
---

Execute task $ARGUMENTS:

1. **Prepare**: Preparation steps
2. **Execute**: Main execution steps
3. **Verify**: Verification steps
4. **Cleanup**: Cleanup steps

Important: Always verify before proceeding to next step.
```

### 分析型模板

```yaml
---
name: analyze-name
description: Analyze [something] and provide insights
---

## Analysis Framework

When analyzing [subject]:

1. **Context**: Understand the context
2. **Components**: Break into components
3. **Relationships**: Examine relationships
4. **Patterns**: Identify patterns
5. **Insights**: Draw conclusions

## Output Format

```
### [Subject] Analysis

**Overview**: [Brief summary]

**Key Findings**:
- Finding 1
- Finding 2
- Finding 3

**Recommendations**:
- Recommendation 1
- Recommendation 2

**Risk Level**: [Low/Medium/High]
```
```

## 快速创建步骤

1. **创建目录**
   ```bash
   mkdir -p .claude/skills/your-skill-name
   ```

2. **创建 SKILL.md**
   复制上面的模板到 `.claude/skills/your-skill-name/SKILL.md`

3. **编辑内容**
   - 替换 `your-skill-name` 为实际名称
   - 填写 `description`
   - 编写 markdown 内容

4. **测试**
   ```bash
   /your-skill-name
   ```

## 检查清单

创建 skill 后检查：

- [ ] YAML frontmatter 格式正确（在 `---` 之间）
- [ ] `name` 字段小写，只含字母、数字、连字符
- [ ] `description` 包含触发关键词
- [ ] markdown 内容清晰完整
- [ ] 如果有支持文件，在 SKILL.md 中引用
- [ ] 测试 skill 是否正常工作

## 常用 Frontmatter 组合

### 默认（用户和 Claude 都可调用）
```yaml
---
name: my-skill
description: Description here
---
```

### 仅手动调用
```yaml
---
name: my-skill
description: Description here
disable-model-invocation: true
---
```

### 仅背景知识（用户不可调用）
```yaml
---
name: my-skill
description: Description here
user-invocable: false
---
```

### 带工具限制
```yaml
---
name: my-skill
description: Description here
allowed-tools: Read, Grep, Glob
---
```

### Subagent 中运行
```yaml
---
name: my-skill
description: Description here
context: fork
agent: Explore
---
```
