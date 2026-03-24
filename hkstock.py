import requests
import json

def get_stock_price_tencent(stock_codes):
    """
    腾讯行情接口查询股价（无注册、无限制）
    :param stock_codes: 股票代码列表，格式：
                        A股：sh600519（茅台）、sz000001（平安）
                        港股：hk0700（腾讯）
                        美股：usAAPL（苹果）
    :return: 字典，key=代码，value=最新价/涨跌/成交量等
    """
    # 拼接接口URL
    code_str = ",".join(stock_codes)
    url = f"https://web.sqt.gtimg.cn/q={code_str}"
    
    try:
        # 发送请求（添加超时和headers，避免被拦截）
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=5)
        response.encoding = "gbk"  # 腾讯接口返回gbk编码
        
        # 解析数据
        result = {}
        lines = response.text.split(";")
        for line in lines:
            if not line.strip():
                continue
            # 提取核心字段
            parts = line.split("=")
            if len(parts) < 2:
                continue
            code = parts[0].replace("v_", "").replace("\n", "").strip()  # 提取代码并去除空白字符
            data = parts[1].strip('"').split("~")
            if len(data) < 10:
                continue
            # 封装结果（名称、最新价、涨跌额、涨跌幅）
            try:
                # 腾讯行情接口数据格式分析：
                # 关键索引：
                # 1: 股票名称
                # 3: 最新价
                # 6: 成交量
                # 时间戳位置：倒数第3个字段（格式：YYYYMMDDHHMMSS）
                
                if len(data) >= 7:
                    stock_info = {
                        "name": data[1],
                        "price": float(data[3]),
                        "volume": int(data[6]) if data[6] else 0  # 成交量
                    }
                    
                    # 提取时间戳（统一在索引30位置）
                    # 不同市场的时间戳格式不同：
                    # A股：20260318143916（14位数字）
                    # 港股：2026/03/18 14:24:15（带斜杠）
                    # 美股：2026-03-17 16:00:03（带连字符）
                    if len(data) > 30:
                        time_val = data[30]
                        if time_val:
                            if "/" in time_val:
                                stock_info["time"] = time_val.replace("/", "-")
                            elif "-" in time_val and len(time_val) > 10:
                                stock_info["time"] = time_val
                            elif len(time_val) == 14 and time_val.isdigit():
                                stock_info["time"] = f"{time_val[:4]}-{time_val[4:6]}-{time_val[6:8]} {time_val[8:10]}:{time_val[10:12]}:{time_val[12:14]}"
                    
                    # 尝试获取涨跌额和涨跌幅
                    # 从后往前找，找到有效的涨跌额和涨跌幅
                    for i in range(len(data)-1, len(data)-10, -1):
                        if i >= 1 and data[i] and data[i-1]:
                            try:
                                # 检查是否是合理的涨跌幅值（通常在-100到100之间）
                                pct = float(data[i])
                                chg = float(data[i-1])
                                if abs(pct) < 100:
                                    stock_info["change"] = chg
                                    stock_info["change_pct"] = pct
                                    break
                            except ValueError:
                                continue
                    
                    result[code] = stock_info
            except (ValueError, IndexError):
                continue
        return result
    
    except Exception as e:
        print(f"查询失败：{e}")
        return {}

# ------------------- 测试调用 -------------------
if __name__ == "__main__":
    # 要查询的股票代码（支持批量）
    stocks = ["sh600519", "sz000001", "hk00700", "usAAPL"]
    # 高频查询示例（1秒/次，可循环）
    import time
    while True:
        prices = get_stock_price_tencent(stocks)
        print("实时股价：", prices)
        time.sleep(1)  # 控制频率，避免IP被封