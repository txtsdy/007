"""
数据模型定义
优化版本：增强类型安全、关系配置和性能
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from sqlalchemy import event
from sqlalchemy.orm import validates

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """用户模型，支持多种角色和权限管理"""
    __tablename__ = 'users'
    
    # 基础字段
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')  # admin, customer_service, user
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    last_login = db.Column(db.DateTime)
    
    # 关系配置 - 使用更高效的加载策略
    blogs = db.relationship('Blog', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    products = db.relationship('Product', backref='creator', lazy='dynamic', cascade='all, delete-orphan')
    
    # 验证器
    @validates('username')
    def validate_username(self, key: str, username: str) -> str:
        """验证用户名格式"""
        if len(username) < 3:
            raise ValueError('用户名至少需要3个字符')
        if not username.replace('_', '').replace('-', '').isalnum():
            raise ValueError('用户名只能包含字母、数字、下划线和连字符')
        return username
    
    @validates('email')
    def validate_email(self, key: str, email: str) -> str:
        """验证邮箱格式"""
        if '@' not in email:
            raise ValueError('邮箱格式不正确')
        return email.lower()
    
    @validates('role')
    def validate_role(self, key: str, role: str) -> str:
        """验证角色类型"""
        valid_roles = ['admin', 'user']
        if role not in valid_roles:
            raise ValueError(f'角色必须是以下之一: {valid_roles}')
        return role
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self) -> str:
        return f'<User {self.username}>'

class Blog(db.Model):
    __tablename__ = 'blogs'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    summary = db.Column(db.Text)
    cover_image = db.Column(db.String(255))
    category = db.Column(db.String(50), default='general')
    tags = db.Column(db.String(255))
    is_published = db.Column(db.Boolean, default=False)
    view_count = db.Column(db.Integer, default=0)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    original_price = db.Column(db.Float)
    category = db.Column(db.String(50), nullable=False)
    images = db.Column(db.Text)  # JSON格式存储图片路径列表
    stock = db.Column(db.Integer, default=0)
    is_available = db.Column(db.Boolean, default=True)
    view_count = db.Column(db.Integer, default=0)
    creator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20))
    subject = db.Column(db.String(200))
    content = db.Column(db.Text, nullable=False)
    ip_address = db.Column(db.String(45))
    status = db.Column(db.String(20), default='unread')  # unread, read, replied
    replied_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    reply_content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    replied_at = db.Column(db.DateTime)

class Visitor(db.Model):
    __tablename__ = 'visitors'
    id = db.Column(db.Integer, primary_key=True)
    ip_address = db.Column(db.String(45), nullable=False)
    user_agent = db.Column(db.Text)
    referrer = db.Column(db.String(255))
    country = db.Column(db.String(100))
    region = db.Column(db.String(100))
    city = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    page_visited = db.Column(db.String(255))
    visit_time = db.Column(db.DateTime, default=datetime.utcnow)
    session_id = db.Column(db.String(32))

# 删除在线客服相关模型

class SiteStat(db.Model):
    __tablename__ = 'site_stats'
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, unique=True)
    total_visits = db.Column(db.Integer, default=0)
    unique_visitors = db.Column(db.Integer, default=0)
    page_views = db.Column(db.Integer, default=0)
    new_users = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)