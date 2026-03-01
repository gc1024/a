# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Chinese A-share stock analysis toolkit with Claude Code skills integration. It provides real-time market data, policy analysis, and news fetching capabilities for China's A-share market.

## Common Commands

### Stock Analysis Tool
```bash
# Query real-time quotes
python .claude/skills/a-stock/scripts/a_stock_tool.py quote 600519

# Analyze a stock (comprehensive analysis)
python .claude/skills/a-stock/scripts/a_stock_tool.py analyze 600519

# Get hot stocks leaderboard
python .claude/skills/a-stock/scripts/a_stock_tool.py hot

# Search for stocks by name
python .claude/skills/a-stock/scripts/a_stock_tool.py search 茅台
```

### Policy Analysis Tool
```bash
# Get all policy news (uses MCP webReader)
python .claude/skills/a-stock/scripts/policy_fetcher.py

# Get specific sources only
python .claude/skills/a-stock/scripts/policy_fetcher.py --source cls
python .claude/skills/a-stock/scripts/policy_fetcher.py --source calendar

# Output JSON format
python .claude/skills/a-stock/scripts/policy_fetcher.py --json
```

### Using MCP webReader Directly
When fetching real-time policy news, use the MCP webReader tool directly for better results:
- 财联社电报: `https://www.cls.cn/telegraph` (works well)
- 第一财经: `https://www.yicai.com` (works well)
- 东方财富: Often returns 404, use alternative sources
- 新浪财经: May return 500 errors

## Skills Architecture

This repository uses Claude Code's skills system located in `.claude/skills/`:

```
.claude/skills/
├── a-stock/              # A股分析 skill
│   ├── SKILL.md          # YAML frontmatter + markdown documentation
│   ├── scripts/          # Python helper scripts
│   │   ├── a_stock_tool.py
│   │   └── policy_fetcher.py
│   ├── a-stock-config.md # Stock codes, sectors, financial benchmarks
│   ├── examples.md       # Usage examples
│   ├── prompt.md         # Standard prompt templates
│   └── policies/
│       └── china-policies.md  # China policy framework reference
└── skill-guide/          # Meta-skill for creating other skills
    ├── SKILL.md
    ├── template.md
    └── examples.md
```

### SKILL.md Frontmatter Format
```yaml
---
name: skill-name
description: When to use this skill (include trigger keywords)
allowed-tools: Tool1, Tool2  # Optional: restrict available tools
---
```

## Stock Code Conventions

Stock codes must be prefixed with market identifier:

| Market | Prefix | Code Pattern | Example |
|--------|--------|--------------|---------|
| Shanghai Mainboard | `sh` | 600xxx, 601xxx, 603xxx | sh600000 |
| Shanghai STAR | `sh` | 688xxx | sh688981 |
| Shenzhen Mainboard | `sz` | 000xxx, 001xxx | sz000001 |
| Shenzhen ChiNext | `sz` | 300xxx | sz300750 |

**Important**: Many APIs accept bare codes (e.g., `600519`), but always convert to prefixed format (`sh600519`) for consistency.

## Data Sources and Limitations

### Free APIs (No Authentication)
- **Sina Finance**: `https://hq.sinajs.cn/list={code}` - Real-time quotes
- **Tencent Finance**: `https://qt.gtimg.cn/q={code}` - Backup quotes
- **Eastmoney**: `http://push2.eastmoney.com/api/qt/clist/get` - Hot stocks

### MCP webReader Sources
- **财联社** (cls.cn): Fastest, most reliable for breaking news
- **第一财经** (yicai.com): Good for market analysis
- Many Chinese financial sites have anti-scraping measures

### Rate Limiting
- Some sources return HTTP 429 when requested too frequently
- Stagger requests or use cached results when possible
- MCP webReader has its own rate limits

## Policy Analysis Framework

A-share market is policy-driven. Key policy types:
1. **货币政策**: 降准, 降息, LPR, MLF
2. **产业政策**: Strategic industries (tech, green energy, etc.)
3. **监管政策**: CSRC, banking regulations
4. **财政政策**: Tax cuts, infrastructure spending

Reference: `.claude/skills/a-stock/policies/china-policies.md`

## Installing Dependencies

```bash
# Core dependencies
pip install requests

# Optional: Professional data APIs (require registration)
pip install akshare tushare efinance
```

## Risk Disclaimer Requirements

All analysis outputs must include:
- "以上分析仅供参考，不构成投资建议"
- "股市有风险，投资需谨慎"
- "数据可能存在延迟或错误"
