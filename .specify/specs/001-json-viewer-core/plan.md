# Implementation Plan: JSON Viewer 核心功能

**Branch**: `001-json-viewer-core` | **Date**: 2025-10-19 | **Spec**: [spec.md](./spec.md)

## Summary

构建一个轻量级、功能完整的JSON查看和编辑工具。使用Python 3.7+ + Tkinter，零第三方依赖。核心特性：双视图同步、行号显示、语法检查、格式化导出、主题切换、字体缩放。

## Technical Context

**Language/Version**: Python 3.7+  
**Primary Dependencies**: 标准库（json, tkinter, re, os, sys）  
**Storage**: 文件系统  
**Testing**: 手动测试（符合轻量级原则）  
**Target Platform**: Windows 10/11, macOS  
**Project Type**: 单文件桌面应用  
**Performance Goals**: 10MB文件加载<3秒，双视图同步<100ms  
**Constraints**: 零第三方依赖，单文件架构，exe<15MB  
**Scale/Scope**: 单用户桌面工具，~1000行代码

## Constitution Check

✅ **轻量级优先**: 单文件，标准库，无依赖  
✅ **用户体验至上**: 双视图同步，快捷键，实时反馈  
✅ **代码质量**: 清晰结构，注释完善  
✅ **性能标准**: 明确的响应时间要求  
✅ **安全可靠**: 保存前验证，不自动修复

## Project Structure

### Documentation

```
.specify/specs/001-json-viewer-core/
├── spec.md              # 功能规格（已完成）
├── plan.md              # 本文件
└── tasks.md             # 任务清单（待生成）
```

### Source Code

```
json_viewer_v2/
├── json_viewer.py       # 主程序（~1000行）
├── themes.py            # 主题配置（~200行）
├── example.json         # 示例文件
├── build.bat            # Windows打包脚本
├── README.md            # 项目文档
└── history/
    └── 开发笔记.md      # 开发记录
```

## Implementation Details

### 1. 核心类结构

```python
class JsonViewer:
    """JSON查看器主类"""
    
    def __init__(self, root, json_file=None):
        """初始化"""
        self.root = root
        self.current_file = json_file
        self.json_data = None
        self.modified = False
        self.current_theme = 'github_light'
        self.font_size = 10
        
        # 数据结构：节点到源码位置的映射
        self.node_to_position = {}  # {node_id: (start_line, start_col, end_line, end_col)}
        self.position_to_node = {}  # {(line, col): node_id}
        
        self.setup_ui()
        self.setup_menu()
        if json_file:
            self.load_json_file(json_file)
```

### 2. 双视图同步机制

**核心思路**：在加载JSON时，使用标准格式化输出建立精确的位置映射

```python
def build_position_map(self):
    """
    构建节点位置映射
    
    策略：
    1. 使用 json.dumps(indent=4) 生成标准格式化文本
    2. 逐行解析，记录每个键值对的起止位置
    3. 建立双向映射：path <-> position
    
    优势：
    - 避免正则匹配的不准确性
    - 处理多行字符串、转义字符等复杂情况
    - 位置映射与显示内容完全一致
    """
    # 生成标准格式化文本
    formatted_text = json.dumps(self.json_data, ensure_ascii=False, indent=4)
    lines = formatted_text.split('\n')
    
    # 逐行解析，构建映射
    self.node_to_position = {}
    self.position_to_node = {}
    
    stack = []  # 路径栈
    for line_num, line in enumerate(lines, 1):
        # 识别键名
        key_match = re.match(r'\s*"([^"]+)":\s*', line)
        if key_match:
            key = key_match.group(1)
            col_start = line.index('"')
            col_end = line.index(':', col_start) + 1
            
            # 构建路径
            path = '.'.join(stack + [key])
            
            # 记录位置
            self.node_to_position[path] = (line_num, col_start, line_num, col_end)
            self.position_to_node[(line_num, col_start)] = path
        
        # 更新路径栈（处理嵌套）
        if '{' in line or '[' in line:
            if key_match:
                stack.append(key_match.group(1))
        if '}' in line or ']' in line:
            if stack:
                stack.pop()

def sync_tree_to_source(self, tree_node):
    """树形视图 -> 源码视图同步"""
    node_path = self.get_node_path(tree_node)
    if node_path in self.node_to_position:
        start_line, start_col, end_line, end_col = self.node_to_position[node_path]
        
        # 滚动到目标行（居中显示）
        self.text_editor.see(f"{start_line}.0")
        visible_lines = int(self.text_editor.winfo_height() / self.text_editor.dlineinfo("1.0")[3])
        center_line = max(1, start_line - visible_lines // 2)
        self.text_editor.see(f"{center_line}.0")
        self.text_editor.see(f"{start_line}.{start_col}")
        
        # 高亮选中（带动画效果）
        self.text_editor.tag_remove('sync_highlight', '1.0', tk.END)
        self.text_editor.tag_add('sync_highlight', 
                                 f"{start_line}.{start_col}", 
                                 f"{end_line}.{end_col}")
        self.text_editor.tag_config('sync_highlight', 
                                    background='#fff3cd', 
                                    foreground='#000')
        
        # 300ms后淡化高亮
        self.root.after(300, lambda: self.text_editor.tag_config(
            'sync_highlight', background='#fffbf0'))

def sync_source_to_tree(self, event=None):
    """源码视图 -> 树形视图同步"""
    # 获取光标位置
    cursor_pos = self.text_editor.index(tk.INSERT)
    line, col = map(int, cursor_pos.split('.'))
    
    # 查找最近的节点（向上搜索）
    node_path = None
    for search_line in range(line, 0, -1):
        if (search_line, 0) in self.position_to_node:
            node_path = self.position_to_node[(search_line, 0)]
            break
    
    if node_path:
        tree_node = self.find_tree_node_by_path(node_path)
        if tree_node:
            # 展开父节点
            parent = self.tree.parent(tree_node)
            while parent:
                self.tree.item(parent, open=True)
                parent = self.tree.parent(parent)
            
            # 滚动并选中
            self.tree.see(tree_node)
            self.tree.selection_set(tree_node)
            self.tree.focus(tree_node)
```

**容错机制**：
- 如果位置映射失败，降级为模糊匹配（按键名搜索）
- 复杂JSON（超大文件）可选择禁用同步功能
- 提供"重建映射"功能，手动刷新位置信息

### 3. 行号显示实现

```python
class LineNumbers(tk.Canvas):
    """行号显示组件"""
    
    def __init__(self, parent, text_widget):
        super().__init__(parent, width=50, bg='#f6f8fa')
        self.text_widget = text_widget
        
    def redraw(self, *args):
        """重绘行号"""
        self.delete("all")
        
        # 获取可见行范围
        first_line = int(self.text_widget.index("@0,0").split('.')[0])
        last_line = int(self.text_widget.index(f"@0,{self.text_widget.winfo_height()}").split('.')[0])
        
        # 绘制行号
        for line_num in range(first_line, last_line + 1):
            y = self.text_widget.dlineinfo(f"{line_num}.0")[1]
            self.create_text(45, y, anchor="ne", text=str(line_num), 
                           font=("Consolas", 10), fill="#57606a")
```

### 4. 语法检查和错误定位

```python
def check_syntax(self):
    """语法检查"""
    content = self.text_editor.get('1.0', tk.END).strip()
    
    try:
        json.loads(content)
        self.status_bar.config(text="✓ JSON格式正确", fg='green')
        return True
        
    except json.JSONDecodeError as e:
        # 解析错误信息
        error_line = e.lineno
        error_col = e.colno
        error_msg = e.msg
        
        # 状态栏红色提示
        self.status_bar.config(
            text=f"✗ 第{error_line}行第{error_col}列: {error_msg}", 
            fg='red'
        )
        
        # 跳转到错误位置
        self.text_editor.mark_set("insert", f"{error_line}.{error_col}")
        self.text_editor.see(f"{error_line}.{error_col}")
        
        # 高亮错误行
        self.text_editor.tag_remove('error_highlight', '1.0', tk.END)
        self.text_editor.tag_add('error_highlight', 
                                f"{error_line}.0", 
                                f"{error_line}.end")
        
        return False
```

### 5. 格式化导出和预览

```python
def export_json(self, format_type='pretty', indent_size=4):
    """导出JSON"""
    try:
        content = self.text_editor.get('1.0', tk.END).strip()
        data = json.loads(content)
        
        # 格式化
        if format_type == 'compact':
            formatted = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
        else:
            formatted = json.dumps(data, ensure_ascii=False, indent=indent_size)
        
        # 弹出保存对话框
        filepath = filedialog.asksaveasfilename(...)
        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(formatted)
            self.status_bar.config(text=f"✓ 已导出到: {filepath}")
            
    except json.JSONDecodeError as e:
        messagebox.showerror("JSON格式错误", f"无法导出: {e.msg}")

def preview_format(self, format_type, indent_size):
    """预览导出格式"""
    try:
        content = self.text_editor.get('1.0', tk.END).strip()
        data = json.loads(content)
        
        # 格式化
        if format_type == 'compact':
            formatted = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
        else:
            formatted = json.dumps(data, ensure_ascii=False, indent=indent_size)
        
        # 临时显示预览（不修改原内容）
        self.show_preview_window(formatted)
        
    except json.JSONDecodeError:
        messagebox.showerror("错误", "JSON格式错误，无法预览")
```

### 6. 主题系统

**themes.py 结构**：

```python
THEMES = {
    'github_light': {
        'bg': '#ffffff',
        'fg': '#24292f',
        'select_bg': '#ddf4ff',
        'status_bg': '#f6f8fa',
        'status_fg': '#57606a',
        'syntax': {
            'key': '#0550ae',      # 字段名：蓝色加粗
            'string': '#cf222e',   # 字符串：红色
            'number': '#8250df',   # 数字：紫色
            'boolean': '#0550ae',  # 布尔值：蓝色
            'null': '#6e7781'      # null：灰色
        }
    },
    'github_dark': {...},
    'vscode_light': {...},
    'vscode_dark': {...}
}

def apply_theme(self, theme_name):
    """应用主题"""
    theme = THEMES[theme_name]
    
    # 更新背景和前景色
    self.text_editor.config(bg=theme['bg'], fg=theme['fg'], 
                           selectbackground=theme['select_bg'])
    self.tree.config(bg=theme['bg'], fg=theme['fg'])
    self.status_bar.config(bg=theme['status_bg'], fg=theme['status_fg'])
    
    # 更新语法高亮颜色
    for tag, color in theme['syntax'].items():
        self.text_editor.tag_config(tag, foreground=color)
```

### 7. 字体缩放

```python
def zoom_font(self, delta):
    """字体缩放"""
    self.font_size += delta
    self.font_size = max(8, min(20, self.font_size))  # 限制范围
    
    # 更新字体
    font = ('Consolas', self.font_size)
    self.text_editor.config(font=font)
    self.line_numbers.config(font=font)
    
    # 重绘行号
    self.line_numbers.redraw()

# 绑定事件
self.text_editor.bind('<Control-MouseWheel>', 
                     lambda e: self.zoom_font(1 if e.delta > 0 else -1))
```

## Implementation Phases

### Phase 1: 基础框架 (P1)
- 窗口和菜单系统
- 文件打开/保存
- 基础UI布局（树形视图+源码视图）
- 状态栏

**验收**: 可打开JSON文件，显示在两个视图中

### Phase 2: 树形视图 (P1)
- JSON解析和树形展示
- 数据类型图标
- 节点展开/折叠
- 双击复制功能

**验收**: 树形视图正确显示JSON结构

### Phase 3: 源码视图 (P1)
- 行号显示
- 语法高亮
- 光标位置显示
- 基础编辑功能

**验收**: 源码视图可编辑，行号正确显示

### Phase 4: 双视图同步 (P1)
- 位置映射构建
- 树形 -> 源码同步
- 源码 -> 树形同步
- 滚动和高亮

**验收**: 双向同步准确，响应<100ms

### Phase 5: 语法检查 (P1)
- JSON格式验证
- 错误定位和跳转
- 状态栏错误提示
- 保存前验证

**验收**: 能准确定位常见JSON错误

### Phase 6: 导出功能 (P2)
- 格式化导出（压缩/美化）
- 导出预览
- 快捷键支持

**验收**: 导出文件格式正确

### Phase 7: 主题和样式 (P2)
- 4套主题实现
- 主题切换
- 字体缩放
- 配置持久化

**验收**: 主题切换流畅，字体缩放正常

### Phase 8: 优化和完善 (P3)
- 性能优化
- 右键菜单
- 快捷键完善
- 错误处理增强

**验收**: 通过所有测试用例

## Testing Strategy

### 手动测试用例

**基础功能**：
1. 打开example.json → 验证双视图显示
2. 编辑内容 → 保存 → 重新打开验证
3. 输入错误JSON → F5检查 → 验证错误定位

**双视图同步**：
1. 点击树形节点 → 验证源码视图跳转和高亮
2. 点击源码字段 → 验证树形视图定位
3. 深层嵌套节点 → 验证自动展开

**导出功能**：
1. 导出压缩格式 → 验证单行输出
2. 导出美化格式 → 验证缩进正确
3. 预览切换 → 验证实时更新

**主题和缩放**：
1. 切换4套主题 → 验证配色正确
2. Ctrl+滚轮缩放 → 验证字体大小
3. 重启程序 → 验证配置保持

**性能测试**：
1. 打开1MB JSON → 计时<1秒
2. 打开5MB JSON → 计时<2秒
3. 打开10MB JSON → 计时<3秒
4. 双视图同步 → 响应<100ms

## Risks & Mitigations

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 大文件性能问题 | 加载卡顿 | 延迟渲染，虚拟滚动 |
| 位置映射不准确 | 同步错误 | 充分测试，边界处理 |
| 复杂JSON解析失败 | 功能不可用 | 异常处理，友好提示 |
| 主题切换闪烁 | 用户体验差 | 批量更新，减少重绘 |

## Documentation Updates

- [ ] README.md 完整功能说明
- [ ] 快捷键表格
- [ ] 使用示例和截图
- [ ] history/开发笔记.md 记录实现过程
- [ ] 版本号 V2.0.0
