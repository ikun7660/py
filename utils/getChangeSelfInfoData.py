from app.models import User

def getUserInfo(username):
    """
    获取用户信息

    参数:
        username: 用户名

    返回值:
        用户信息对象
    """
    return User.objects.get(username=username)

def updateUserInfo(user_info, sex, address, textarea, avatar=None):
    """
    更新用户信息

    参数:
        user_info: 用户信息对象
        sex: 性别
        address: 地址
        textarea: 个人简介
        avatar: 头像文件

    返回值:
        更新后的用户信息对象
    """
    # 更新基本信息
    user_info.sex = sex
    user_info.address = address
    user_info.textarea = textarea

    # 如果有头像文件，更新头像
    if avatar:
        user_info.avatar = avatar

    # 保存更新
    user_info.save()

    return user_info

def changePassword(user_info, new_password):
    """
    修改用户密码

    参数:
        user_info: 用户信息对象
        new_password: 新密码

    返回值:
        更新后的用户信息对象
    """
    user_info.password = new_password
    user_info.save()

    return user_info