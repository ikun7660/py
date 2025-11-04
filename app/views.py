import random

from django.shortcuts import render

# Create your views here.
from functools import wraps
from django.urls import reverse
from django.http import HttpRequest
from app.models import User, TravelInfo
from django.shortcuts import render, redirect
from app.recommendation import getUser_ratings, user_bases_collaborative_filtering
from utils import errorResponse, getEchartsData, getPublicData
import json
import datetime

from utils.getPublicData import getAllTravelInfoMapData


# 验证用户是否登录的装饰器
def login_required_custom(f):
    """
    验证用户是否登录的装饰器

    参数:
        f: 被装饰的函数

    返回值:
        装饰后的函数
    """
    @wraps(f)
    def decorated_function(request: HttpRequest, *args, **kwargs):
        # 判断session中是否存在'username'
        if 'username' not in request.session:
            # 如果用户未登录，则重定向到登录页面，并将原始URL作为`next`参数传递
            return redirect(f"{reverse('login')}?next={request.get_full_path()}")
        return f(request, *args, **kwargs)
    return decorated_function


# 验证管理员是否登录的装饰器
def admin_required_custom(f):
    """
    验证管理员是否登录的装饰器

    参数:
        f: 被装饰的函数

    返回值:
        装饰后的函数
    """
    @wraps(f)
    def decorated_function(request: HttpRequest, *args, **kwargs):
        # 判断session中是否存在'admin_username'
        if 'admin_username' not in request.session:
            # 如果管理员未登录，则重定向到管理员登录页面
            return redirect('/admin_login/')
        return f(request, *args, **kwargs)
    return decorated_function


def login(request):
    """
    用户登录视图

    参数:
        request: HTTP请求对象

    返回值:
        登录页面或重定向到首页
    """
    if request.method == 'GET':
        return render(request, 'login.html')
    else:
        username = request.POST.get('username')
        password = request.POST.get('password')
        try:
            User.objects.get(username=username, password=password)
            request.session['username'] = username
            return redirect('/home')
        except:
            return errorResponse.errorResponse(request, '账号或密码错误')


def admin_login(request):
    """
    管理员登录视图

    参数:
        request: HTTP请求对象

    返回值:
        管理员登录页面或重定向到管理首页
    """
    if request.method == 'GET':
        return render(request, 'admin_login.html')
    else:
        admin_username = request.POST.get('admin_username')
        admin_password = request.POST.get('admin_password')

        # 这里可以添加管理员认证逻辑
        # 简化示例，假设管理员用户名是 "admin"，密码是 "admin123"
        if admin_username == "admin" and admin_password == "admin123":
            request.session['admin_username'] = admin_username
            return redirect('/admin_home/')  # 重定向到管理员首页
        else:
            return render(request, 'admin_login.html', {'errorMsg': '管理员账号或密码错误'})
# # ✅ 第1处修改：新增导入
# from django.contrib.auth.models import User as AuthUser
# from django.contrib.auth.hashers import check_password
#
#
# def admin_login(request):
#     if request.method == 'GET':
#         return render(request, 'admin_login.html')
#     else:
#         admin_username = request.POST.get('admin_username')
#         admin_password = request.POST.get('admin_password')
#
#         try:
#             # ✅ 第2处修改：改为从数据库读取管理员账号
#             user = AuthUser.objects.get(username=admin_username, is_staff=True)
#
#             # ✅ 第3处修改：验证加密密码（Django自带）
#             if check_password(admin_password, user.password):
#                 request.session['admin_username'] = admin_username
#                 return redirect('/admin_home/')
#             else:
#                 return render(request, 'admin_login.html', {'errorMsg': '密码错误'})
#
#         # ✅ 第4处修改：管理员不存在时返回提示
#         except AuthUser.DoesNotExist:
#             return render(request, 'admin_login.html', {'errorMsg': '管理员不存在'})
#

def admin_logout(request):
    """
    管理员登出视图

    参数:
        request: HTTP请求对象

    返回值:
        重定向到管理员登录页面
    """
    if 'admin_username' in request.session:
        del request.session['admin_username']
    return redirect('/admin_login/')


@admin_required_custom
def admin_home(request):
    """
    管理员首页视图

    参数:
        request: HTTP请求对象

    返回值:
        管理员首页
    """
    admin_username = request.session.get('admin_username')
    
    # 获取统计数据
    travel_count = TravelInfo.objects.count()
    user_count = User.objects.count()
    
    return render(request, 'admin_home.html', {
        'admin_username': admin_username,
        'travel_count': travel_count,
        'user_count': user_count,
    })


def register(request):
    """
    用户注册视图

    参数:
        request: HTTP请求对象

    返回值:
        注册页面或重定向到登录页面
    """
    if request.method == 'GET':
        return render(request, 'register.html')
    else:
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirmPassword = request.POST.get('confirmPassword')
        try:
            User.objects.get(username=username)
        except:
            if not username or not password or not confirmPassword:
                return errorResponse.errorResponse(request, '不允许为空值')
            if password != confirmPassword:
                return errorResponse.errorResponse(request, '两次密码不一致')
            User.objects.create(username=username, password=password)
            return redirect('/login')

        return errorResponse.errorResponse(request, '该账号已存在')


def logOut(request):
    """
    用户登出视图

    参数:
        request: HTTP请求对象

    返回值:
        重定向到登录页面
    """
    request.session.clear()
    return redirect('/login')


@login_required_custom
def changeSelfInfo(request):
    """
    修改个人信息视图

    参数:
        request: HTTP请求对象

    返回值:
        个人信息修改页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)
    success_message = None

    if request.method == 'POST':
        # 获取表单数据
        sex = request.POST.get('sex', userInfo.sex)
        address = request.POST.get('address', userInfo.address)
        textarea = request.POST.get('textarea', userInfo.textarea)

        # 处理头像上传
        if 'avatar' in request.FILES:
            avatar = request.FILES['avatar']
            userInfo.avatar = avatar

        # 更新用户信息
        userInfo.sex = sex
        userInfo.address = address
        userInfo.textarea = textarea
        userInfo.save()

        # 添加成功提示
        success_message = "个人信息保存成功！"

    return render(request, 'changeSelfInfo.html', {
        'userInfo': userInfo,
        'success_message': success_message,
    })


@login_required_custom
def changePassword(request):
    """
    修改密码视图

    参数:
        request: HTTP请求对象

    返回值:
        密码修改页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    if request.method == 'POST':
        oldPassword = request.POST.get('oldPassword')
        newPassword = request.POST.get('newPassword')
        confirmPassword = request.POST.get('confirmPassword')

        # 验证旧密码
        if oldPassword != userInfo.password:
            return errorResponse.errorResponse(request, '旧密码错误')

        # 验证新密码
        if not newPassword or not confirmPassword:
            return errorResponse.errorResponse(request, '新密码不能为空')

        # 验证两次输入是否一致
        if newPassword != confirmPassword:
            return errorResponse.errorResponse(request, '两次密码不一致')

        # 更新密码
        userInfo.password = newPassword
        userInfo.save()

        return redirect('/login')

    return render(request, 'changePassword.html', {
        'userInfo': userInfo,
    })

@login_required_custom
def home(request):
    """
    首页视图

    参数:
        request: HTTP请求对象

    返回值:
        首页
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    # 获取景点数据统计
    travel_infos = TravelInfo.objects.all()

    # 5A级景区数量
    a5Len = travel_infos.filter(level='5A景区').count()

    # 评论最多的景点
    commentsLenTitle = list(travel_infos.order_by('-commentsLen')[:5].values('title', 'commentsLen'))

    # 按省份统计景点数量
    provinces = {}
    for info in travel_infos:
        province = info.province
        if province in provinces:
            provinces[province] += 1
        else:
            provinces[province] = 1
    provienceDicSort = sorted(provinces.items(), key=lambda x: x[1], reverse=True)[:10]

    # 评分最高的景点
    scoreTop10Data = list(travel_infos.order_by('-score')[:10].values('title', 'score'))

    # 销量最高的景点
    saleCountTop10 = list(travel_infos.order_by('-saleCount')[:10].values('title', 'saleCount'))

    # 地理数据
    geoData = []
    for info in travel_infos:
        geoData.append({
            'name': info.title,
            'value': info.star
        })

    # 用户创建时间数据
    users = User.objects.all()
    userBarCharData = {}
    for user in users:
        date_str = user.createTime.strftime('%Y-%m-%d')
        if date_str in userBarCharData:
            userBarCharData[date_str] += 1
        else:
            userBarCharData[date_str] = 1

    # 城市数据
    Xdata = []
    Ydata = []
    city_counts = {}
    for info in travel_infos:
        if info.province in city_counts:
            city_counts[info.province] += 1
        else:
            city_counts[info.province] = 1

    for city, count in sorted(city_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
        Xdata.append(city)
        Ydata.append(count)

    return render(request, 'home.html', {
        'userInfo': userInfo,
        'a5Len': a5Len,
        'commentsLenTitle': commentsLenTitle,
        'provienceDicSort': provienceDicSort,
        'scoreTop10Data': scoreTop10Data,
        'geoData': geoData,
        'userBarCharData': userBarCharData,
        'saleCountTop10': saleCountTop10,
        'Xdata': Xdata,
        'Ydata': Ydata
    })

@login_required_custom
def cityChar(request):
    """
    城市统计视图

    参数:
        request: HTTP请求对象

    返回值:
        城市统计页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    # 获取城市数据
    travel_infos = TravelInfo.objects.all()
    city_data = {}

    # 统计每个省份的景点数量
    for info in travel_infos:
        if info.province in city_data:
            city_data[info.province] += 1
        else:
            city_data[info.province] = 1

    # 按数量排序
    sorted_data = sorted(city_data.items(), key=lambda x: x[1], reverse=True)

    # 准备图表数据
    categories = []
    values = []
    for city, count in sorted_data:
        if city:  # 确保城市名不为空
            categories.append(city)
            values.append(count)

    return render(request, 'cityChar.html', {
        'userInfo': userInfo,
        'categories': categories,
        'values': values
    })


@login_required_custom
def rateChar(request):
    """
    评分统计视图

    参数:
        request: HTTP请求对象

    返回值:
        评分统计页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    # 获取评分数据
    travel_infos = TravelInfo.objects.all()

    # 评分区间
    rate_ranges = {
        '0-2分': 0,
        '2-4分': 0,
        '4-6分': 0,
        '6-8分': 0,
        '8-10分': 0
    }

    # 统计每个评分区间的景点数量
    for info in travel_infos:
        try:
            score = float(info.score)
            if 0 <= score < 2:
                rate_ranges['0-2分'] += 1
            elif 2 <= score < 4:
                rate_ranges['2-4分'] += 1
            elif 4 <= score < 6:
                rate_ranges['4-6分'] += 1
            elif 6 <= score < 8:
                rate_ranges['6-8分'] += 1
            elif 8 <= score <= 10:
                rate_ranges['8-10分'] += 1
        except:
            continue

    # 准备图表数据
    categories = list(rate_ranges.keys())
    values = list(rate_ranges.values())

    return render(request, 'rateChar.html', {
        'userInfo': userInfo,
        'categories': categories,
        'values': values
    })


@login_required_custom
def commentsChar(request):
    """
    评论图表视图

    参数:
        request: HTTP请求对象

    返回值:
        评论图表页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    # 获取评论时间分析数据
    xData, yData = getEchartsData.getCommentsCharDataOne()
    
    # 获取评论评分等级占比数据
    commentsScorePieData = getEchartsData.getCommentsCharDataTwo()
    
    # 获取评论个数分析数据
    x1Data, y1Data = getEchartsData.getCommentsCharDataThree()
    
    # 获取当前时间
    import datetime
    now = datetime.datetime.now()
    now_time = {
        'year': now.year,
        'mon': now.month,
        'day': now.day
    }
    
    return render(request, 'commentsChar.html', {
        'userInfo': userInfo,
        'nowTime': now_time,
        'echartsData': {
            'xData': xData,
            'yData': yData,
            'commentsScorePieData': commentsScorePieData,
            'x1Data': x1Data,
            'y1Data': y1Data
        }
    })


@login_required_custom
def priceChar(request):
    """
    价格图表视图

    参数:
        request: HTTP请求对象

    返回值:
        价格图表页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)
    cityList = getPublicData.getCityList()
    travelList = getPublicData.getAllTravelInfoMapData()
    
    # 确保travelList不为空
    if not travelList:
        from app.models import TravelInfo
        travelList = list(TravelInfo.objects.all())
    
    # 导入数据处理函数
    from utils.getEchartsData import getPriceCharDataOne, getPriceCharDataTwo, getPriceCharDataThree
    
    xData, yData = getPriceCharDataOne(travelList)
    x1Data, y1Data = getPriceCharDataTwo(travelList)
    disCountPieData = getPriceCharDataThree(travelList)
    
    # 打印调试信息
    print("价格统计数据:")
    print(f"xData: {xData}")
    print(f"yData: {yData}")
    print(f"x1Data: {x1Data}")
    print(f"y1Data: {y1Data}")
    print(f"disCountPieData: {disCountPieData[:3] if disCountPieData else []}")  # 只打印前3个数据
    
    # 获取当前时间
    import datetime
    now = datetime.datetime.now()
    now_time = {
        'year': now.year,
        'mon': now.month,
        'day': now.day
    }
    
    return render(request, 'priceChar.html', {
        'userInfo': userInfo,
        'cityList': cityList,
        'nowTime': now_time,
        'echartsData': {
            'xData': xData,
            'yData': yData,
            'x1Data': x1Data,
            'y1Data': y1Data,
            'disCountPieData': disCountPieData
        }
    })


@login_required_custom
def detailIntroCloud(request):
    """
    详情介绍词云视图

    参数:
        request: HTTP请求对象

    返回值:
        详情介绍词云页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    # 如果请求中包含regenerate参数，则重新生成词云
    if request.GET.get('regenerate') == '1':
        # 导入增强版词云生成函数
        from utils.enhanced_wordcloud import generate_enhanced_wordcloud
        
        # 删除旧的词云图
        import os
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cloud_path = os.path.join(BASE_DIR, 'static', 'detailCloud.jpg')
        if os.path.exists(cloud_path):
            try:
                os.remove(cloud_path)
                print("已删除旧的详情词云图")
            except Exception as e:
                print(f"删除旧的详情词云图失败: {e}")
        
        # 重新生成词云，使用detail类型
        generate_enhanced_wordcloud(output_filename="detailCloud.jpg", data_type="detail")
    
    # 获取当前时间
    import datetime
    now = datetime.datetime.now()
    now_time = {
        'year': now.year,
        'mon': now.month,
        'day': now.day,
        'hour': now.hour,
        'minute': now.minute
    }

    return render(request, 'detailIntroCloud.html', {
        'userInfo': userInfo,
        'nowTime': now_time
    })


@login_required_custom
def commentContentCloud(request):
    """
    评论内容词云视图

    参数:
        request: HTTP请求对象

    返回值:
        评论内容词云页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    # 如果请求中包含regenerate参数，则重新生成词云
    if request.GET.get('regenerate') == '1':
        # 导入增强版词云生成函数
        from utils.enhanced_wordcloud import generate_enhanced_wordcloud
        
        # 删除旧的词云图
        import os
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cloud_path = os.path.join(BASE_DIR, 'static', 'commentCloud.jpg')
        if os.path.exists(cloud_path):
            try:
                os.remove(cloud_path)
                print("已删除旧的词云图")
            except Exception as e:
                print(f"删除旧的词云图失败: {e}")
        
        # 重新生成词云
        generate_enhanced_wordcloud()
    
    # 获取当前时间
    import datetime
    now = datetime.datetime.now()
    now_time = {
        'year': now.year,
        'mon': now.month,
        'day': now.day
    }

    return render(request, 'commentContentCloud.html', {
        'userInfo': userInfo,
        'nowTime': now_time
    })


def custom_404_view(request, exception=None):
    """
    自定义404页面视图

    参数:
        request: HTTP请求对象
        exception: 异常信息

    返回值:
        404页面
    """
    return render(request, 'login.html', {'errorMsg': '页面不存在'}, status=404)

def getPriceCharDataOne(traveList):
    """
    获取价格区间统计数据

    参数:
        traveList: 旅游信息列表

    返回值:
        价格区间和对应的景点数量
    """
    xData = ['免费','0-100元','100-200元','200-300元','300-400元','400-500元','500元以上']
    yData = [0 for x in range(len(xData))]
    for travel in traveList:
        price = float(travel.price)
        if price <= 10:
            yData[0] += 1
        elif price <= 100:
            yData[1] += 1
        elif price <= 200:
            yData[2] += 1
        elif price <= 300:
            yData[3] += 1
        elif price <= 400:
            yData[4] += 1
        elif price <= 500:
            yData[5] += 1
        elif price > 500:
            yData[6] += 1
    return xData, yData

def getPriceCharDataTwo(traveList):
    """
    获取销量区间统计数据

    参数:
        traveList: 旅游信息列表

    返回值:
        销量区间和对应的景点数量
    """
    xData = [str(x * 300) + '份以内' for x in range(1,15)]
    yData = [0 for x in range(len(xData))]
    for travel in traveList:
        saleCount = float(travel.saleCount)
        for x in range(1,15):
            count = x * 300
            if saleCount <= count:
                yData[x - 1] += 1
                break
    return xData, yData

def getPriceCharDataThree(travelList):
    """
    获取折扣占比统计数据

    参数:
        travelList: 旅游信息列表

    返回值:
        折扣类型和对应的景点数量
    """
    startDic = {}
    for travel in travelList:
        if startDic.get(travel.discount, -1) == -1:
            startDic[travel.discount] = 1
        else:
            startDic[travel.discount] += 1
    resultData = []
    for key, value in startDic.items():
        resultData.append({
            'name': key,
            'value': value
        })
    return resultData

def getCityList():
    """
    获取所有省份列表

    返回值:
        所有省份列表
    """
    travelList = getAllTravelInfoMapData()
    cityList = []
    for travel in travelList:
        if travel.province and travel.province not in cityList:
            cityList.append(travel.province)
    return cityList

@login_required_custom
def recommendation(request):
    """
    推荐系统视图

    参数:
        request: HTTP请求对象

    返回值:
        推荐页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    # 获取用户评分数据
    user_ratings = getUser_ratings()

    # 获取推荐结果
    recommended_items = []
    if user_ratings:
        # 如果当前用户没有评分记录，随机选择一个用户ID
        if userInfo.id not in user_ratings:
            if user_ratings:
                user_id = random.choice(list(user_ratings.keys()))
            else:
                user_id = None
        else:
            user_id = userInfo.id

        if user_id:
            recommended_items = user_bases_collaborative_filtering(user_id, user_ratings)

    # 获取推荐景点的详细信息
    recommended_travels = []
    for item in recommended_items[:10]:  # 只取前10个推荐
        try:
            travel = TravelInfo.objects.get(title=item)
            recommended_travels.append(travel)
        except TravelInfo.DoesNotExist:
            continue

    return render(request, 'recommendation.html', {
        'userInfo': userInfo,
        'recommended_travels': recommended_travels,
    })


@login_required_custom
def addComments(request, id):
    """
    添加评论视图

    参数:
        request: HTTP请求对象
        id: 景点ID

    返回值:
        评论页面或重定向到数据表格页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    try:
        travel = TravelInfo.objects.get(id=id)
    except TravelInfo.DoesNotExist:
        return errorResponse.errorResponse(request, '景点不存在')

    if request.method == 'POST':
        score = request.POST.get('score')
        content = request.POST.get('content')

        if not score or not content:
            return errorResponse.errorResponse(request, '评分和评论内容不能为空')

        # 解析现有评论
        try:
            comments = json.loads(travel.comments)
        except:
            comments = []

        # 获取当前日期
        import datetime
        current_date = datetime.datetime.now().strftime('%Y-%m-%d')

        # 添加新评论
        comments.append({
            'author': username,
            'score': int(score),
            'content': content,
            'date': current_date,  # 使用当前日期
            'userId': userInfo.id
        })

        # 保存评论
        travel.comments = json.dumps(comments)
        travel.save()

        return redirect('/tableData')

    return render(request, 'addComments.html', {
        'userInfo': userInfo,
        'travel': travel,
    })

@login_required_custom
def tableData(request):
    """
    数据表格视图

    参数:
        request: HTTP请求对象

    返回值:
        数据表格页面
    """
    username = request.session.get('username')
    userInfo = User.objects.get(username=username)

    # 获取所有旅游信息
    travelInfos = TravelInfo.objects.all()

    return render(request, 'tableData.html', {
        'userInfo': userInfo,
        'travelInfos': travelInfos,
    })
