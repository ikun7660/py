from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.login, name='login'),  # 默认路由指向登录页面
    path('login/', views.login, name='login'),  # 登录
    path('register/', views.register, name='register'),  # 注册
    path('logout/', views.logOut, name='logout'),  # 登出
    path('home/', views.home, name='home'),  # 首页
    path('changeSelfInfo/', views.changeSelfInfo, name='changeSelfInfo'),  # 修改个人信息
    path('changePassword/', views.changePassword, name='changePassword'),  # 修改密码
    path('tableData/', views.tableData, name='tableData'),  # 数据表格
    path('addComments/<int:id>/', views.addComments, name='addComments'),  # 添加评论
    path('recommendation/', views.recommendation, name='recommendation'),  # 推荐系统
    path('cityChar/', views.cityChar, name='cityChar'),  # 城市统计
    path('rateChar/', views.rateChar, name='rateChar'),  # 评分统计
    path('priceChar/', views.priceChar, name='priceChar'),  # 价格统计
    path('commentsChar/', views.commentsChar, name='commentsChar'),  # 评论统计
    path('detailIntroCloud/', views.detailIntroCloud, name='detailIntroCloud'),  # 详情介绍词云
    path('commentContentCloud/', views.commentContentCloud, name='commentContentCloud'),  # 评论内容词云
    
    # 管理员相关路由
    path('admin_login/', views.admin_login, name='admin_login'),  # 管理员登录
    path('admin_logout/', views.admin_logout, name='admin_logout'),  # 管理员登出
    path('admin_home/', views.admin_home, name='admin_home'),  # 管理员首页
]

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# 配置404页面
handler404 = 'app.views.custom_404_view'