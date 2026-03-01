#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股数据获取工具
支持实时行情、财务数据、新闻资讯、政策信息等数据获取
"""

import requests
import json
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import time


class AStockDataFetcher:
    """A股数据获取器"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def get_realtime_quote(self, stock_code: str) -> Dict:
        """
        获取实时行情数据

        Args:
            stock_code: 股票代码，如 '600000' 或 'sh600000'

        Returns:
            包含股票实时行情的字典
        """
        # 自动添加前缀
        if not stock_code.startswith(('sh', 'sz')):
            if stock_code.startswith('6'):
                stock_code = f'sh{stock_code}'
            else:
                stock_code = f'sz{stock_code}'

        # 优先使用腾讯财经API
        return self._get_tencent_quote(stock_code)

    def _get_tencent_quote(self, stock_code: str) -> Dict:
        """使用腾讯财经API获取实时行情"""
        url = f'https://qt.gtimg.cn/q={stock_code}'

        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'gbk'

            # 解析数据: v_sh600519="1~贵州茅台~600519~..."
            pattern = f'v_{stock_code}="(.*?)"'
            match = re.search(pattern, response.text)

            if match:
                values = match.group(1).split('~')
                # 腾讯API字段说明（根据实际数据）：
                # 0:未知, 1:名称, 2:代码, 3:当前价, 4:昨收, 5:今开
                # 6:成交量(手), 7:外盘, 8:内盘
                # 30:时间, 31:涨跌, 32:涨跌幅, 33:最高, 34:最低
                # 36:成交量(手), 37:成交额(万元), 38:换手率(%), 39:市盈率

                if len(values) > 39:
                    try:
                        price = float(values[3]) if values[3] else 0
                        close_prev = float(values[4]) if values[4] else 0

                        # 计算涨跌
                        change = float(values[31]) if len(values) > 31 and values[31] else 0
                        change_pct = float(values[32]) if len(values) > 32 and values[32] else 0

                        # 成交额需要转换从万元到元
                        amount_wan = float(values[37]) if len(values) > 37 and values[37] else 0

                        return {
                            'name': values[1],
                            'code': values[2],
                            'price': price,
                            'close_prev': close_prev,
                            'open': float(values[5]) if values[5] else 0,
                            'volume': float(values[6]) if values[6] else 0,  # 成交量(手)
                            'high': float(values[33]) if len(values) > 33 and values[33] else 0,
                            'low': float(values[34]) if len(values) > 34 and values[34] else 0,
                            'amount': amount_wan * 10000,  # 成交额(元)
                            'turnover': float(values[38]) if len(values) > 38 and values[38] else 0,  # 换手率%
                            'pe': float(values[39]) if len(values) > 39 and values[39] else 0,  # 市盈率
                            'change': change,
                            'change_pct': change_pct,
                            'time': values[30] if len(values) > 30 and values[30] else '',
                            'stock_code': stock_code
                        }
                    except (ValueError, IndexError) as e:
                        return {'error': f'数据解析失败: {str(e)}'}
            return {'error': '无法获取数据'}
        except Exception as e:
            return {'error': str(e)}

    def _get_sina_quote(self, stock_code: str) -> Dict:
        """使用新浪财经API获取实时行情（备选）"""
        url = f'https://hq.sinajs.cn/list={stock_code}'
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'gbk'

            data = response.text
            pattern = f'"{stock_code}=(.*?)";'
            match = re.search(pattern, data)

            if match:
                values = match.group(1).split(',')
                if len(values) > 30:
                    return {
                        'name': values[0],
                        'open': float(values[1]) if values[1] else 0,
                        'close_prev': float(values[2]) if values[2] else 0,
                        'price': float(values[3]) if values[3] else 0,
                        'high': float(values[4]) if values[4] else 0,
                        'low': float(values[5]) if values[5] else 0,
                        'buy': float(values[6]) if values[6] else 0,
                        'sell': float(values[7]) if values[7] else 0,
                        'volume': float(values[8]) if values[8] else 0,
                        'amount': float(values[9]) if values[9] else 0,
                        'date': values[30],
                        'time': values[31],
                        'stock_code': stock_code
                    }
            return {'error': '无法获取数据'}
        except Exception as e:
            return {'error': str(e)}

    def get_stock_list(self, market: str = 'all') -> List[Dict]:
        """
        获取股票列表

        Args:
            market: 'sh' 上海, 'sz' 深圳, 'all' 全部

        Returns:
            股票列表
        """
        # 从东方财富获取股票列表
        urls = {
            'sh': 'http://80.push2.eastmoney.com/api/qt/clist/get?pn=1&pz=20&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f3&fs=m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23&fields=f12,f13,f14',
            'sz': 'http://80.push2.eastmoney.com/api/qt/clist/get?pn=1&pz=20&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&fid=f3&fs=m:0+t:7,m:0+t:81,m:1+t:1&fields=f12,f13,f14',
        }

        results = []
        try:
            if market == 'all':
                markets_to_fetch = ['sh', 'sz']
            else:
                markets_to_fetch = [market]

            for m in markets_to_fetch:
                if m in urls:
                    response = requests.get(urls[m], headers=self.headers, timeout=10)
                    data = response.json()
                    if data.get('data') and data['data'].get('diff'):
                        for item in data['data']['diff']:
                            results.append({
                                'code': item.get('f12'),
                                'market': item.get('f13'),
                                'name': item.get('f14')
                            })
        except Exception as e:
            print(f"获取股票列表失败: {e}")

        return results

    def get_financial_data(self, stock_code: str) -> Dict:
        """
        获取财务数据摘要

        Args:
            stock_code: 股票代码

        Returns:
            财务数据字典
        """
        # 去除前缀
        clean_code = stock_code.replace('sh', '').replace('sz', '')

        url = f'https://emweb.securities.eastmoney.com/PC_HSF10/NewFinanceAnalysis/Index'
        params = {'type': 'web', 'code': clean_code}

        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            # 东方财富的数据是动态加载的，这里返回基本信息
            return {
                'note': '财务数据需要进一步解析页面或使用专业API',
                'stock_code': clean_code
            }
        except Exception as e:
            return {'error': str(e)}

    def get_stock_news(self, stock_code: str, limit: int = 10) -> List[Dict]:
        """
        获取股票相关新闻

        Args:
            stock_code: 股票代码
            limit: 返回数量限制

        Returns:
            新闻列表
        """
        clean_code = stock_code.replace('sh', '').replace('sz', '')

        # 东方财富个股新闻API
        url = 'http://np-anotice-stock.eastmoney.com/api/security/ann'
        params = {
            'sr': '-1',
            'page_size': limit,
            'page_index': 1,
            'ann_type': 'PA',
            'client_source': 'web',
            'f_node': '0',
            's_node': '0',
            'stock_list': f'{clean_code}'
        }

        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            data = response.json()

            news_list = []
            if data.get('data') and data['data'].get('list'):
                for item in data['data']['list']:
                    news_list.append({
                        'title': item.get('title'),
                        'date': item.get('notice_date'),
                        'url': item.get('url'),
                        'code': item.get('code')
                    })
            return news_list
        except Exception as e:
            return [{'error': str(e)}]

    def get_market_news(self, category: str = 'all', limit: int = 20) -> List[Dict]:
        """
        获取市场财经新闻

        Args:
            category: 新闻类别 (headline/quick/international等)
            limit: 返回数量

        Returns:
            新闻列表
        """
        # 财联社快讯API
        api_urls = {
            'headline': 'https://www.cls.cn/nodeapi/telegraphs',
            'quick': 'https://www.cls.cn/capi/telegraphs',
        }

        url = api_urls.get(category, api_urls['quick'])
        params = {
            'page': 1,
            'limit': limit
        }

        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            data = response.json()

            news_list = []
            if isinstance(data, dict) and data.get('data'):
                for item in data['data']['list']:
                    news_list.append({
                        'title': item.get('title'),
                        'content': item.get('brief'),
                        'time': item.get('ctime'),
                        'source': '财联社'
                    })
            return news_list
        except Exception as e:
            # 备选：返回简化信息
            return [{'note': '新闻获取失败，请稍后重试', 'error': str(e)}]

    def get_hot_stocks(self) -> List[Dict]:
        """
        获取热门股票列表

        Returns:
            热门股票列表
        """
        # 东方财富热门榜
        url = 'http://push2.eastmoney.com/api/qt/clist/get'
        params = {
            'pn': '1',
            'pz': '50',
            'po': '1',
            'np': '1',
            'ut': 'bd1d9ddb04089700cf9c27f6f7426281',
            'fltt': '2',
            'invt': '2',
            'fid': 'f62',  # 按换手率排序
            'fs': 'm:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23',
            'fields': 'f12,f13,f14,f2,f3,f5,f6,f62',
            'rt': '538'
        }

        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            data = response.json()

            hot_list = []
            if data.get('data') and data['data'].get('diff'):
                for item in data['data']['diff'][:30]:  # 取前30个
                    hot_list.append({
                        'code': item.get('f12'),
                        'name': item.get('f14'),
                        'price': item.get('f2'),
                        'change_pct': item.get('f3'),
                        'change_amount': item.get('f4'),
                        'volume': item.get('f5'),
                        'turnover': item.get('f62')
                    })
            return hot_list
        except Exception as e:
            return [{'error': str(e)}]

    def get_sector_data(self, sector_name: str) -> Dict:
        """
        获取板块数据

        Args:
            sector_name: 板块名称

        Returns:
            板块数据
        """
        # 东方财富板块行情
        url = 'http://push2.eastmoney.com/api/qt/clist/get'
        params = {
            'pn': '1',
            'pz': '100',
            'po': '1',
            'np': '1',
            'ut': 'bd1d9ddb04089700cf9c27f6f7426281',
            'fltt': '2',
            'invt': '2',
            'fid': 'f3',
            'fs': f'b:{sector_name}f:!50',  # 板块代码需要根据实际情况调整
            'fields': 'f12,f14,f2,f3,f5,f6,f62',
            'rt': '538'
        }

        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            data = response.json()

            sector_stocks = []
            if data.get('data') and data['data'].get('diff'):
                for item in data['data']['diff']:
                    sector_stocks.append({
                        'code': item.get('f12'),
                        'name': item.get('f14'),
                        'price': item.get('f2'),
                        'change_pct': item.get('f3'),
                        'volume': item.get('f5')
                    })

            return {
                'sector_name': sector_name,
                'stocks': sector_stocks,
                'total': len(sector_stocks)
            }
        except Exception as e:
            return {'error': str(e)}

    def analyze_stock(self, stock_code: str) -> Dict:
        """
        综合分析股票

        Args:
            stock_code: 股票代码

        Returns:
            综合分析结果
        """
        analysis = {
            'stock_code': stock_code,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'realtime': {},
            'news': [],
            'analysis': {}
        }

        # 获取实时行情
        quote = self.get_realtime_quote(stock_code)
        analysis['realtime'] = quote

        # 计算基本指标
        if 'error' not in quote:
            price = quote.get('price', 0)
            close_prev = quote.get('close_prev', 0)

            if close_prev > 0:
                change = price - close_prev
                change_pct = (change / close_prev) * 100

                # 基本判断
                if change_pct > 5:
                    trend = '强势上涨'
                elif change_pct > 2:
                    trend = '温和上涨'
                elif change_pct > -2:
                    trend = '震荡整理'
                elif change_pct > -5:
                    trend = '温和下跌'
                else:
                    trend = '强势下跌'

                analysis['analysis']['trend'] = trend

        # 获取相关新闻
        news = self.get_stock_news(stock_code, limit=5)
        analysis['news'] = news

        return analysis

    def get_policy_news(self, limit: int = 10) -> List[Dict]:
        """
        获取最新政策新闻

        Args:
            limit: 返回数量

        Returns:
            政策新闻列表
        """
        # 从财联社获取政策类新闻
        policy_keywords = ['政策', '证监会', '央行', '发改委', '财政部', '降准', '降息']
        policy_news = []

        try:
            # 获取市场新闻并筛选政策相关
            all_news = self.get_market_news(limit=50)
            for news in all_news:
                title = news.get('title', '')
                if any(keyword in title for keyword in policy_keywords):
                    policy_news.append(news)
                    if len(policy_news) >= limit:
                        break
        except Exception as e:
            policy_news = [{'error': str(e)}]

        # 如果没有获取到政策新闻，返回政策信息来源
        if not policy_news or any('error' in n for n in policy_news):
            policy_news = [
                {'source': '中国政府网', 'url': 'https://www.gov.cn', 'note': '国务院政策发布平台'},
                {'source': '证监会', 'url': 'http://www.csrc.gov.cn', 'note': '资本市场政策'},
                {'source': '央行', 'url': 'http://www.pbc.gov.cn', 'note': '货币政策'},
                {'source': '发改委', 'url': 'http://www.ndrc.gov.cn', 'note': '产业政策、规划'},
                {'source': '财政部', 'url': 'http://www.mof.gov.cn', 'note': '财政政策'}
            ]

        return policy_news

    def get_policy_beneficiaries(self, policy_type: str) -> Dict:
        """
        根据政策类型获取受益板块和标的

        Args:
            policy_type: 政策类型 (货币/财政/科技/绿色/消费等)

        Returns:
            受益板块和标的
        """
        # 政策与受益板块映射
        policy_map = {
            '货币': {
                '直接受益': ['银行', '券商'],
                '间接受益': ['地产', '基建'],
                '标的': {
                    '银行': ['招商银行', '平安银行', '宁波银行'],
                    '券商': ['中信证券', '东方财富', '中金公司'],
                    '地产': ['万科A', '保利发展'],
                    '基建': ['中国建筑', '中国中铁']
                }
            },
            '科技': {
                '直接受益': ['半导体', '人工智能', '软件'],
                '间接受益': ['消费电子', '通信'],
                '标的': {
                    '半导体': ['中芯国际', '北方华创', '中微公司'],
                    '人工智能': ['科大讯飞', '海康威视', '寒武纪'],
                    '软件': ['用友网络', '金山办公']
                }
            },
            '绿色': {
                '直接受益': ['光伏', '风电', '新能源汽车', '储能'],
                '间接受益': ['电力设备', '环保'],
                '标的': {
                    '光伏': ['隆基绿能', '通威股份', '阳光电源'],
                    '风电': ['金风科技', '明阳智能'],
                    '新能源汽车': ['比亚迪', '理想汽车', '蔚来'],
                    '储能': ['宁德时代', '派能科技']
                }
            },
            '消费': {
                '直接受益': ['食品饮料', '家电', '旅游'],
                '间接受益': ['白酒', '免税'],
                '标的': {
                    '食品饮料': ['海天味业', '中炬高新'],
                    '家电': ['美的集团', '格力电器'],
                    '白酒': ['贵州茅台', '五粮液', '泸州老窖'],
                    '免税': ['中国中免']
                }
            },
            '军工': {
                '直接受益': ['航空装备', '军工电子'],
                '间接受益': ['新材料', '通信'],
                '标的': {
                    '航空装备': ['中航沈飞', '航发动力'],
                    '军工电子': ['紫光国微', '鸿远电子']
                }
            },
            '降准': {
                '直接受益': ['银行'],
                '间接受益': ['地产', '券商'],
                '逻辑': '释放流动性，银行可贷资金增加'
            },
            '降息': {
                '直接受益': ['全市场'],
                '逻辑': '降低融资成本，刺激经济活动'
            }
        }

        return policy_map.get(policy_type, {
            'note': f'未知政策类型: {policy_type}',
            'known_types': list(policy_map.keys())
        })

    def get_yearly_policies(self, year: int = None) -> Dict:
        """
        获取指定年度的重要政策

        Args:
            year: 年份，默认为当前年份

        Returns:
            年度重要政策汇总
        """
        if year is None:
            year = datetime.now().year

        # 2025-2026年重要政策时间线
        yearly_policies = {
            2025: {
                'year': '2025',
                'theme': '十四五规划收官年 + 新质生产力',
                'key_policies': [
                    {
                        'name': '新质生产力',
                        'type': '产业政策',
                        'level': '国家级',
                        'status': '加速推进',
                        'beneficiaries': ['人工智能', '新能源', '生物制造', '商业航天', '低空经济'],
                        'key_stocks': ['科大讯飞', '宁德时代', '中航沈飞', '万丰奥威'],
                        'description': '推动科技创新引领产业升级，发展新质生产力是首要任务'
                    },
                    {
                        'name': '设备更新和消费品以旧换新',
                        'type': '财政政策',
                        'level': '国家级',
                        'status': '落地实施',
                        'beneficiaries': ['工业母机', '工程机械', '家电', '汽车'],
                        'key_stocks': ['汇川技术', '三一重工', '美的集团', '比亚迪'],
                        'description': '中央财政安排专项资金支持设备更新和以旧换新'
                    },
                    {
                        'name': '房地产白名单融资机制',
                        'type': '监管政策',
                        'level': '部级',
                        'status': '持续优化',
                        'beneficiaries': ['优质房地产', '国有银行'],
                        'key_stocks': ['保利发展', '招商银行', '万科A'],
                        'description': '建立城市房地产融资协调机制，支持合格项目融资'
                    },
                    {
                        'name': '人工智能+行动',
                        'type': '产业政策',
                        'level': '国家级',
                        'status': '加速推进',
                        'beneficiaries': ['算力', 'AI应用', '数据中心'],
                        'key_stocks': ['中科曙光', '海光信息', '工业富联', '浪潮信息'],
                        'description': '加快人工智能赋能千行百业，建设算力基础设施'
                    },
                    {
                        'name': '资本市场高质量发展',
                        'type': '监管政策',
                        'level': '国家级',
                        'status': '深化改革',
                        'beneficiaries': ['券商', '优质上市公司'],
                        'key_stocks': ['中信证券', '东方财富', '中国银河'],
                        'description': '全面注册制落地，IPO节奏优化，鼓励分红回购'
                    }
                ],
                'policy_calendar': [
                    {'month': '3月', 'event': '全国两会', 'focus': '政府工作报告、GDP目标、赤字率'},
                    {'month': '7月', 'event': '政治局会议', 'focus': '半年经济定调'},
                    {'month': '10月', 'event': '五中全会', 'focus': '十五五规划建议'},
                    {'month': '12月', 'event': '中央经济工作会议', 'focus': '2026年政策方向'}
                ]
            },
            2026: {
                'year': '2026',
                'theme': '十五五规划开局年 + 双碳目标关键期',
                'key_policies': [
                    {
                        'name': '十五五规划纲要',
                        'type': '规划',
                        'level': '国家级',
                        'status': '预期酝酿',
                        'beneficiaries': ['待明确'],
                        'description': '2025年10月五中全会将审议十五五规划建议'
                    },
                    {
                        'name': '2030碳达峰攻坚',
                        'type': '产业政策',
                        'level': '国家级',
                        'status': '持续推进',
                        'beneficiaries': ['新能源', '储能', '电网', '节能环保'],
                        'key_stocks': ['隆基绿能', '宁德时代', '国电南瑞', '龙源电力'],
                        'description': '距离2030碳达峰目标仅剩5年，政策力度将持续加大'
                    }
                ],
                'policy_calendar': [
                    {'month': '3月', 'event': '全国两会', 'focus': '十五五规划正式发布'},
                    {'month': '全年', 'event': '各领域十五五专项规划', 'focus': '细分行业政策'}
                ]
            }
        }

        return yearly_policies.get(year, {
            'error': f'暂无{year}年政策数据',
            'available_years': list(yearly_policies.keys())
        })

    def analyze_policy_impact(self, policy_name: str) -> Dict:
        """
        分析政策对市场的影响

        Args:
            policy_name: 政策名称

        Returns:
            政策影响分析
        """
        # 常见政策的影响分析
        common_policies = {
            '降准': {
                'level': '国家级',
                'type': '货币政策',
                'impact_level': '重大',
                'duration': '中期',
                'beneficiaries': ['银行', '券商', '地产', '基建'],
                'logic': '释放长期资金，降低银行资金成本，刺激信贷投放',
                'historical': '近5次降准次日上证平均涨幅+1.2%',
                'phase': '成熟期'
            },
            '降息': {
                'level': '国家级',
                'type': '货币政策',
                'impact_level': '重大',
                'duration': '中期',
                'beneficiaries': ['全市场'],
                'logic': '降低融资成本，刺激投资和消费',
                'historical': '降息周期通常伴随股市上涨',
                'phase': '成熟期'
            },
            '注册制': {
                'level': '国家级',
                'type': '市场制度',
                'impact_level': '长期重大',
                'duration': '长期',
                'beneficiaries': ['券商', '优质上市公司'],
                'losers': ['壳资源', '劣质公司'],
                'logic': '市场化发行，优胜劣汰',
                'phase': '落地期'
            },
            '碳中和': {
                'level': '国家级',
                'type': '产业政策',
                'impact_level': '长期重大',
                'duration': '长期',
                'beneficiaries': ['新能源', '储能', '环保', '电网'],
                'logic': '能源结构转型，2030碳达峰、2060碳中和目标',
                'phase': '执行期'
            },
            '国产替代': {
                'level': '国家级',
                'type': '产业政策',
                'impact_level': '长期',
                'duration': '长期',
                'beneficiaries': ['半导体', '操作系统', '工业软件'],
                'logic': '科技自立自强，应对外部限制',
                'phase': '加速期'
            }
        }

        # 模糊匹配
        for key, value in common_policies.items():
            if key in policy_name:
                return {
                    'policy_name': key,
                    **value
                }

        return {
            'policy_name': policy_name,
            'note': '未知政策，请查阅官方文件',
            'sources': [
                {'name': '中国政府网', 'url': 'https://www.gov.cn'},
                {'name': '证监会', 'url': 'http://www.csrc.gov.cn'}
            ]
        }

    def search_stock(self, keyword: str) -> List[Dict]:
        """
        搜索股票

        Args:
            keyword: 搜索关键词（代码或名称）

        Returns:
            匹配的股票列表
        """
        # 东方财富搜索API
        url = 'http://searchapi.eastmoney.com/api/suggest/get'
        params = {
            'input': keyword,
            'type': '14',
            'token': 'D43BF722C82933F4C7E69EBB24E691B0'
        }

        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            data = response.json()

            results = []
            # 解析返回的JSON结构: {"QuotationCodeTable":{"Data":[...]}}
            if isinstance(data, dict):
                table = data.get('QuotationCodeTable', {})
                items = table.get('Data', [])
                for item in items:
                    results.append({
                        'code': item.get('Code'),
                        'name': item.get('Name'),
                        'pinyin': item.get('PinYin'),
                        'market': item.get('MktNum'),
                        'type': item.get('SecurityTypeName')
                    })
            return results
        except Exception as e:
            return [{'error': str(e)}]


def format_analysis_result(analysis: Dict) -> str:
    """格式化分析结果输出"""
    output = []
    output.append("=" * 60)
    output.append(f"股票分析报告 - {analysis.get('stock_code', 'N/A')}")
    output.append(f"时间: {analysis.get('timestamp', 'N/A')}")
    output.append("=" * 60)

    # 实时行情
    realtime = analysis.get('realtime', {})
    if 'error' not in realtime:
        output.append("\n【实时行情】")
        output.append(f"  名称: {realtime.get('name', 'N/A')}")
        output.append(f"  当前价: {realtime.get('price', 0):.2f}")
        output.append(f"  涨跌: {realtime.get('change', 0):.2f} ({realtime.get('change_pct', 0):.2f}%)")
        output.append(f"  今开: {realtime.get('open', 0):.2f}")
        output.append(f"  最高: {realtime.get('high', 0):.2f}")
        output.append(f"  最低: {realtime.get('low', 0):.2f}")
        output.append(f"  成交量: {realtime.get('volume', 0):.0f}手")
        output.append(f"  成交额: {realtime.get('amount', 0):.0f}元")
        output.append(f"  换手率: {realtime.get('turnover', 0):.2f}%")
        output.append(f"  市盈率: {realtime.get('pe', 0):.2f}")

    # 分析结果
    analysis_result = analysis.get('analysis', {})
    if analysis_result.get('trend'):
        output.append(f"\n【趋势判断】")
        output.append(f"  {analysis_result['trend']}")

    # 相关新闻
    news = analysis.get('news', [])
    if news and not any('error' in n for n in news):
        output.append(f"\n【相关新闻】(最新{len(news)}条)")
        for i, item in enumerate(news[:5], 1):
            output.append(f"  {i}. {item.get('title', 'N/A')}")
            output.append(f"     时间: {item.get('date', 'N/A')}")

    output.append("\n" + "=" * 60)
    output.append("⚠️  风险提示: 以上分析仅供参考，不构成投资建议")
    output.append("=" * 60)

    return "\n".join(output)


# CLI命令行接口
def main():
    """命令行主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='A股数据获取工具')
    parser.add_argument('action', choices=['quote', 'analyze', 'news', 'hot', 'search', 'policy', 'policy-impact', 'yearly-policies'],
                        help='操作类型')
    parser.add_argument('code', nargs='?', help='股票代码或政策名称')
    parser.add_argument('--year', type=int, default=None, help='指定年份')
    parser.add_argument('--limit', type=int, default=10, help='返回数量限制')

    args = parser.parse_args()
    fetcher = AStockDataFetcher()

    if args.action == 'quote':
        if not args.code:
            print("请输入股票代码")
            return
        result = fetcher.get_realtime_quote(args.code)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.action == 'analyze':
        if not args.code:
            print("请输入股票代码")
            return
        analysis = fetcher.analyze_stock(args.code)
        print(format_analysis_result(analysis))

    elif args.action == 'news':
        if args.code:
            news = fetcher.get_stock_news(args.code, args.limit)
        else:
            news = fetcher.get_market_news(limit=args.limit)
        print(json.dumps(news, ensure_ascii=False, indent=2))

    elif args.action == 'hot':
        hot = fetcher.get_hot_stocks()
        print("热门股票:")
        for i, stock in enumerate(hot[:20], 1):
            print(f"{i:2d}. {stock.get('code')} {stock.get('name')} "
                  f"价格:{stock.get('price'):.2f} "
                  f"涨跌:{stock.get('change_pct', 0):.2f}%")

    elif args.action == 'search':
        if not args.code:
            print("请输入搜索关键词")
            return
        results = fetcher.search_stock(args.code)
        for r in results[:10]:
            print(f"{r.get('code')} {r.get('name')}")

    elif args.action == 'policy':
        """获取最新政策新闻"""
        news = fetcher.get_policy_news(limit=args.limit)
        print("最新政策新闻:")
        for i, item in enumerate(news, 1):
            if 'error' in item:
                print(f"{i}. {item.get('error', 'Error')}")
            elif 'source' in item:
                print(f"{i}. 【{item.get('source')}】{item.get('note', '')}")
                print(f"   {item.get('url', '')}")
            else:
                print(f"{i}. {item.get('title', 'N/A')}")
                print(f"   时间: {item.get('time', 'N/A')}")

    elif args.action == 'policy-impact':
        """分析政策影响"""
        if not args.code:
            print("请输入政策名称（如：降准、降息、碳中和、国产替代等）")
            return
        impact = fetcher.analyze_policy_impact(args.code)
        print(json.dumps(impact, ensure_ascii=False, indent=2))

    elif args.action == 'yearly-policies':
        """获取年度重要政策"""
        year = args.year if args.year else datetime.now().year
        policies = fetcher.get_yearly_policies(year)

        if 'error' in policies:
            print(policies['error'])
            return

        print(f"\n{'='*60}")
        print(f"【{policies['year']}年A股重要政策汇总】")
        print(f"{'='*60}")
        print(f"\n年度主题: {policies['theme']}\n")

        print("-" * 60)
        print("【核心政策】")
        print("-" * 60)
        for i, p in enumerate(policies.get('key_policies', []), 1):
            print(f"\n{i}. {p['name']}")
            print(f"   类型: {p['type']} | 级别: {p['level']} | 状态: {p['status']}")
            print(f"   受益板块: {', '.join(p['beneficiaries'])}")
            if 'key_stocks' in p:
                print(f"   关键标的: {', '.join(p['key_stocks'])}")
            print(f"   政策描述: {p['description']}")

        print(f"\n{'-' * 60}")
        print("【政策日历】")
        print("-" * 60)
        for event in policies.get('policy_calendar', []):
            print(f"  {event['month']}: {event['event']} - 关注: {event['focus']}")

        print(f"\n{'='*60}")
        print(f"⚠️  政策解读仅供参考，请关注官方发布渠道")
        print(f"{'='*60}\n")


if __name__ == '__main__':
    main()
