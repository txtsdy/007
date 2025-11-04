#!/usr/bin/env python3
"""
网站后端启动脚本
优化版本：增强启动流程、错误处理和部署配置
"""

import os
import sys
import logging
import argparse
from typing import Optional

from app import app, db
from models import User
from utils import hash_password

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_default_admin() -> None:
    """创建默认管理员账户，增强安全性和错误处理"""
    try:
        with app.app_context():
            # 检查是否已存在管理员
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                admin = User(
                    username='admin',
                    email='admin@example.com',
                    password_hash=hash_password('admin123'),
                    role='admin'
                )
                db.session.add(admin)
                logger.info("创建默认管理员账户")
            
            # 删除客服账户创建
            
            db.session.commit()
            logger.info("默认账户创建完成")
            
    except Exception as e:
        logger.error(f"创建默认账户失败: {e}")
        raise

def init_database() -> None:
    """初始化数据库，增强错误处理和日志记录"""
    try:
        with app.app_context():
            db.create_all()
            logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise

def main() -> None:
    """主函数 - 增强启动流程和错误处理"""
    
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='网站后端管理系统')
    parser.add_argument('--host', default='0.0.0.0', help='服务器主机地址')
    parser.add_argument('--port', type=int, default=5000, help='服务器端口')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    parser.add_argument('--config', default='development', help='配置环境')
    args = parser.parse_args()
    
    # 应用配置
    global app
    app = create_app(args.config)
    
    # 启动信息
    logger.info("🚀 启动网站后端系统")
    logger.info("=" * 50)
    
    # 检查环境
    if not os.path.exists('static/uploads'):
        os.makedirs('static/uploads', mode=0o755)
        logger.info("✅ 创建上传目录")
    
    # 初始化数据库
    try:
        init_database()
        create_default_admin()
    except Exception as e:
        logger.error(f"❌ 数据库初始化失败: {e}")
        sys.exit(1)
    
    # 显示启动信息
    logger.info("=" * 50)
    logger.info("🌐 网站信息:")
    logger.info(f"   前端地址: http://{args.host}:{args.port}")
    logger.info(f"   后台地址: http://{args.host}:{args.port}/admin")
    logger.info(f"   登录地址: http://{args.host}:{args.port}/login")
    logger.info("=" * 50)
    logger.info("📋 功能特性:")
    logger.info("   ✅ 多管理员账户系统")
    logger.info("   ✅ 访客留言管理")
    logger.info("   ✅ 博客发布管理")
    logger.info("   ✅ 产品图集管理")
    logger.info("   ✅ 访客留言收集")
    logger.info("   ✅ IP访问统计")
    logger.info("   ✅ 地域分布分析")
    logger.info("=" * 50)
    
    # 启动应用
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 服务已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")

if __name__ == '__main__':
    main()