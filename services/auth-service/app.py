"""
用户认证服务 (Auth Service)
API: GET /login?name=<用户名>
"""

import logging
from datetime import datetime
from flask import Flask, request, jsonify
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('auth-service')

app = Flask(__name__)

# Prometheus 指标
REQUEST_COUNT = Counter(
    'auth_service_requests_total',
    'Total number of requests to auth service',
    ['method', 'endpoint', 'status']
)
REQUEST_LATENCY = Histogram(
    'auth_service_request_latency_seconds',
    'Request latency in seconds',
    ['method', 'endpoint']
)
LOGIN_COUNT = Counter(
    'auth_service_login_total',
    'Total number of login requests',
    ['status']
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


@app.route('/login', methods=['GET'])
def login():
    """
    用户登录接口
    
    Parameters:
        name (str): 用户名，通过查询参数传递
    
    Returns:
        JSON: 包含状态、消息和时间戳的响应
    """
    name = request.args.get('name', '').strip()
    
    if not name:
        logger.warning('Login attempt without username')
        LOGIN_COUNT.labels(status='failed').inc()
        return jsonify({
            'status': 'error',
            'message': 'Missing required parameter: name',
            'timestamp': datetime.now().isoformat()
        }), 400
    
    # 记录访问日志
    logger.info(f'User login: {name} from {request.remote_addr}')
    LOGIN_COUNT.labels(status='success').inc()
    
    return jsonify({
        'status': 'success',
        'message': f'Hello, {name}',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/health', methods=['GET'])
def health():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'service': 'auth-service',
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
        'service': 'auth-service',
        'version': '1.0.0',
        'endpoints': {
            '/login': 'GET - User login (params: name)',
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
    app.run(host='0.0.0.0', port=5001, debug=False)
