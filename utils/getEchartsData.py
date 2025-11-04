from datetime import datetime

from app.models import TravelInfo, User
import json

from utils import getPublicData


def getProvinceChartData():
    """
    获取省份分布图表数据

    返回值:
        省份分布数据
    """
    travel_infos = TravelInfo.objects.all()
    provinces = {}

    for info in travel_infos:
        province = info.province
        if province in provinces:
            provinces[province] += 1
        else:
            provinces[province] = 1

    # 按数量排序
    sorted_provinces = sorted(provinces.items(), key=lambda x: x[1], reverse=True)[:10]

    # 分离X轴和Y轴数据
    x_data = [item[0] for item in sorted_provinces]
    y_data = [item[1] for item in sorted_provinces]

    return {
        'x_data': x_data,
        'y_data': y_data
    }

def getScoreChartData():
    """
    获取评分排名图表数据

    返回值:
        评分排名数据
    """
    travel_infos = TravelInfo.objects.all().order_by('-score')[:10]

    chart_data = []
    for info in travel_infos:
        chart_data.append({
            'name': info.title,
            'value': float(info.score) if info.score else 0
        })

    return chart_data

def getSaleChartData():
    """
    获取销量排名图表数据

    返回值:
        销量排名数据
    """
    travel_infos = TravelInfo.objects.all().order_by('-saleCount')[:10]

    chart_data = []
    for info in travel_infos:
        chart_data.append({
            'name': info.title,
            'value': int(info.saleCount) if info.saleCount else 0
        })

    return chart_data

def getCommentsChartData():
    """
    获取评论数量排名图表数据

    返回值:
        评论数量排名数据
    """
    travel_infos = TravelInfo.objects.all().order_by('-commentsLen')[:5]

    chart_data = []
    for info in travel_infos:
        chart_data.append({
            'name': info.title,
            'value': int(info.commentsLen) if info.commentsLen else 0
        })

    return chart_data

def getUserActivityData():
    """
    获取用户活跃度数据

    返回值:
        用户活跃度数据
    """
    users = User.objects.all()
    activity_data = {}

    for user in users:
        date_str = user.createTime.strftime('%Y-%m-%d')
        if date_str in activity_data:
            activity_data[date_str] += 1
        else:
            activity_data[date_str] = 1

    # 按日期排序
    sorted_data = sorted(activity_data.items())

    # 分离X轴和Y轴数据
    x_data = [item[0] for item in sorted_data]
    y_data = [item[1] for item in sorted_data]

    return {
        'x_data': x_data,
        'y_data': y_data
    }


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


def getCommentsCharDataOne():
    """
    获取评论时间分布数据，显示全年12个月的数据

    返回值:
        评论日期和对应的评论数量
    """
    commentsList = getPublicData.getAllCommentsData()
    
    # 创建日期-评论数量映射
    date_counts = {}
    
    # 获取当前日期信息
    import datetime
    now = datetime.datetime.now()
    current_year = now.year
    
    # 生成当前年份所有12个月的月份列表
    months = []
    for month in range(1, 13):
        months.append(f"{current_year}-{month:02d}")
    
    # 初始化每个月的评论计数为0
    month_counts = {month: 0 for month in months}
    
    # 统计每个评论的月份
    for comment in commentsList:
        if isinstance(comment, dict) and 'date' in comment:
            date = comment['date']
            
            # 解析原始日期
            try:
                old_date = datetime.datetime.strptime(date, '%Y-%m-%d')
                
                # 将评论日期调整到当前年份，保持月份不变
                new_date = f"{current_year}-{old_date.month:02d}-{old_date.day:02d}"
                date = new_date
                
                # 提取年月
                month = date[:7]  # 格式: YYYY-MM
                
                # 只统计当前年份的月份
                if month.startswith(str(current_year)):
                    if month in month_counts:
                        month_counts[month] += 1
                    else:
                        month_counts[month] = 1
                        
            except:
                # 如果解析失败，跳过
                pass
    
    # 按月份排序
    sorted_months = sorted(month_counts.keys())
    
    xData = sorted_months
    yData = [month_counts[month] for month in xData]
    
    return xData, yData

def getCommentsCharDataTwo():
    """
    获取评论评分分布数据

    返回值:
        评分等级和对应的评论数量
    """
    commentsList = getPublicData.getAllCommentsData()
    startDic = {}
    for comment in commentsList:
        if isinstance(comment, dict) and 'score' in comment:
            score = comment['score']
            if startDic.get(score, -1) == -1:
                startDic[score] = 1
            else:
                startDic[score] += 1
    resultData = []
    for key, value in startDic.items():
        resultData.append({
            'name': key,
            'value': value
        })
    return resultData

def getCommentsCharDataThree():
    """
    获取评论数量区间分布数据

    返回值:
        评论数量区间和对应的景点数量
    """
    travelList = getPublicData.getAllTravelInfoMapData()
    xData = [str(x * 1000) + '条以内' for x in range(1, 20)]
    yData = [0 for x in range(len(xData))]
    for travel in travelList:
        saleCount = int(travel.commentsLen)
        for x in range(1, 20):
            count = x * 1000
            if saleCount <= count:
                yData[x - 1] += 1
                break
    return xData, yData