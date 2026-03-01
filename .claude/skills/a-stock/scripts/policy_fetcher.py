#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实时政策资讯抓取工具 v5.0
支持使用MCP webReader获取高质量数据
"""

import requests
from datetime import datetime, timedelta
from typing import List, Dict
import json
import re
import subprocess
import sys


class PolicyNewsFetcher:
    """政策资讯实时抓取器"""

    def __init__(self, use_mcp: bool = True):
        self.use_mcp = use_mcp
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        }

    def fetch_with_mcp(self, url: str) -> str:
        """使用MCP webReader获取网页内容"""
        try:
            # 调用MCP工具
            result = subprocess.run(
                ['mcp', 'web-reader', 'webReader', '--url', url, '--timeout', '15'],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode == 0:
                # 解析MCP返回的JSON
                data = json.loads(result.stdout)
                if data.get('content'):
                    return data['content']
            return None
        except Exception as e:
            print(f"    MCP获取失败: {e}", file=sys.stderr)
            return None

    def fetch_cls_telegraph(self) -> List[Dict]:
        """财联社电报 - 最重要的快讯源"""
        news_list = []

        try:
            url = 'https://www.cls.cn/telegraph'

            if self.use_mcp:
                # 使用MCP获取
                content = self.fetch_with_mcp(url)
                if content:
                    # 解析财联社电报格式: 时间\n\n【标题】内容
                    lines = content.split('\n')
                    current_time = None

                    for line in lines:
                        # 匹配时间格式 HH:MM:SS
                        time_match = re.match(r'^(\d{2}:\d{2}:\d{2})$', line.strip())
                        if time_match:
                            current_time = time_match.group(1)
                            continue

                        # 匹配新闻标题 __【标题】__
                        title_match = re.match(r'__【(.+?)】__(.+)$', line.strip())
                        if title_match and current_time:
                            title = title_match.group(1)
                            content = title_match.group(2)

                            # 筛选政策相关
                            policy_keywords = ['政策', '国务院', '央行', '证监会', '降准', '降息',
                                             'LPR', 'MLF', '发改委', '财政部', '宏观', 'GDP',
                                             '通胀', '货币政策', '财政政策']

                            if any(kw in title for kw in policy_keywords) or any(kw in content for kw in policy_keywords):
                                news_list.append({
                                    'title': f"{title} {content[:50]}..." if len(content) > 50 else f"{title}",
                                    'time': f"{datetime.now().strftime('%Y-%m-%d')} {current_time}",
                                    'source': '财联社电报'
                                })

                                if len(news_list) >= 20:
                                    break
            else:
                # 直接HTTP请求
                response = requests.get(url, headers=self.headers, timeout=15)
                response.encoding = 'utf-8'

                # 简单解析
                pattern = r'(\d{2}:\d{2}:\d{2}).*?【(.+?)】(.+?)(?=\n\d{2}:\d{2}:\d{2}|$)'
                matches = re.findall(pattern, response.text, re.DOTALL)

                policy_keywords = ['政策', '国务院', '央行', '证监会', '降准', '降息', 'LPR', 'MLF']

                for time_str, title, content in matches[:30]:
                    if any(kw in title for kw in policy_keywords):
                        news_list.append({
                            'title': f"{title} {content[:50]}..." if len(content) > 50 else title,
                            'time': f"{datetime.now().strftime('%Y-%m-%d')} {time_str}",
                            'source': '财联社电报'
                        })

                        if len(news_list) >= 15:
                            break

        except Exception as e:
            news_list.append({'error': str(e), 'source': '财联社'})

        return news_list

    def fetch_em_news(self) -> List[Dict]:
        """东方财富宏观新闻"""
        news_list = []

        try:
            url = 'https://finance.eastmoney.com/a/cjxw.html'

            if self.use_mcp:
                content = self.fetch_with_mcp(url)
                if content:
                    # 解析东方财富的HTML结构
                    # 提取标题和链接
                    pattern = r'<a[^>]+href="([^"]+)"[^>]*>([^<]+)</a>'
                    matches = re.findall(pattern, content)

                    policy_keywords = ['政策', '国务院', '央行', '证监会', '降准', '降息',
                                     'LPR', 'MLF', '发改委', '财政部', '宏观', '经济']

                    for link, title in matches[:50]:
                        if any(kw in title for kw in policy_keywords):
                            news_list.append({
                                'title': title,
                                'link': link if link.startswith('http') else f'https://finance.eastmoney.com{link}',
                                'time': datetime.now().strftime('%Y-%m-%d'),
                                'source': '东方财富'
                            })

                            if len(news_list) >= 15:
                                break

        except Exception as e:
            news_list.append({'error': str(e), 'source': '东方财富'})

        return news_list

    def fetch_sina_flash(self) -> List[Dict]:
        """新浪7x24快讯"""
        news_list = []

        try:
            url = 'https://finance.sina.com.cn/7x24s/global.shtml'

            if self.use_mcp:
                content = self.fetch_with_mcp(url)
                if content:
                    # 解析新浪快讯
                    pattern = r'<p[^>]*data-time="([^"]+)"[^>]*>([^<]+)</p>'
                    matches = re.findall(pattern, content)

                    policy_keywords = ['政策', '国务院', '央行', '证监会', '降准', '降息']

                    for time_str, content_text in matches[:30]:
                        if any(kw in content_text for kw in policy_keywords):
                            news_list.append({
                                'title': content_text.strip(),
                                'time': time_str,
                                'source': '新浪快讯'
                            })

                            if len(news_list) >= 10:
                                break

        except Exception as e:
            news_list.append({'error': str(e), 'source': '新浪'})

        return news_list

    def get_important_policy_dates(self) -> List[Dict]:
        """获取重要政策时间节点"""
        current_date = datetime.now()
        year = current_date.year

        policy_events = [
            {
                'title': f'{year}年全国两会',
                'time': f'{year}-03-05',
                'focus': '政府工作报告、GDP目标、赤字率、政策基调',
                'market_impact': '重大'
            },
            {
                'title': '两会政策解读期',
                'time': f'{year}-03-10',
                'focus': '各部委政策发布会、记者会',
                'market_impact': '重要'
            },
            {
                'title': '一季度经济数据发布',
                'time': f'{year}-04-15',
                'focus': 'GDP、CPI、工业增加值等',
                'market_impact': '一般'
            },
            {
                'title': '中央政治局会议',
                'time': f'{year}-04-30',
                'focus': '一季度经济形势分析、政策定调',
                'market_impact': '重要'
            },
            {
                'title': '年中政治局会议',
                'time': f'{year}-07-25',
                'focus': '下半年经济工作部署',
                'market_impact': '重大'
            },
            {
                'title': '四中全会',
                'time': f'{year}-10-20',
                'focus': '重大改革议题、政策方向',
                'market_impact': '重大'
            },
            {
                'title': '中央经济工作会议',
                'time': f'{year}-12-10',
                'focus': '年度工作总结、次年政策方向',
                'market_impact': '重大'
            },
        ]

        result = []
        for event in policy_events:
            try:
                event_time = datetime.strptime(event['time'], '%Y-%m-%d')
                # 显示未来30天内的事件
                if event_time > current_date and event_time <= current_date + timedelta(days=30):
                    result.append(event)
            except ValueError:
                continue

        return result

    def fetch_all_policies(self) -> Dict[str, List[Dict]]:
        """获取所有来源的政策资讯"""
        method = "MCP" if self.use_mcp else "HTTP"
        print(f"正在获取政策资讯 (使用{method})...\n")

        result = {}

        # 1. 财联社电报（最重要）
        print("  获取财联社电报...", end='', flush=True)
        cls_news = self.fetch_cls_telegraph()
        valid_count = len([x for x in cls_news if 'error' not in x and x.get('title')])
        print(f" {valid_count} 条")
        result['财联社电报'] = cls_news

        # 2. 东方财富
        print("  获取东方财富...", end='', flush=True)
        em_news = self.fetch_em_news()
        valid_count = len([x for x in em_news if 'error' not in x and x.get('title')])
        print(f" {valid_count} 条")
        result['东方财富'] = em_news

        # 3. 新浪快讯
        print("  获取新浪快讯...", end='', flush=True)
        sina_news = self.fetch_sina_flash()
        valid_count = len([x for x in sina_news if 'error' not in x and x.get('title')])
        print(f" {valid_count} 条")
        result['新浪快讯'] = sina_news

        # 4. 政策日历
        print("  查询政策日程...", end='', flush=True)
        policy_dates = self.get_important_policy_dates()
        print(f" {len(policy_dates)} 个即将到来")
        result['政策日历'] = policy_dates

        return result


def format_policies_output(policies: Dict[str, List[Dict]], show_all: bool = False, limit: int = 5) -> str:
    """格式化政策资讯输出"""
    output = []

    output.append("=" * 80)
    output.append(f"【实时政策资讯】{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    output.append("=" * 80)

    # 先显示政策日历
    if '政策日历' in policies and policies['政策日历']:
        output.append(f"\n{'─' * 80}")
        output.append("📅 重要政策日历（未来30天）")
        output.append("─" * 80)

        for event in policies['政策日历']:
            output.append(f"\n📌 {event['title']}")
            output.append(f"   时间: {event['time']}")
            output.append(f"   关注点: {event['focus']}")
            output.append(f"   市场影响: {event['market_impact']}")

    # 显示新闻源
    for source_name, items in policies.items():
        if source_name in ['政策日历']:
            continue

        if not items:
            continue

        valid_items = [x for x in items if 'error' not in x and x.get('title')]
        if not valid_items:
            continue

        output.append(f"\n{'─' * 80}")
        output.append(f"📌 {source_name} ({len(valid_items)}条)")
        output.append("─" * 80)

        display_limit = len(valid_items) if show_all else min(limit, len(valid_items))

        for i, item in enumerate(valid_items[:display_limit], 1):
            output.append(f"\n{i}. {item.get('title', 'N/A')}")
            if item.get('time'):
                output.append(f"   时间: {item['time']}")
            if item.get('link') and show_all:
                output.append(f"   链接: {item['link']}")

        if not show_all and len(valid_items) > display_limit:
            output.append(f"\n   ... 还有 {len(valid_items) - display_limit} 条")

        if any('error' in x for x in items):
            error_items = [x for x in items if 'error' in x]
            if error_items:
                output.append(f"\n⚠️  {error_items[0].get('error', 'Error')}")

    output.append(f"\n{'=' * 80}")
    output.append("💡 提示: 使用 --all 查看全部, --limit N 指定条数, --no-mcp 禁用MCP")
    output.append("=" * 80)

    return "\n".join(output)


def main():
    import argparse

    parser = argparse.ArgumentParser(description='实时政策资讯抓取工具 (支持MCP)')
    parser.add_argument('--source', choices=['all', 'cls', 'em', 'sina', 'calendar'],
                       default='all', help='指定来源')
    parser.add_argument('--all', action='store_true', help='显示全部结果')
    parser.add_argument('--json', action='store_true', help='输出JSON格式')
    parser.add_argument('--limit', type=int, default=5, help='显示条数 (默认5)')
    parser.add_argument('--no-mcp', action='store_true', help='不使用MCP，使用直接HTTP请求')

    args = parser.parse_args()

    use_mcp = not args.no_mcp
    fetcher = PolicyNewsFetcher(use_mcp=use_mcp)

    if args.source == 'all':
        policies = fetcher.fetch_all_policies()
    elif args.source == 'cls':
        policies = {'财联社电报': fetcher.fetch_cls_telegraph()}
    elif args.source == 'em':
        policies = {'东方财富': fetcher.fetch_em_news()}
    elif args.source == 'sina':
        policies = {'新浪快讯': fetcher.fetch_sina_flash()}
    elif args.source == 'calendar':
        policies = {'政策日历': fetcher.get_important_policy_dates()}

    if args.json:
        print(json.dumps(policies, ensure_ascii=False, indent=2))
    else:
        print(format_policies_output(policies, show_all=args.all, limit=args.limit))


if __name__ == '__main__':
    main()
