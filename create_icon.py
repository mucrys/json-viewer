#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建 JSON Viewer V2 图标
使用 PIL 生成简单的图标文件
"""

try:
    from PIL import Image, ImageDraw, ImageFont
    import os
    
    # 创建 256x256 的图标
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # 背景圆角矩形（蓝色）
    margin = 20
    draw.rounded_rectangle(
        [(margin, margin), (size-margin, size-margin)],
        radius=30,
        fill='#0078d4'
    )
    
    # 绘制花括号 {}
    try:
        # 尝试使用系统字体
        font = ImageFont.truetype("arial.ttf", 120)
    except:
        # 如果没有字体，使用默认字体
        font = ImageFont.load_default()
    
    # 绘制 {}
    text = "{}"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (size - text_width) // 2
    y = (size - text_height) // 2 - 10
    
    draw.text((x, y), text, fill='white', font=font)
    
    # 保存为 PNG
    img.save('icon.png', 'PNG')
    print("✓ 图标已生成: icon.png")
    
    # 如果安装了 pillow，可以生成 ICO
    try:
        img.save('icon.ico', format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
        print("✓ Windows 图标已生成: icon.ico")
    except:
        print("⚠ 无法生成 .ico 文件，请手动转换 icon.png")
    
except ImportError:
    print("错误: 需要安装 Pillow 库")
    print("请运行: pip install Pillow")
except Exception as e:
    print(f"错误: {e}")
