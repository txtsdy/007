"""
工具函数模块
优化版本：增强安全性、性能和错误处理
"""

import hashlib
import json
import os
import logging
import secrets
from datetime import datetime, date, timedelta
from typing import Optional, Dict, Any, List
from urllib.parse import urlparse

import requests
from flask import request, session
from werkzeug.utils import secure_filename

from models import db, Visitor, SiteStat
import config

# 配置日志
logger = logging.getLogger(__name__)

def hash_password(password: str, salt: Optional[str] = None) -> str:
    """
    安全的密码加密函数
    
    Args:
        password: 原始密码
        salt: 可选的盐值，如果为None则自动生成
        
    Returns:
        加密后的密码哈希值（格式：salt:hash）
    """
    if salt is None:
        salt = secrets.token_hex(16)  # 生成32字符的随机盐
    
    # 使用更安全的哈希算法和迭代次数
    iterations = 100000
    dk = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        iterations
    )
    
    return f"{salt}:{dk.hex()}"

def check_password(password: str, hashed: str) -> bool:
    """
    验证密码是否正确
    
    Args:
        password: 待验证的密码
        hashed: 存储的哈希值（格式：salt:hash）
        
    Returns:
        密码是否正确
    """
    try:
        if ':' not in hashed:
            # 兼容旧版本的简单哈希
            return hash_password(password, 'legacy') == hashed
        
        salt, stored_hash = hashed.split(':', 1)
        new_hash = hash_password(password, salt)
        _, computed_hash = new_hash.split(':', 1)
        
        # 使用恒定时间比较防止时序攻击
        return secrets.compare_digest(stored_hash, computed_hash)
    
    except (ValueError, AttributeError) as e:
        logger.warning(f"密码验证错误: {e}")
        return False

def allowed_file(filename: str) -> bool:
    """
    检查文件类型是否允许上传
    
    Args:
        filename: 文件名
        
    Returns:
        是否允许上传
    """
    if not filename or '.' not in filename:
        return False
    
    extension = filename.rsplit('.', 1)[1].lower()
    return extension in config.Config.ALLOWED_EXTENSIONS

def save_uploaded_file(file) -> Optional[str]:
    """
    安全地保存上传的文件
    
    Args:
        file: 上传的文件对象
        
    Returns:
        文件访问路径或None（如果保存失败）
    """
    try:
        if not file or not file.filename:
            logger.warning("上传文件为空")
            return None
        
        if not allowed_file(file.filename):
            logger.warning(f"不允许的文件类型: {file.filename}")
            return None
        
        # 安全文件名处理
        original_filename = secure_filename(file.filename)
        if not original_filename:
            logger.warning("文件名安全处理失败")
            return None
        
        # 生成唯一文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        random_suffix = secrets.token_hex(8)
        filename = f"{timestamp}_{random_suffix}_{original_filename}"
        
        # 确保上传目录存在且有正确权限
        upload_folder = config.Config.UPLOAD_FOLDER
        os.makedirs(upload_folder, exist_ok=True, mode=0o755)
        
        # 检查目录权限
        if not os.access(upload_folder, os.W_OK):
            logger.error(f"上传目录不可写: {upload_folder}")
            return None
        
        file_path = os.path.join(upload_folder, filename)
        
        # 保存文件
        file.save(file_path)
        
        # 设置文件权限
        os.chmod(file_path, 0o644)
        
        logger.info(f"文件上传成功: {filename}")
        return f'/static/uploads/{filename}'
        
    except Exception as e:
        logger.error(f"文件上传失败: {e}")
        return None

def get_client_ip():
    """获取客户端真实IP"""
    if request.headers.get('X-Forwarded-For'):
        ip = request.headers.get('X-Forwarded-For').split(',')[0]
    elif request.headers.get('X-Real-IP'):
        ip = request.headers.get('X-Real-IP')
    else:
        ip = request.remote_addr
    return ip

def get_ip_location(ip_address):
    """获取IP地理位置信息"""
    try:
        # 使用免费IP API服务
        if ip_address == '127.0.0.1':
            return {
                'country': '本地',
                'region': '本地',
                'city': '本地',
                'lat': None,
                'lon': None
            }
        
        response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data['status'] == 'success':
                return {
                    'country': data.get('country', ''),
                    'region': data.get('regionName', ''),
                    'city': data.get('city', ''),
                    'lat': data.get('lat'),
                    'lon': data.get('lon')
                }
    except Exception as e:
        print(f"IP地理位置查询失败: {e}")
    
    return {
        'country': '未知',
        'region': '未知',
        'city': '未知',
        'lat': None,
        'lon': None
    }

def record_visit():
    """记录访问信息"""
    ip_address = get_client_ip()
    
    # 检查是否是新会话
    if 'session_id' not in session:
        session['session_id'] = hashlib.md5(f"{ip_address}{datetime.now()}".encode()).hexdigest()[:16]
    
    # 获取地理位置信息
    location = get_ip_location(ip_address)
    
    # 创建访问记录
    visitor = Visitor(
        ip_address=ip_address,
        user_agent=request.headers.get('User-Agent', ''),
        referrer=request.headers.get('Referer', ''),
        country=location['country'],
        region=location['region'],
        city=location['city'],
        latitude=location['lat'],
        longitude=location['lon'],
        page_visited=request.path,
        session_id=session['session_id']
    )
    
    db.session.add(visitor)
    
    # 更新站点统计
    today = date.today()
    stat = SiteStat.query.filter_by(date=today).first()
    
    if not stat:
        stat = SiteStat(date=today)
        db.session.add(stat)
    
    # 计算唯一访客数
    unique_visitors_today = Visitor.query.filter(
        db.func.date(Visitor.visit_time) == today
    ).distinct(Visitor.ip_address).count()
    
    stat.total_visits += 1
    stat.unique_visitors = unique_visitors_today
    stat.page_views += 1
    
    db.session.commit()

def get_site_stats():
    """获取站点统计信息"""
    today = date.today()
    
    # 今日统计 - 如果没有数据则创建默认值
    today_stat = SiteStat.query.filter_by(date=today).first()
    if not today_stat:
        today_stat = SiteStat(date=today, total_visits=0, unique_visitors=0, page_views=0)
    
    # 总统计 - 确保有默认值
    total_visits = Visitor.query.count() or 0
    total_unique_visitors = Visitor.query.distinct(Visitor.ip_address).count() or 0
    total_blogs = Blog.query.count() or 0
    total_products = Product.query.count() or 0
    total_messages = Message.query.count() or 0
    
    # 最近7天统计 - 确保每天都有数据
    seven_days_ago = today - timedelta(days=6)  # 包含今天在内的7天
    recent_stats = []
    
    # 生成最近7天的日期列表
    date_range = [today - timedelta(days=i) for i in range(6, -1, -1)]
    
    # 为每一天创建统计记录
    for stat_date in date_range:
        stat = SiteStat.query.filter_by(date=stat_date).first()
        if not stat:
            # 如果没有数据，创建默认统计记录
            stat = SiteStat(date=stat_date, total_visits=0, unique_visitors=0, page_views=0)
        recent_stats.append(stat)
    
    # 热门页面
    popular_pages = db.session.query(
        Visitor.page_visited,
        db.func.count(Visitor.id).label('visit_count')
    ).group_by(Visitor.page_visited).order_by(db.desc('visit_count')).limit(10).all()
    
    # 访客地域分布
    visitor_distribution = db.session.query(
        Visitor.country,
        Visitor.region,
        db.func.count(Visitor.id).label('visitor_count')
    ).group_by(Visitor.country, Visitor.region).order_by(db.desc('visitor_count')).limit(20).all()
    
    # 图表数据 - 访问趋势
    chart_data = {
        'dates': [stat.date.strftime('%m-%d') for stat in recent_stats],
        'visits': [stat.total_visits for stat in recent_stats],
        'unique_visitors': [stat.unique_visitors for stat in recent_stats]
    }
    
    # 访客来源分布
    visitor_sources = db.session.query(
        Visitor.referrer,
        db.func.count(Visitor.id).label('count')
    ).group_by(Visitor.referrer).order_by(db.desc('count')).limit(10).all()
    
    return {
        'today': today_stat,
        'today_visits': today_stat.total_visits,
        'today_unique_visitors': today_stat.unique_visitors,
        'total_visits': total_visits,
        'total_unique_visitors': total_unique_visitors,
        'blog_count': total_blogs,
        'product_count': total_products,
        'message_count': total_messages,
        'recent_stats': recent_stats,
        'popular_pages': popular_pages,
        'visitor_distribution': visitor_distribution,
        'chart_data': chart_data,
        'visitor_sources': visitor_sources
    }

def format_file_size(size_bytes):
    """格式化文件大小"""
    if size_bytes == 0:
        return "0B"
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    return f"{size_bytes:.1f}{size_names[i]}"

def validate_email(email):
    """简单邮箱验证"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None