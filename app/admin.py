from django.contrib import admin

# Register your models here.
from django.contrib import admin
from app.models import User, TravelInfo

# 注册模型到管理后台
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """用户管理"""
    list_display = ('id', 'username', 'sex', 'address', 'createTime')  # 列表页显示的字段
    search_fields = ('username', 'address')  # 搜索字段
    list_filter = ('sex', 'createTime')  # 过滤器


@admin.register(TravelInfo)
class TravelInfoAdmin(admin.ModelAdmin):
    """旅游信息管理"""
    list_display = ('id', 'title', 'level', 'province', 'score', 'price')  # 列表页显示的字段
    search_fields = ('title', 'province', 'detailAddress')  # 搜索字段
    list_filter = ('level', 'province')  # 过滤器