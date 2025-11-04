import json
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import os
import django
from app.models import TravelInfo

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'travel.settings')
django.setup()


def getUser_ratings():
    """
    获取用户评分数据

    返回值:
        用户评分数据字典
    """
    # 从数据库获取所有旅游信息
    travel_infos = TravelInfo.objects.all()

    # 用户评分数据字典
    user_ratings = {}

    # 遍历所有旅游信息，提取评论中的评分数据
    for travel in travel_infos:
        try:
            # 解析评论数据
            comments = json.loads(travel.comments)

            # 遍历评论，提取用户ID和评分
            for comment in comments:
                if 'userId' in comment and 'score' in comment:
                    user_id = comment['userId']
                    score = comment['score']

                    # 初始化用户评分字典
                    if user_id not in user_ratings:
                        user_ratings[user_id] = {}

                    # 记录用户对该景点的评分
                    user_ratings[user_id][travel.title] = score
        except:
            # 评论数据解析失败，跳过
            continue

    return user_ratings


def user_bases_collaborative_filtering(user_id, user_ratings, top_n=10):
    """
    基于用户的协同过滤推荐算法

    参数:
        user_id: 用户ID
        user_ratings: 用户评分数据字典
        top_n: 推荐数量

    返回值:
        推荐景点列表
    """
    # 检查用户ID是否存在于评分数据中
    if user_id not in user_ratings:
        return []

    # 获取所有用户ID
    user_ids = list(user_ratings.keys())

    # 获取所有景点标题
    all_items = set()
    for ratings in user_ratings.values():
        all_items.update(ratings.keys())
    all_items = list(all_items)

    # 构建用户-景点评分矩阵
    n_users = len(user_ids)
    n_items = len(all_items)
    ratings_matrix = np.zeros((n_users, n_items))

    # 填充评分矩阵
    for i, u_id in enumerate(user_ids):
        for j, item in enumerate(all_items):
            if item in user_ratings[u_id]:
                ratings_matrix[i, j] = user_ratings[u_id][item]

    # 计算用户相似度
    user_similarity = cosine_similarity(ratings_matrix)

    # 获取目标用户的索引
    user_index = user_ids.index(user_id)

    # 获取目标用户已评分的景点
    user_rated_items = set(user_ratings[user_id].keys())

    # 计算预测评分
    predictions = {}
    for item in all_items:
        # 跳过用户已评分的景点
        if item in user_rated_items:
            continue

        item_index = all_items.index(item)

        # 计算加权评分
        weighted_sum = 0
        similarity_sum = 0

        for i, other_user_id in enumerate(user_ids):
            # 跳过目标用户自己
            if other_user_id == user_id:
                continue

            # 如果其他用户评价过该景点
            if item in user_ratings[other_user_id]:
                # 获取相似度
                similarity = user_similarity[user_index, i]

                # 如果相似度为0，跳过
                if similarity <= 0:
                    continue

                # 获取评分
                rating = user_ratings[other_user_id][item]

                # 累加加权评分
                weighted_sum += similarity * rating
                similarity_sum += similarity

        # 如果有有效的相似用户
        if similarity_sum > 0:
            predictions[item] = weighted_sum / similarity_sum

    # 按预测评分排序，获取推荐列表
    recommended_items = sorted(predictions.items(), key=lambda x: x[1], reverse=True)

    # 返回推荐景点列表
    return [item for item, _ in recommended_items[:top_n]]