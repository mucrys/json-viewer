# JSON Viewer V2

轻量级 JSON 文件查看和编辑工具，零依赖，单文件架构。

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Python](https://img.shields.io/badge/python-3.7+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## ✨ 特性

### 核心功能
- 🌳 **双视图显示** - 树形视图 + 源码视图，实时同步
- 🎨 **彩色标签** - 不同数据类型用不同颜色标识
- ✏️ **源码编辑** - 行号、语法高亮、完整编辑功能
- 🔍 **语法检查** - 错误精确定位（行列号）+ 中文提示
- 💾 **智能保存** - 容错保存，语法错误也能保存
- 🎭 **主题切换** - 4套主题（GitHub/VS Code 亮暗色）
- 📤 **导出预览** - 实时预览不同格式效果

### 用户体验
- ⚡ **零依赖** - 仅使用 Python 标准库
- 🚀 **快速启动** - 单文件架构，启动 < 2秒
- 💾 **配置持久化** - 自动保存主题和字体设置
- 🖱️ **右键菜单** - 快捷访问常用操作
- ⌨️ **快捷键** - 完整的快捷键支持
- 🔧 **工具栏** - 直观的操作按钮

## 📸 截图

```
┌─────────────────────────────────────────────────────────┐
│ 文件  编辑  视图  工具  帮助                              │
├──────────────────┬──────────────────────────────────────┤
│ [展开] [收起]    │ [✓ 语法检查 (F5)]                    │
├──────────────────┼──────────────────────────────────────┤
│ Obj root {3}     │ 1  {                                  │
│   Str name       │ 2      "name": "测试",                │
│   Num value      │ 3      "value": 123,                 │
│   Arr items [3]  │ 4      "items": [1, 2, 3]            │
│                  │ 5  }                                  │
└──────────────────┴──────────────────────────────────────┘
│ 文件: test.json | 行: 2, 列: 15                          │
└─────────────────────────────────────────────────────────┘
```

## 🚀 快速开始

### 运行源码

```bash
# 克隆或下载项目
cd json_viewer_v2

# 直接运行（需要 Python 3.7+）
python json_viewer.py

# 或打开指定文件
python json_viewer.py example.json
```

### Windows 可执行文件

```cmd
# 打包为 exe（需要 PyInstaller）
build_windows_with_icon.bat

# 运行
dist\JSON_Viewer_V2.exe
```

详见 [BUILD_README.md](BUILD_README.md)

## 📖 使用说明

### 文件操作
- **打开文件**: `Ctrl+O` 或 文件 → 打开
- **保存文件**: `Ctrl+S` 或 文件 → 保存
- **导出文件**: `Ctrl+E` 或 文件 → 导出

### 编辑操作
- **撤销/重做**: `Ctrl+Z` / `Ctrl+Y`
- **复制/粘贴/剪切**: `Ctrl+C` / `Ctrl+V` / `Ctrl+X`
- **全选**: `Ctrl+A`
- **右键菜单**: 右键点击编辑器

### 视图操作
- **语法检查**: `F5` 或点击工具栏按钮
- **展开/收起全部**: 点击树形视图工具栏按钮
- **双视图同步**: 点击树节点或源码自动同步
- **取消选择**: 点击树形视图空白区域

### 主题和字体
- **切换主题**: 视图 → 主题
- **字体缩放**: `Ctrl+` / `Ctrl-` / `Ctrl+0`（重置）

## 🎨 数据类型标签

| 类型 | 标签 | 颜色 |
|------|------|------|
| 对象 | `Obj` | 🔵 蓝色 |
| 数组 | `Arr` | 🟢 绿色 |
| 字符串 | `Str` | 🟠 橙色 |
| 数字 | `Num` | 🟣 紫色 |
| 布尔 | `Bool` | 🔷 青色 |
| 空值 | `Null` | ⚪ 灰色 |

## 🎭 主题

- **GitHub 亮色** - 清爽明亮
- **GitHub 暗色** - 护眼暗色
- **VS Code 亮色** - 经典亮色
- **VS Code 暗色** - 专业暗色

## ⚙️ 配置

配置文件自动保存到：`~/.json_viewer_config.json`

包含：
- 主题设置
- 字体大小

## 🔧 技术栈

- **语言**: Python 3.7+
- **GUI**: Tkinter（标准库）
- **依赖**: 零第三方依赖
- **架构**: 单文件 + 主题配置
- **代码量**: ~1000 行

## 📦 项目结构

```
json_viewer_v2/
├── json_viewer.py              # 主程序 (~900行)
├── themes.py                   # 主题配置 (~100行)
├── create_icon.py              # 图标生成脚本
├── build_windows.bat           # Windows 打包脚本
├── build_windows_with_icon.bat # 带图标打包脚本
├── BUILD_README.md             # 打包说明
├── README.md                   # 项目说明（本文件）
├── example.json                # 示例文件
└── history/                    # 开发笔记和备份
    └── 开发笔记.md
```

## 🐛 容错特性

### 语法错误处理
- ✅ 打开有语法错误的文件
- ✅ 自动定位错误位置
- ✅ 错误行红色高亮
- ✅ 中文错误提示
- ✅ 允许保存有错误的文件
- ✅ 修复后自动刷新树形视图

### 错误提示
- JSON格式错误 → 精确定位 + 中文原因
- 编码错误 → 提示转换为 UTF-8
- 权限错误 → 提示检查权限
- 文件不存在 → 提示检查路径

## 🎯 性能指标

- 启动时间: < 2秒
- 10MB 文件加载: < 3秒
- 双视图同步: < 100ms
- 语法高亮渲染: < 500ms
- 内存占用: < 100MB（10MB文件）

## 📝 开发规范

本项目严格按照 **Spec Kit 规格驱动开发流程**：
1. 需求讨论
2. 更新规格文档
3. 执行代码修改
4. 更新开发笔记

详见 `history/开发笔记.md`

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

Copyright © 2025 PCHDC

## 🔗 相关链接

- [打包说明](BUILD_README.md)
- [开发笔记](history/开发笔记.md)
- [规格文档](.specify/specs/001-json-viewer-core/spec.md)

## 📮 联系方式

- 项目地址: [GitHub](https://github.com/yourusername/json_viewer_v2)
- 问题反馈: [Issues](https://github.com/yourusername/json_viewer_v2/issues)

---

**JSON Viewer V2** - 让 JSON 查看和编辑更简单 ✨
