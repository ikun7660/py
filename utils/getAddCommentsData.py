from app.models import TravelInfo
import json

def getTravelById(id):
    """
    根据ID获取旅游信息

    参数:
        id: 旅游信息ID

    返回值:
        旅游信息对象
    """
    return TravelInfo.objects.get(id=id)

def getCommentsList(travel_info):
    """
    获取景点的评论列表

    参数:
        travel_info: 旅游信息对象

    返回值:
        评论列表
    """
    try:
        return json.loads(travel_info.comments) if travel_info.comments else []
    except:
        return []

def addNewComment(travel_info, user_id, content, score):
    """
    添加新评论

    参数:
        travel_info: 旅游信息对象
        user_id: 用户ID
        content: 评论内容
        score: 评分

    返回值:
        更新后的旅游信息对象
    """
    import datetime

    # 获取现有评论
    comments = getCommentsList(travel_info)

    # 创建新评论
    new_comment = {
        'userId': user_id,
        'content': content,
        'score': score,
        'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

    # 添加新评论
    comments.append(new_comment)

    # 更新评论数据
    travel_info.comments = json.dumps(comments)
    travel_info.commentsLen = len(comments)
    travel_info.save()

    return travel_info