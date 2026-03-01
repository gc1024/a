# Claude Code Skills - A股分析

一套完整的中国 A 股市场分析技能集，基于 Claude Code Skills 系统构建。

## 目录结构

```
.claude/
├── skills/
│   ├── a-stock/                      # A股分析 Skill
│   │   ├── SKILL.md                  # 主技能文件 (YAML + 文档)
│   │   ├── scripts/                  # Python 工具脚本
│   │   │   ├── a_stock_tool.py       # 股票数据获取工具
│   │   │   └── policy_fetcher.py     # 实时政策资讯抓取工具
│   │   ├── a-stock-config.md         # 配置 (代码映射、行业分类、财务指标)
│   │   ├── examples.md               # 使用示例
│   │   ├── prompt.md                 # Prompt 模板
│   │   └── policies/
│   │       └── china-policies.md     # 中国政策框架参考
│   └── skill-guide/                  # Skills 构建指南
│       ├── SKILL.md
│       ├── template.md
│       └── examples.md
└── README.md                          # 本文档
```

## 快速开始

### 1. 安装依赖

```bash
pip install requests
```

可选：安装专业财经数据接口

```bash
pip install akshare tushare efinance
```

### 2. 使用 Python 工具

#### 股票数据工具 (a_stock_tool.py)

```bash
# 查询行情
python .claude/skills/a-stock/scripts/a_stock_tool.py quote 600519

# 分析个股
python .claude/skills/a-stock/scripts/a_stock_tool.py analyze 000001

# 热门股票
python .claude/skills/a-stock/scripts/a_stock_tool.py hot

# 搜索股票
python .claude/skills/a-stock/scripts/a_stock_tool.py search 茅台

# 政策影响分析
python .claude/skills/a-stock/scripts/a_stock_tool.py policy-impact 降准

# 年度政策
python .claude/skills/a-stock/scripts/a_stock_tool.py yearly-policies --year 2025
```

#### 政策资讯抓取工具 (policy_fetcher.py)

```bash
# 获取所有政策资讯 (推荐)
python .claude/skills/a-stock/scripts/policy_fetcher.py

# 指定来源
python .claude/skills/a-stock/scripts/policy_fetcher.py --source cls      # 财联社
python .claude/skills/a-stock/scripts/policy_fetcher.py --source calendar  # 政策日历

# 输出 JSON 格式
python .claude/skills/a-stock/scripts/policy_fetcher.py --json

# 禁用 MCP (使用直接 HTTP 请求)
python .claude/skills/a-stock/scripts/policy_fetcher.py --no-mcp
```

### 3. 使用 Claude Code Skills

直接在 Claude Code 中调用：

```
/a-stock 查询贵州茅台股价
/a-stock 分析比亚迪
/a-stock 今天有什么政策新闻
/a-stock 降准对股市有什么影响
```

## Skills 详解

### a-stock Skill

**功能：** 中国 A 股市场智能分析

**支持场景：**
- 实时行情查询
- 个股深度分析 (基本面 + 技术面 + 消息面)
- 政策解读与影响评估
- 市场新闻汇总
- 热门股票排行
- 股票搜索

**数据来源：**
- 实时行情：新浪财经 API、腾讯财经 API
- 市场新闻：财联社、第一财经、新浪财经
- 政策信息：证监会、央行、发改委官网

### skill-guide Skill

**功能：** Claude Code Skills 构建指南

**内容：**
- Skill 创建流程
- Frontmatter 字段说明
- 不同类型 Skill 模板
- 示例集合

## 数据源说明

### 免费数据源

| 数据源 | 用途 | 状态 |
|-------|------|------|
| 新浪财经 API | 实时行情 | ✅ 稳定 |
| 腾讯财经 API | 实时行情 | ✅ 稳定 |
| 东方财富 API | 热门股票 | ✅ 稳定 |
| 财联社 (MCP) | 快讯 | ✅ 推荐 |
| 第一财经 (MCP) | 深度分析 | ✅ 推荐 |

### MCP webReader 使用

允许使用 MCP 工具时，可直接获取网页内容：

| 网站 | URL | 说明 |
|-----|-----|------|
| 财联社电报 | https://www.cls.cn/telegraph | 最快快讯 |
| 第一财经 | https://www.yicai.com | 深度分析 |
| 东方财富 | https://finance.eastmoney.com | 部分页面 404 |
| 新浪财经 | https://finance.sina.com.cn | 可能返回 500 |

### 专业数据源 (可选)

| 数据源 | 特点 | 费用 |
|-------|------|------|
| Tushare | 数据全面 | 有免费额度 |
| AkShare | 免费开源 | 完全免费 |
| efinance | 东方财富数据 | 免费 |

## 核心功能

### 1. 实时行情
- 支持沪深全部 A 股
- 包含价格、涨跌幅、成交量等核心数据
- 支持批量查询

### 2. 个股分析
- **基本面**：估值 (PE/PB/PEG)、盈利能力、财务健康
- **技术面**：趋势判断、支撑压力、量价关系
- **消息面**：最新新闻、政策影响、催化剂

### 3. 政策分析
- 政策级别评估 (国家级/部级/地方级)
- 受益板块分析
- 政策生命周期判断
- 历史参考对比

### 4. 市场资讯
- 实时快讯 (财联社电报)
- 深度分析 (第一财经)
- 政策日历 (未来30天重要事件)

## 股票代码规则

| 市场 | 前缀 | 代码格式 | 示例 |
|-----|------|---------|------|
| 上海主板 | sh | 600xxx, 601xxx, 603xxx | sh600000 |
| 上海科创板 | sh | 688xxx | sh688981 |
| 深圳主板 | sz | 000xxx, 001xxx | sz000001 |
| 深圳创业板 | sz | 300xxx | sz300750 |

## 注意事项

### 风险提示
1. **所有分析仅供参考，不构成投资建议**
2. 股市有风险，投资需谨慎
3. 数据可能存在延迟或错误
4. 不承诺收益，不隐瞒风险

### 使用限制
1. 免费数据源有访问频率限制
2. MCP webReader 有速率限制 (HTTP 429)
3. 新闻抓取需遵守 robots 协议
4. 不建议用于程序化交易

### A 股特色
- **政策市**：政策对市场影响巨大，需重点关注
- **涨跌停限制**：主板 ±10%，创业板/科创板 ±20%
- **T+1 交易**：当日买入次日才能卖出
- **交易时间**：9:30-11:30, 13:00-15:00

## 更新日志

### 2026-03-01
- 新增 `policy_fetcher.py` 实时政策资讯抓取工具
- 支持 MCP webReader 获取高质量网页内容
- 添加政策日历功能 (未来30天重要事件)
- 新增年度政策汇总 (`yearly-policies` 命令)
- 完善 Skill 文档结构

### 初始版本
- 包含完整的 A 股分析文档体系
- 支持实时行情、新闻、分析功能
- 提供使用示例和 Prompt 模板

## 常见问题

### Q: MCP webReader 遇到 429 错误？
A: 请求过于频繁，等待片刻后重试，或使用 `--no-mcp` 参数切换到 HTTP 请求模式。

### Q: 数据有延迟？
A: 免费数据源通常有 15-20 秒延迟，实时数据需付费接口。

### Q: 政策资讯不准确？
A: 政策分析基于公开信息和历史数据，需结合官方渠道核实。

### Q: 如何获取更详细的财务数据？
A: 建议使用 Tushare 或 AkShare，它们提供更全面的财务数据。

## 参考文档

- [SKILL.md](skills/a-stock/SKILL.md) - a-stock 主技能文档
- [a-stock-config.md](skills/a-stock/a-stock-config.md) - 配置文件
- [examples.md](skills/a-stock/examples.md) - 使用示例
- [prompt.md](skills/a-stock/prompt.md) - Prompt 模板
- [china-policies.md](skills/a-stock/policies/china-policies.md) - 政策框架

---

**免责声明：** 本项目所提供的数据、分析和建议仅供参考，不构成任何投资建议。股市有风险，投资需谨慎。
