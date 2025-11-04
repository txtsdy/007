"""
Flask 应用主文件
优化版本：增强代码结构、错误处理和安全性能
"""

import os
import json
import logging
from datetime import datetime, date, timedelta
from typing import Optional, Dict, Any

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf.csrf import CSRFProtect

from config import config
from models import db, User, Blog, Product, Message, Visitor, SiteStat
from utils import hash_password, check_password, record_visit, get_site_stats, save_uploaded_file
from forms import LoginForm, BlogForm, ProductForm, MessageForm

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app(config_name: str = 'development') -> Flask:
    """应用工厂函数，创建并配置Flask应用"""
    app = Flask(__name__)
    
    # 配置应用
    app.config.from_object(config[config_name])
    app.config['SERVER_NAME'] = 'localhost:1666'
    
    # 安全配置
    app.config['SESSION_COOKIE_SECURE'] = True
    app.config['REMEMBER_COOKIE_SECURE'] = True
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['REMEMBER_COOKIE_HTTPONLY'] = True
    
    # 初始化扩展
    csrf = CSRFProtect(app)
    db.init_app(app)
    
    # 登录管理
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = '请先登录'
    
    return app

# 创建应用实例
app = create_app()

@login_manager.user_loader
def load_user(user_id: str) -> Optional[User]:
    """加载用户，增加错误处理"""
    try:
        return User.query.get(int(user_id))
    except (ValueError, TypeError):
        logger.warning(f"无效的用户ID: {user_id}")
        return None

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """后台仪表板路由"""
    return render_template('admin/dashboard.html')

@app.route('/admin/users')
@login_required
def admin_users():
    """用户管理路由"""
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/blogs')
@login_required
def admin_blogs():
    """博客管理路由"""
    blogs = Blog.query.all()
    return render_template('admin/blogs.html', blogs=blogs)

@app.route('/admin/products')
@login_required
def admin_products():
    """产品管理路由"""
    products = Product.query.all()
    return render_template('admin/products.html', products=products)

@app.route('/admin/messages')
@login_required
def admin_messages():
    """留言管理路由"""
    messages = Message.query.all()
    return render_template('admin/messages.html', messages=messages)

@app.route('/auth/logout')
@login_required
def auth_logout():
    """用户登出路由"""
    logout_user()
    flash('您已成功登出', 'success')
    return redirect(url_for('home'))

def init_database() -> None:
    """初始化数据库和默认数据"""
    try:
        with app.app_context():
            # 创建数据库表
            db.create_all()
            
            # 创建默认管理员账户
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
            
            # 创建客服账户
            service = User.query.filter_by(username='service').first()
            if not service:
                service = User(
                    username='service',
                    email='service@example.com',
                    password_hash=hash_password('service123'),
                    role='customer_service'
                )
                db.session.add(service)
                logger.info("创建客服账户")
            
            db.session.commit()
            logger.info("数据库初始化完成")
            
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise

# 初始化数据库
init_database()
        )
        db.session.add(service)
        db.session.commit()

# 全局上下文处理器
@app.context_processor
def inject_user():
    return dict(current_user=current_user)

# 记录访问信息
@app.before_request
def before_request():
    if request.endpoint and request.endpoint != 'static':
        record_visit()

# 静态资源路由
@app.route('/static/<path:filename>')
def static_files(filename):
    """静态资源路由，仅允许支持的文件类型"""
    allowed_extensions = {'xml', 'yaml', 'json', 'js', 'css', 'html', 'htm', 'jpg', 'jpeg', 'png', 'gif', 'svg', 'ico', 'bmp', 'ttf', 'otf', 'woff', 'woff2'}
    file_ext = filename.split('.')[-1].lower()
    if file_ext not in allowed_extensions:
        abort(403)  # 禁止访问
    return app.send_static_file(filename)

# 前端页面路由
@app.route('/')
def home():
    # 获取最新博客和产品
    latest_blogs = Blog.query.filter_by(is_published=True).order_by(Blog.created_at.desc()).limit(3).all()
    featured_products = Product.query.filter_by(is_available=True).order_by(Product.created_at.desc()).limit(6).all()
    
    return render_template('index.html', 
                         latest_blogs=latest_blogs, 
                         featured_products=featured_products)

@app.route('/blog')
def blog_list():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    blogs = Blog.query.filter_by(is_published=True).order_by(Blog.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False)
    
    return render_template('blog.html', blogs=blogs)

@app.route('/blog/<int:blog_id>')
def blog_detail(blog_id):
    blog = Blog.query.get_or_404(blog_id)
    if blog.is_published or (current_user.is_authenticated and current_user.role == 'admin'):
        blog.view_count += 1
        
        # 获取相邻博客
        prev_blog = Blog.query.filter(
            Blog.id < blog_id, 
            Blog.is_published == True
        ).order_by(Blog.id.desc()).first()
        
        next_blog = Blog.query.filter(
            Blog.id > blog_id, 
            Blog.is_published == True
        ).order_by(Blog.id.asc()).first()
        
        db.session.commit()
        return render_template('blog_detail.html', blog=blog, prev_blog=prev_blog, next_blog=next_blog)
    else:
        flash('博客不存在或未发布', 'error')
        return redirect(url_for('blog_list'))

@app.route('/products')
def products():
    category = request.args.get('category', '')
    
    query = Product.query.filter_by(is_available=True)
    if category:
        query = query.filter_by(category=category)
    
    products = query.order_by(Product.created_at.desc()).all()
    categories = db.session.query(Product.category).distinct().all()
    
    return render_template('products.html', products=products, categories=categories, selected_category=category)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = MessageForm()
    if form.validate_on_submit():
        message = Message(
            name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            subject=form.subject.data,
            content=form.content.data,
            ip_address=request.remote_addr
        )
        db.session.add(message)
        db.session.commit()
        flash('留言已提交，我们会尽快回复您！', 'success')
        return redirect(url_for('contact'))
    
    return render_template('contact.html', form=form)

# 认证路由
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin_dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password(form.password.data, user.password_hash):
            login_user(user, remember=form.remember.data)
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('admin_dashboard'))
        else:
            flash('用户名或密码错误', 'error')
    
    return render_template('admin/login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('已成功退出登录', 'success')
    return redirect(url_for('home'))

# 管理员后台路由
@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('无权访问管理后台', 'error')
        return redirect(url_for('home'))
    
    stats = get_site_stats()
    
    return render_template('admin/dashboard.html', stats=stats)

@app.route('/admin/blogs')
@login_required
def admin_blogs():
    if current_user.role != 'admin':
        flash('无权访问', 'error')
        return redirect(url_for('home'))
    
    blogs = Blog.query.order_by(Blog.created_at.desc()).all()
    return render_template('admin/blogs.html', blogs=blogs)

@app.route('/admin/blogs/new', methods=['GET', 'POST'])
@login_required
def new_blog():
    if current_user.role != 'admin':
        flash('无权访问', 'error')
        return redirect(url_for('home'))
    
    form = BlogForm()
    if form.validate_on_submit():
        blog = Blog(
            title=form.title.data,
            content=form.content.data,
            summary=form.summary.data,
            category=form.category.data,
            tags=form.tags.data,
            is_published=form.is_published.data,
            author_id=current_user.id
        )
        
        # 处理封面图片
        if form.cover_image.data:
            image_path = save_uploaded_file(form.cover_image.data)
            if image_path:
                blog.cover_image = image_path
        
        db.session.add(blog)
        db.session.commit()
        flash('博客创建成功', 'success')
        return redirect(url_for('admin_blogs'))
    
    return render_template('admin/blog_form.html', form=form, title='新建博客')

@app.route('/admin/products')
@login_required
def admin_products():
    if current_user.role != 'admin':
        flash('无权访问', 'error')
        return redirect(url_for('home'))
    
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('admin/products.html', products=products)

@app.route('/admin/products/new', methods=['GET', 'POST'])
@login_required
def new_product():
    if current_user.role != 'admin':
        flash('无权访问', 'error')
        return redirect(url_for('home'))
    
    form = ProductForm()
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            original_price=form.original_price.data,
            category=form.category.data,
            stock=form.stock.data,
            is_available=form.is_available.data,
            creator_id=current_user.id
        )
        
        # 处理产品图片
        image_paths = []
        for image_file in form.images.data:
            if image_file:
                path = save_uploaded_file(image_file)
                if path:
                    image_paths.append(path)
        
        if image_paths:
            product.images = json.dumps(image_paths)
        
        db.session.add(product)
        db.session.commit()
        flash('产品创建成功', 'success')
        return redirect(url_for('admin_products'))
    
    return render_template('admin/product_form.html', form=form, title='新建产品')

@app.route('/admin/messages')
@login_required
def admin_messages():
    if current_user.role != 'admin':
        flash('无权访问', 'error')
        return redirect(url_for('home'))
    
    messages = Message.query.order_by(Message.created_at.desc()).all()
    return render_template('admin/messages.html', messages=messages)

# API路由

@app.route('/api/stats')
@login_required
def api_stats():
    if current_user.role != 'admin':
        return jsonify({'error': '无权访问'}), 403
    
    stats = get_site_stats()
    return jsonify(stats)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=1666)