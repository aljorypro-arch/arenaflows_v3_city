import os
import re
from datetime import datetime

def run_forensic(context: dict) -> dict:
    """
    🛡️ 分析日志以确定流动性延迟及其对闪回交易的影响。
    
    参数:
        context (dict): 包含项目根目录的上下文字典。

    返回:
        dict: 包含分析结果的字典，键为时间戳，值为影响程度。
    """
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    log_path = os.path.join(project_root, "logs", "reign_v4_live_flashback.log")
    
    # 正则表达式模式以匹配延迟信息
    delay_pattern = re.compile(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) \| ReignV4\.LiveFlashback \| WARNING \| Delayed liquidity update for symbol (\w+), time difference: (\d+) ms")
    
    # 读取日志文件
    with open(log_path, 'r', encoding='utf-8') as file:
        log_content = file.read()
    
    # 解析延迟信息
    delays = delay_pattern.findall(log_content)
    
    # 构建结果字典
    result = {}
    for timestamp, symbol, delay_ms in delays:
        dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S,%f")
        result[dt] = {"symbol": symbol, "delay_ms": int(delay_ms), "impact": f"影响未知 - 需要更多数据"}
    
    return result