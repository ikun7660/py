from app.models import TravelInfo

def getPriceCharData():
    """
    获取价格统计图表数据

    返回值:
        价格统计数据
    """
    travel_infos = TravelInfo.objects.all()

    # 价格区间
    price_ranges = {
        '0-100元': 0,
        '100-200元': 0,
        '200-300元': 0,
        '300-400元': 0,
        '400-500元': 0,
        '500元以上': 0
    }

    for info in travel_infos:
        try:
            price = float(info.price)
            if 0 <= price < 100:
                price_ranges['0-100元'] += 1
            elif 100 <= price < 200:
                price_ranges['100-200元'] += 1
            elif 200 <= price < 300:
                price_ranges['200-300元'] += 1
            elif 300 <= price < 400:
                price_ranges['300-400元'] += 1
            elif 400 <= price < 500:
                price_ranges['400-500元'] += 1
            elif price >= 500:
                price_ranges['500元以上'] += 1
        except:
            continue

    # 准备图表数据
    categories = list(price_ranges.keys())
    values = list(price_ranges.values())

    return {
        'categories': categories,
        'values': values
    }