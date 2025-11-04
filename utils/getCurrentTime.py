import datetime


def now_time(request):
    """
    获取当前时间，并格式化为字符串

    参数:
        request: HTTP请求对象

    返回值:
        包含当前时间的字典
    """
    now = datetime.datetime.now()
    return {
        'now_time': now.strftime('%Y-%m-%d %H:%M:%S')
    }