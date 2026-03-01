# Skills 示例集合

## 示例1：代码审查 Skill

```yaml
---
name: review
description: Review code changes with security, performance, and best practices checks. Use when user asks to review code, check for bugs, or assess code quality.
---

When reviewing code, check:

1. **Security**: Look for SQL injection, XSS, auth issues
2. **Performance**: Check for N+1 queries, unnecessary loops
3. **Best practices**: Naming, error handling, documentation
4. **Tests**: Are there tests? Do they cover edge cases?

Provide specific, actionable feedback with code examples.
```

## 示例2：提交代码 Skill

```yaml
---
name: commit
description: Create git commits following project conventions. Use when user wants to commit changes.
disable-model-invocation: true
---

Follow git commit workflow:

1. Run git status to see changes
2. Run git diff to review changes
3. Check recent commit history for style
4. Stage relevant files
5. Create commit with descriptive message following conventions

Commit message format:
```
<type>: <description>

[optional detailed explanation]

Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>
```
```

## 示例3：解释技术概念 Skill

```yaml
---
name: explain
description: Explain technical concepts with analogies and examples. Use when teaching or clarifying how something works.
---

When explaining concepts:
1. Start with a simple analogy from everyday life
2. Provide a concrete example
3. Show the concept visually (ASCII art if helpful)
4. Address common misconceptions
5. Mention practical applications

Keep explanations accessible but accurate.
```

## 示例4：生成文档 Skill

```yaml
---
name: docs
description: Generate documentation for code. Use when user asks to document code, write API docs, or create README.
---

Generate documentation that includes:

1. **Overview**: What does this code do?
2. **Parameters**: Input types and descriptions
3. **Return values**: Output types and descriptions
4. **Examples**: Usage examples
5. **Error handling**: What can go wrong?
6. **Notes**: Important considerations

Use markdown format with code blocks.
```

## 示例5：重构代码 Skill

```yaml
---
name: refactor
description: Refactor code for better structure and readability. Use when code is messy, hard to understand, or needs improvement.
---

Refactoring checklist:

1. **Extract functions**: Break down large functions
2. **Rename variables**: Use clear, descriptive names
3. **Reduce duplication**: DRY principle
4. **Simplify logic**: Reduce nesting and complexity
5. **Add types**: TypeScript types or JSDoc comments
6. **Improve formatting**: Consistent style

Always run tests after refactoring to ensure behavior is preserved.
```

## 示例6：调试 Skill

```yaml
---
name: debug
description: Help debug code issues. Use when code has errors, unexpected behavior, or needs troubleshooting.
---

Debugging process:

1. **Understand the problem**: What should happen vs what is happening?
2. **Reproduce**: Can you reproduce the issue consistently?
3. **Examine clues**: Error messages, stack traces, logs
4. **Form hypotheses**: What could cause this?
5. **Test hypotheses**: Add logging, use debugger
6. **Fix and verify**: Apply fix and test thoroughly

Ask clarifying questions when the problem is unclear.
```

## 示例7：写测试 Skill

```yaml
---
name: test
description: Write tests for code. Use when user asks to add tests, cover edge cases, or improve test coverage.
---

Write tests that cover:

1. **Happy path**: Expected use cases
2. **Edge cases**: Boundary conditions, empty inputs
3. **Error cases**: Invalid inputs, error handling
4. **Integration**: How components work together

Use appropriate testing framework and follow existing test patterns.
```

## 示例8：环境设置 Skill

```yaml
---
name: setup
description: Guide project setup and installation. Use when setting up a new project or installing dependencies.
---

Setup process:

1. **Prerequisites**: List required tools and versions
2. **Installation**: Step-by-step install commands
3. **Configuration**: Environment variables and config files
4. **Verification**: Commands to verify setup
5. **Troubleshooting**: Common issues and solutions

Provide commands for the user's operating system when relevant.
```

## 场景示例

### 自动触发场景

用户说 "How does this work?" → `explain-code` 自动触发
用户说 "Review my changes" → `review` 自动触发
用户说 "Write tests for this" → `test` 自动触发

### 手动触发场景

用户输入 `/commit` → 触发提交 workflow
用户输入 `/deploy staging` → 部署到 staging 环境
用户输入 `/refactor src/auth.ts` → 重构指定文件

## 参数使用示例

### 单参数

```yaml
---
name: analyze
description: Analyze a file or directory
---

Analyze $0 for security vulnerabilities and code quality issues.
```

调用：`/analyze src/auth/login.ts`

### 多参数

```yaml
---
name: migrate
description: Migrate between frameworks
---

Migrate component $0 from $1 to $2 while preserving all functionality.
```

调用：`/migrate Button React Vue`

### 所有参数

```yaml
---
name: search
description: Search codebase
---

Search for: $ARGUMENTS
```

调用：`/search function loginUser --type js`
