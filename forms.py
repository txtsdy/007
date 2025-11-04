"""
表单定义模块
优化版本：增强表单验证、用户体验和安全性
"""

from typing import List, Optional, Dict, Any
import re

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileSize
from wtforms import (
    StringField, PasswordField, TextAreaField, BooleanField, SelectField,
    FileField, MultipleFileField, DecimalField, IntegerField, SubmitField
)
from wtforms.validators import DataRequired, Email, Length, Optional, NumberRange, Regexp
from wtforms.widgets import TextArea

import config

class LoginForm(FlaskForm):
    """登录表单，增强安全性和用户体验"""
    
    username = StringField(
        '用户名',
        validators=[
            DataRequired(message='请输入用户名'),
            Length(min=3, max=80, message='用户名长度必须在3-80个字符之间'),
            Regexp(r'^[a-zA-Z0-9_-]+$', message='用户名只能包含字母、数字、下划线和连字符')
        ],
        render_kw={
            'placeholder': '请输入用户名',
            'autocomplete': 'username',
            'class': 'form-control'
        }
    )
    
    password = PasswordField(
        '密码',
        validators=[
            DataRequired(message='请输入密码'),
            Length(min=8, max=128, message='密码长度必须在8-128个字符之间')
        ],
        render_kw={
            'placeholder': '请输入密码',
            'autocomplete': 'current-password',
            'class': 'form-control'
        }
    )
    
    remember = BooleanField('记住我')
    submit = SubmitField('登录', render_kw={'class': 'btn btn-primary w-100'})
    
    def validate_password(self, field):
        """自定义密码验证"""
        password = field.data
        if len(password) < 8:
            raise ValueError('密码至少需要8个字符')
        if not any(char.isdigit() for char in password):
            raise ValueError('密码必须包含至少一个数字')
        if not any(char.isalpha() for char in password):
            raise ValueError('密码必须包含至少一个字母')

class BlogForm(FlaskForm):
    title = StringField('标题', validators=[DataRequired(), Length(max=200)])
    summary = TextAreaField('摘要', validators=[Optional(), Length(max=500)])
    content = TextAreaField('内容', validators=[DataRequired()], widget=TextArea())
    category = SelectField('分类', choices=[
        ('general', '通用'),
        ('news', '新闻'),
        ('tips', '技巧'),
        ('promotion', '促销'),
        ('other', '其他')
    ], default='general')
    tags = StringField('标签', validators=[Optional(), Length(max=255)])
    cover_image = FileField('封面图片', validators=[Optional()])
    is_published = BooleanField('立即发布', default=True)
    submit = SubmitField('保存博客')

class ProductForm(FlaskForm):
    name = StringField('产品名称', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('产品描述', validators=[Optional()])
    price = DecimalField('价格', validators=[DataRequired(), NumberRange(min=0)])
    original_price = DecimalField('原价', validators=[Optional(), NumberRange(min=0)])
    category = SelectField('分类', choices=[
        ('bicycle', '自行车'),
        ('electric', '电动车'),
        ('pet', '宠物用品'),
        ('accessory', '配件'),
        ('other', '其他')
    ], validators=[DataRequired()])
    stock = IntegerField('库存', validators=[DataRequired(), NumberRange(min=0)], default=0)
    images = MultipleFileField('产品图片', validators=[Optional()])
    is_available = BooleanField('上架销售', default=True)
    submit = SubmitField('保存产品')

class MessageForm(FlaskForm):
    name = StringField('姓名', validators=[DataRequired(), Length(max=100)])
    email = StringField('邮箱', validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField('电话', validators=[Optional(), Length(max=20)])
    subject = StringField('主题', validators=[Optional(), Length(max=200)])
    content = TextAreaField('留言内容', validators=[DataRequired()])
    submit = SubmitField('提交留言')

# 删除在线客服相关表单

class UserForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('邮箱', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('密码', validators=[Optional(), Length(min=6)])
    role = SelectField('角色', choices=[
        ('admin', '管理员'),
        ('user', '普通用户')
    ], validators=[DataRequired()])
    is_active = BooleanField('激活', default=True)
    submit = SubmitField('保存用户')

class ReplyForm(FlaskForm):
    reply_content = TextAreaField('回复内容', validators=[DataRequired()])
    submit = SubmitField('发送回复')