from app.models import TravelInfo, User
import datetime

def getNowTime():
    """
    获取当前时间字符串

    返回值:
        当前时间字符串
    """
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def getHomeTagData():
    """
    获取首页标签数据

    返回值:
        首页标签数据
    """
    # 5A级景区数量
    a5Len = TravelInfo.objects.filter(level='5A景区').count()

    # 评论最多的景点
    most_commented = TravelInfo.objects.order_by('-commentsLen').first()
    commentsLenTitle = most_commented.title if most_commented else ''

    # 省份数量
    provinces = set()
    for info in TravelInfo.objects.all():
        if info.province:
            provinces.add(info.province)
    province_count = len(provinces)

    return a5Len, commentsLenTitle, province_count