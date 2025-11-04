from app.models import TravelInfo, User
import json

def getAllTravelInfoMapData():
    """
    获取所有旅游信息的映射数据

    返回值:
        所有旅游信息列表
    """
    return TravelInfo.objects.all()

def getAllUsersInfoData():
    """
    获取所有用户信息的映射数据

    返回值:
        所有用户信息列表
    """
    return User.objects.all()

def getTravelInfoById(id):
    """
    根据ID获取旅游信息

    参数:
        id: 旅游信息ID

    返回值:
        旅游信息对象
    """
    try:
        return TravelInfo.objects.get(id=id)
    except TravelInfo.DoesNotExist:
        return None

def getUserInfoByUsername(username):
    """
    根据用户名获取用户信息

    参数:
        username: 用户名

    返回值:
        用户信息对象
    """
    try:
        return User.objects.get(username=username)
    except User.DoesNotExist:
        return None


def getAllCommentsData():
    """
    获取所有评论数据

    返回值:
        所有景点的评论列表
    """
    travelList = getAllTravelInfoMapData()
    commentsList = []
    for travel in travelList:
        try:
            comments = json.loads(travel.comments)
            for comment in comments:
                commentsList.append(comment)
        except:
            # 评论数据解析失败，跳过
            continue
    return commentsList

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