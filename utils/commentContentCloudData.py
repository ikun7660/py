from app.models import TravelInfo
import jieba
import re
import json

def getCommentContentCloudData():
    """
    获取评论内容词云数据

    返回值:
        词云数据
    """
    travel_infos = TravelInfo.objects.all()

    # 读取停用词
    stop_words = set()
    try:
        with open('cn_stopwords.txt', 'r', encoding='utf-8') as f:
            for line in f:
                stop_words.add(line.strip())
    except:
        pass

    # 合并所有评论内容
    all_comments = ""
    for info in travel_infos:
        try:
            comments = json.loads(info.comments) if info.comments else []
            for comment in comments:
                if 'content' in comment:
                    all_comments += comment['content'] + " "
        except:
            continue

    # 清洗文本
    all_comments = re.sub(r'[^\u4e00-\u9fa5]', ' ', all_comments)

    # 分词
    words = jieba.cut(all_comments)

    # 统计词频
    word_freq = {}
    for word in words:
        if word.strip() and len(word) > 1 and word not in stop_words:
            if word in word_freq:
                word_freq[word] += 1
            else:
                word_freq[word] = 1

    # 按词频排序
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:100]

    # 准备词云数据
    cloud_data = [{"name": word, "value": freq} for word, freq in sorted_words]

    return cloud_data