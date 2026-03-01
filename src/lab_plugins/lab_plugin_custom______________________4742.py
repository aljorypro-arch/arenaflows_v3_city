import os
import re
from datetime import datetime

def run_forensic(context: dict) -> dict:
    """
    🏛️ 分析日志文件以获取审判者的行为数据。
    
    参数:
        context (dict): 包含项目根目录的字典。

    返回:
        dict: 包含分析结果的字典，包括进入交易次数、坐席次数、首次交易详情、盈利交易数及风险比例等信息。
    """
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    log_path = os.path.join(project_root, "logs", "reign_v4_live_flashback.log")
    
    with open(log_path, 'r', encoding='utf-8') as file:
        logs = file.readlines()
    
    # 正则表达式模式
    enter_trade_pattern = re.compile(r'([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3}) \| Judge_Sovereign_V4_Supreme \| INFO \| \[Sovereign_V4_Supreme\] 🚀 دخل القاضي السيادي الأعلى في الصفقة')
    sit_in_trade_pattern = re.compile(r'([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3}) \| Judge_Sovereign_V4_Supreme \| INFO \| \[Sovereign_V4_Supreme\] 🚀 القاضي السيادي الأعلى جلس في الصفقة')
    first_trade_pattern = re.compile(r'([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3}) \| Judge_Sovereign_V4_Supreme \| INFO \| \[Sovereign_V4_Supreme\] 🚀 أول صفقة')
    win_trade_pattern = re.compile(r'([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3}) \| Judge_Sovereign_V4_Supreme \| INFO \| \[Sovereign_V4_Supreme\] 🚀 صفقة رابحة')
    stop_loss_pattern = re.compile(r'([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3}) \| Judge_Sovereign_V4_Supreme \| INFO \| \[Sovereign_V4_Supreme\] 🚀 عمره ضرب ستوب لوز')
    
    enter_trades = []
    sit_in_trades = []
    first_trade_time = None
    win_trades_count = 0
    stop_loss_count = 0
    
    for log in logs:
        if enter_trade_pattern.match(log):
            enter_trades.append(datetime.strptime(re.search(r'([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3})', log).group(1), '%Y-%m-%d %H:%M:%S,%f'))
        elif sit_in_trade_pattern.match(log):
            sit_in_trades.append(datetime.strptime(re.search(r'([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3})', log).group(1), '%Y-%m-%d %H:%M:%S,%f'))
        elif first_trade_pattern.match(log):
            first_trade_time = datetime.strptime(re.search(r'([0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2},[0-9]{3})', log).group(1), '%Y-%m-%d %H:%M:%S,%f')
        elif win_trade_pattern.match(log):
            win_trades_count += 1
        elif stop_loss_pattern.match(log):
            stop_loss_count += 1
    
    result = {
        "进入交易次数": len(enter_trades),
        "坐席次数": len(sit_in_trades),
        "首次交易时间": first_trade_time.strftime('%Y-%m-%d %H:%M:%S') if first_trade_time else None,
        "盈利交易数": win_trades_count,
        "风险比例": (stop_loss_count / max(len(enter_trades), 1)) * 100
    }
    
    return result