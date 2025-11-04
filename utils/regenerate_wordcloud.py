#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
词云图重新生成脚本
用于手动重新生成评论词云图
"""

import os
import sys

# 添加项目根目录到Python路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

# 导入修复脚本
from utils.fix_data_generation import fix_comment_cloud

if __name__ == "__main__":
    print("开始重新生成评论词云图...")
    
    # 删除旧的词云图
    cloud_path = os.path.join(BASE_DIR, 'static', 'commentCloud.jpg')
    if os.path.exists(cloud_path):
        try:
            os.remove(cloud_path)
            print(f"已删除旧的词云图: {cloud_path}")
        except Exception as e:
            print(f"删除旧的词云图失败: {e}")
    
    # 重新生成词云图
    result = fix_comment_cloud()
    
    if result:
        print("词云图重新生成成功！")
    else:
        print("词云图重新生成失败！") 