from django.shortcuts import render


def errorResponse(request, errorMsg):
    """
    返回错误信息页面

    参数:
        request: HTTP请求对象
        errorMsg: 错误信息

    返回值:
        错误页面
    """
    return render(request, 'login.html', {'errorMsg': errorMsg})