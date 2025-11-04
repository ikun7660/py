from app.models import TravelInfo

def getCityCharData():
    """
    获取城市统计图表数据

    返回值:
        城市统计数据
    """
    travel_infos = TravelInfo.objects.all()
    city_data = {}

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

    return {
        'categories': categories,
        'values': values
    }