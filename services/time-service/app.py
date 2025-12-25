"""
时间信息服务 (Time Service)
API: GET /time
"""

import logging
from datetime import datetime
from flask import Flask, request, jsonify
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time
import pytz

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('time-service')

app = Flask(__name__)

# Prometheus 指标
REQUEST_COUNT = Counter(
    'time_service_requests_total',
    'Total number of requests to time service',
    ['method', 'endpoint', 'status']
)
REQUEST_LATENCY = Histogram(
    'time_service_request_latency_seconds',
    'Request latency in seconds',
    ['method', 'endpoint']
)
TIME_QUERY_COUNT = Counter(
    'time_service_query_total',
    'Total number of time queries',
    ['timezone']
)


@app.before_request
def before_request():
    """记录请求开始时间"""
    request.start_time = time.time()


@app.after_request
def after_request(response):
    """记录请求指标"""
    latency = time.time() - getattr(request, 'start_time', time.time())
    REQUEST_LATENCY.labels(
        method=request.method,
        endpoint=request.path
    ).observe(latency)
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.path,
        status=response.status_code
    ).inc()
    return response


@app.route('/time', methods=['GET'])
def get_time():
    """
    获取当前时间接口
    
    Parameters:
        timezone (str, optional): 时区，默认为 Asia/Shanghai
    
    Returns:
        JSON: 包含状态、当前时间和时区的响应
    """
    timezone_str = request.args.get('timezone', 'Asia/Shanghai').strip()
    
    try:
        tz = pytz.timezone(timezone_str)
    except pytz.exceptions.UnknownTimeZoneError:
        logger.warning(f'Invalid timezone requested: {timezone_str}')
        return jsonify({
            'status': 'error',
            'message': f'Unknown timezone: {timezone_str}',
            'available_timezones_example': ['Asia/Shanghai', 'UTC', 'America/New_York', 'Europe/London']
        }), 400
    
    current_time = datetime.now(tz)
    formatted_time = current_time.strftime('%Y-%m-%d %H:%M:%S')
    
    # 记录访问日志
    logger.info(f'Time query for timezone: {timezone_str} from {request.remote_addr}')
    TIME_QUERY_COUNT.labels(timezone=timezone_str).inc()
    
    return jsonify({
        'status': 'success',
        'current_time': formatted_time,
        'timezone': timezone_str
    })


@app.route('/health', methods=['GET'])
def health():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'service': 'time-service',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/metrics', methods=['GET'])
def metrics():
    """Prometheus 指标端点"""
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}


@app.route('/', methods=['GET'])
def index():
    """服务首页"""
    return jsonify({
        'service': 'time-service',
        'version': '1.0.0',
        'endpoints': {
            '/time': 'GET - Get current time (params: timezone)',
            '/health': 'GET - Health check',
            '/metrics': 'GET - Prometheus metrics'
        }
    })


@app.errorhandler(404)
def not_found(error):
    """404 错误处理"""
    return jsonify({
        'status': 'error',
        'message': 'Endpoint not found',
        'timestamp': datetime.now().isoformat()
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """500 错误处理"""
    logger.error(f'Internal server error: {error}')
    return jsonify({
        'status': 'error',
        'message': 'Internal server error',
        'timestamp': datetime.now().isoformat()
    }), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=False)
