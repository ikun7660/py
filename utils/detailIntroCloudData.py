from app.models import TravelInfo
import jieba
import re

def getDetailIntroCloudData():
    """
    获取景点详情词云数据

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

    # 合并所有景点详情
    all_intros = ""
    for info in travel_infos:
        if info.detailIntro:
            all_intros += info.detailIntro + " "

    # 清洗文本
    all_intros = re.sub(r'[^\u4e00-\u9fa5]', ' ', all_intros)

    # 分词
    words = jieba.cut(all_intros)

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