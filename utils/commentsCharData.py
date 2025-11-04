from app.models import TravelInfo

def getCommentsCharData():
    """
    获取评论统计图表数据

    返回值:
        评论统计数据
    """
    travel_infos = TravelInfo.objects.all()

    # 评论数量区间
    comment_ranges = {
        '0-10条': 0,
        '10-50条': 0,
        '50-100条': 0,
        '100-500条': 0,
        '500条以上': 0
    }

    for info in travel_infos:
        try:
            comments_len = int(info.commentsLen)
            if 0 <= comments_len < 10:
                comment_ranges['0-10条'] += 1
            elif 10 <= comments_len < 50:
                comment_ranges['10-50条'] += 1
            elif 50 <= comments_len < 100:
                comment_ranges['50-100条'] += 1
            elif 100 <= comments_len < 500:
                comment_ranges['100-500条'] += 1
            elif comments_len >= 500:
                comment_ranges['500条以上'] += 1
        except:
            continue

    # 准备图表数据
    categories = list(comment_ranges.keys())
    values = list(comment_ranges.values())

    return {
        'categories': categories,
        'values': values
    }