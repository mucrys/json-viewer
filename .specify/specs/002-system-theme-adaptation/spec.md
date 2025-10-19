# 规格 002: 系统主题自适应

**状态**: ✅ 已完成  
**创建时间**: 2025-10-19  
**完成时间**: 2025-10-19

## 📋 需求背景

在 macOS 系统暗色模式下，应用界面存在以下问题：
1. 工具栏按钮显示黑色方形背景框，视觉突兀
2. 工具栏区域背景为亮色，与暗色模式不协调
3. 状态栏为亮色背景和暗色文字，在暗色模式下不协调
4. 内容区域边框为亮色，在暗色模式下显得刺眼
5. 左侧树形视图字体与右侧编辑器不一致

## 🎯 目标

让应用界面完全自适应系统主题（亮色/暗色模式），提供一致的视觉体验。

## 📐 设计方案

### 核心原则
移除所有硬编码的颜色配置，让 Tkinter 组件使用系统默认样式，自动跟随系统主题。

### 修改范围

#### 1. 工具栏按钮
- **问题**: 硬编码 `bg='#f5f5f5'` 导致暗色模式下显示黑色方框
- **方案**: 移除 `bg` 参数，使用系统默认样式
- **位置**: 
  - 树形视图工具栏的"展开全部"、"收起全部"按钮
  - 编辑器工具栏的"✓ 语法检查"按钮
  - 导出预览窗口的"导出"、"取消"按钮

#### 2. 工具栏区域
- **问题**: 硬编码 `bg='#f5f5f5'` 导致暗色模式下背景不协调
- **方案**: 移除 `bg` 参数
- **位置**:
  - `tree_toolbar` Frame
  - `editor_toolbar` Frame
  - 导出预览窗口的 `button_frame`

#### 3. 状态栏
- **问题**: 硬编码 `bg='#f5f5f5'` 和 `fg='#666666'`
- **方案**: 移除 `bg` 和 `fg` 参数
- **位置**: `self.status_bar` Label

#### 4. 分隔线和边框
- **问题**: 硬编码 `bg='#e5e5e5'` 和 `bg='#ffffff'`
- **方案**: 移除所有 Frame 的 `bg` 参数
- **位置**:
  - 状态栏上方的分隔线 `separator`
  - 主分割窗口 `paned`
  - 树形视图容器 `tree_frame`
  - 编辑器容器 `editor_frame`
  - 编辑器内部容器 `editor_container`

#### 5. 树形视图字体统一
- **问题**: 树形视图字体与编辑器不一致
- **方案**: 
  - 使用 `tkinter.font.Font` 对象强制设置 Courier 字体
  - 字体大小与编辑器保持一致
  - 字体缩放时同步更新
- **实现**:
  - 创建 `self.tree_font` Font 对象
  - 配置 ttk.Style 使用该字体
  - 在 `zoom_font()` 中同步更新

## ✅ 验收标准

1. **亮色模式**: 所有界面元素显示为亮色，与系统协调
2. **暗色模式**: 所有界面元素显示为暗色，与系统协调
3. **按钮**: 无黑色方框，自然融入界面
4. **边框**: 颜色跟随系统主题，不刺眼
5. **字体**: 左右两侧字体完全一致，缩放同步

## 📝 实现细节

### 修改文件
- `json_viewer.py`: 移除硬编码颜色，添加字体统一逻辑

### 代码变更

#### 1. 导入 tkinter.font
```python
from tkinter import ttk, messagebox, filedialog, font
```

#### 2. 工具栏按钮（移除 bg 参数）
```python
tk.Button(
    tree_toolbar,
    text="展开全部",
    command=self.expand_all,
    relief=tk.FLAT,
    padx=10,
    pady=5
).pack(side=tk.LEFT, padx=5, pady=5)
```

#### 3. 工具栏区域（移除 bg 参数）
```python
tree_toolbar = tk.Frame(tree_frame, height=35)
editor_toolbar = tk.Frame(editor_frame, height=35)
```

#### 4. 状态栏（移除 bg 和 fg 参数）
```python
self.status_bar = tk.Label(
    self.root,
    text="就绪",
    anchor=tk.W,
    font=('Arial', 11),
    padx=8,
    pady=4
)
```

#### 5. 边框容器（移除 bg 参数）
```python
separator = tk.Frame(self.root, height=1)
paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=5)
tree_frame = tk.Frame(paned)
editor_frame = tk.Frame(paned)
editor_container = tk.Frame(editor_frame)
```

#### 6. 树形视图字体统一
```python
# 创建字体对象
self.tree_font = font.Font(family='Courier', size=self.font_size)
self.tree_style = ttk.Style()
self.tree_style.configure('Treeview', 
                           font=self.tree_font,
                           rowheight=int(self.font_size * 2))

# 字体缩放时更新
def zoom_font(self, delta):
    # ...
    self.tree_font.configure(size=self.font_size)
    self.tree_style.configure('Treeview', rowheight=int(self.font_size * 2))
```

## 🎨 效果对比

### 修改前
- ❌ 暗色模式下按钮有黑色方框
- ❌ 工具栏、状态栏为亮色，不协调
- ❌ 边框亮色刺眼
- ❌ 左侧字体看起来更大

### 修改后
- ✅ 按钮自然融入界面
- ✅ 所有元素跟随系统主题
- ✅ 边框颜色协调
- ✅ 左右字体完全一致

## 🔄 兼容性

- ✅ macOS 亮色模式
- ✅ macOS 暗色模式
- ✅ 不影响应用内主题切换功能（编辑器区域仍可独立切换主题）

## 📚 相关文档

- 主规格: [001-json-viewer-core](../001-json-viewer-core/spec.md)
- 开发笔记: [history/开发笔记.md](../../history/开发笔记.md)

## 🏷️ 标签

`UI优化` `主题适配` `用户体验` `macOS`
