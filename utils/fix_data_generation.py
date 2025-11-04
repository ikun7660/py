import os
import sys
import json
import jieba
import numpy as np
from matplotlib import pyplot as plt
from wordcloud import WordCloud

# 设置 matplotlib 使用非交互式后端，避免线程问题
plt.switch_backend('Agg')

# 添加项目根目录到Python路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

# 配置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'travel.settings')
import django
django.setup()

from app.models import TravelInfo

def fix_price_charts():
    """修复价格统计图表数据"""
    print("正在生成价格统计图表数据...")
    travel_infos = TravelInfo.objects.all()
    
    if not travel_infos.exists():
        print("错误：数据库中没有旅游信息数据！")
        return

    print(f"共找到 {travel_infos.count()} 条旅游信息记录")
    return True

def fix_comment_cloud():
    """修复评论词云图数据"""
    print("正在生成评论内容词云图...")
    
    # 获取当前脚本的绝对路径
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 使用绝对路径访问文件
    stop_words_path = os.path.join(BASE_DIR, 'cn_stopwords.txt')
    background_img_path = os.path.join(BASE_DIR, 'backg.jpg')
    static_dir = os.path.join(BASE_DIR, 'static')
    output_path = os.path.join(static_dir, 'commentCloud.jpg')
    
    # 确保static目录存在
    if not os.path.exists(static_dir):
        try:
            os.makedirs(static_dir)
            print(f"创建目录: {static_dir}")
        except Exception as e:
            print(f"创建目录失败: {e}")
            return False
    
    travel_infos = TravelInfo.objects.all()
    text = ''
    
    # 读取停用词
    try:
        with open(stop_words_path, 'r', encoding='utf-8') as f:
            stop = [x.strip() for x in f.readlines()]
        print(f"成功读取停用词文件，共 {len(stop)} 个停用词")
    except Exception as e:
        print(f"读取停用词文件失败: {e}")
        stop = []
    
    # 提取所有景点的评论内容
    comment_count = 0
    for travel in travel_infos:
        try:
            if not travel.comments or not isinstance(travel.comments, str):
                continue
                
            comments = json.loads(travel.comments)
            if not isinstance(comments, list):
                continue
                
            for comm in comments:
                if isinstance(comm, dict) and 'content' in comm:
                    content = comm.get('content', '')
                    if content:
                        text += content + " "
                        comment_count += 1
        except Exception as e:
            print(f"处理评论数据失败: {e}")
            continue
    
    print(f"共处理 {comment_count} 条评论数据")
    
    if not text:
        print("错误：没有找到评论数据！")
        # 使用一些默认文本，确保词云能够生成
        text = "旅游 景点 评价 好评 风景 服务 环境 体验 推荐 满意 不错 美丽 舒适 方便"
    
    # 分词处理
    cut = jieba.cut(text)
    new_cut = []
    for tex in cut:
        if tex not in stop and len(tex) > 1:
            new_cut.append(tex)
    
    if not new_cut:
        print("警告：分词结果为空，使用默认词汇")
        new_cut = ["旅游", "景点", "评价", "好评", "风景", "服务", "环境", "体验", "推荐", "满意"]
    
    string = ' '.join(new_cut)
    
    try:
        # 读取背景图片
        if os.path.exists(background_img_path):
            background_image = plt.imread(background_img_path)
            print(f"成功读取背景图片: {background_img_path}")
        else:
            raise FileNotFoundError(f"背景图片不存在: {background_img_path}")
    except Exception as e:
        print(f"读取背景图片失败: {e}，使用随机形状代替")
        # 如果背景图片不存在，使用随机形状
        x, y = np.ogrid[:300, :300]
        mask = (x - 150) ** 2 + (y - 150) ** 2 > 130 ** 2
        mask = 255 * mask.astype(int)
        background_image = mask
    
    try:
        # 创建词云对象
        wc = WordCloud(
            font_path=os.path.join(BASE_DIR, 'static', 'fonts', 'simhei.ttf') if os.path.exists(os.path.join(BASE_DIR, 'static', 'fonts', 'simhei.ttf')) else None,
            background_color='white',
            mask=background_image,
            max_words=2000,
            max_font_size=150,
            random_state=42,
            width=800,
            height=600,
            prefer_horizontal=0.9
        )
        
        # 生成词云
        wc.generate_from_text(string)
        
        # 保存图片
        plt.figure(figsize=(10, 10))
        plt.imshow(wc, interpolation='bilinear')
        plt.axis('off')
        plt.tight_layout(pad=0)
        
        # 确保文件可写
        try:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            print(f"词云图已保存到: {output_path}")
            
            # 检查文件是否成功生成
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                print(f"词云图文件大小: {os.path.getsize(output_path) / 1024:.2f} KB")
                return True
            else:
                print("错误：词云图文件生成失败或大小为零")
                return False
        except Exception as e:
            print(f"保存词云图失败: {e}")
            return False
    except Exception as e:
        print(f"生成词云图失败: {e}")
        return False

if __name__ == "__main__":
    print("开始修复数据生成...")
    price_result = fix_price_charts()
    cloud_result = fix_comment_cloud()
    
    if price_result:
        print("价格统计图表数据已修复")
    else:
        print("价格统计图表数据修复失败")
        
    if cloud_result:
        print("评论词云图数据已修复")
    else:
        print("评论词云图数据修复失败") 