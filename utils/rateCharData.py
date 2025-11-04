from app.models import TravelInfo

def getRateCharData():
    """
    获取评分统计图表数据

    返回值:
        评分统计数据
    """
    travel_infos = TravelInfo.objects.all()

    # 评分区间
    rate_ranges = {
        '0-2分': 0,
        '2-4分': 0,
        '4-6分': 0,
        '6-8分': 0,
        '8-10分': 0
    }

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

    return {
        'categories': categories,
        'values': values
    }