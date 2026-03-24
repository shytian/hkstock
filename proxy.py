from flask import Flask, request, send_from_directory, Response
import requests

app = Flask(__name__)

@app.route('/')
def index():
    return send_from_directory('.', 'hkstock.html')

@app.route('/api/stock')
def get_stock():
    code = request.args.get('code', '')
    if not code:
        return Response('error: 请输入股票代码', status=400)
    
    url = f'https://web.sqt.gtimg.cn/q={code}'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=5)
        response.encoding = 'gbk'
        return response.text
    except Exception as e:
        return Response(f'error: {str(e)}', status=500)

if __name__ == '__main__':
    print("启动服务器: http://localhost:8080")
    app.run(port=8080, debug=True)
