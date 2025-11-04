import jieba
from matplotlib import pylab as plt
from wordcloud import WordCloud
from PIL import Image
import numpy as np
import json
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE','travel.settings')
django.setup()
from app.models import TravelInfo


def getIntroCloudImg(targetImgSrc, resImgSrc):
    """
    生成景点详情介绍词云图

    参数:
        targetImgSrc: 背景图片路径
        resImgSrc: 结果图片保存路径
    """
    travelList = TravelInfo.objects.all()
    text = ''
    stop_path = open('../cn_stopwords.txt', 'r', encoding='utf-8')
    stop = [x.replace('\n', '') for x in stop_path.readlines()]

    # 提取所有景点的详情介绍文本
    for travel in travelList:
        text += travel.detailIntro

    # 分词处理
    cut = jieba.cut(text)
    newCut = []
    for tex in cut:
        if tex not in stop:
            newCut.append(tex)

    string = ' '.join(newCut)

    # 读取背景图片
    backgroud_Image = plt.imread('../backg.jpg')

    # 创建词云对象
    wc = WordCloud(
        background_color='white',
        mask=backgroud_Image,
        font_path='../STHupo.ttf'  # 使用华文琥珀字体
    )

    # 生成词云
    wc.generate_from_text(string)

    # 绘制图片
    fig = plt.figure(1)
    plt.imshow(wc)
    plt.axis('off')  # 不显示坐标轴

    # 保存图片
    plt.savefig(resImgSrc, dpi=500)


def getCommentContentCloudImg(targetImgSrc, resImgSrc):
    """
    生成评论内容词云图

    参数:
        targetImgSrc: 背景图片路径
        resImgSrc: 结果图片保存路径
    """
    travelList = TravelInfo.objects.all()
    text = ''
    stop_path = open('../cn_stopwords.txt', 'r', encoding='utf-8')
    stop = [x.replace('\n', '') for x in stop_path.readlines()]

    # 提取所有景点的评论内容
    for travel in travelList:
        comments = json.loads(travel.comments)
        for comm in comments:
            text += comm['content']

    # 分词处理
    cut = jieba.cut(text)
    newCut = []
    for tex in cut:
        if tex not in stop:
            newCut.append(tex)

    string = ' '.join(newCut)

    # 读取背景图片
    backgroud_Image = plt.imread('../backg.jpg')

    # 创建词云对象
    wc = WordCloud(
        background_color='white',
        mask=backgroud_Image,
        font_path='../STHupo.ttf'
    )

    # 生成词云
    wc.generate_from_text(string)

    # 绘制图片
    fig = plt.figure(1)
    plt.imshow(wc)
    plt.axis('off')  # 不显示坐标轴

    # 保存图片
    plt.savefig(resImgSrc, dpi=500)


if __name__ == '__main__':
    # 生成评论内容词云图和详情介绍词云图
    getCommentContentCloudImg('./static/2.jpg', './static/commentCloud.jpg')
    getIntroCloudImg('./static/2.jpg', './static/detailCloud.jpg')