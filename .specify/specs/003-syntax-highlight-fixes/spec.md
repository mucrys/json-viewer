# 规格 003: 语法高亮和错误处理修复

**状态**: ✅ 已完成  
**创建时间**: 2025-10-19  
**完成时间**: 2025-10-19

## 📋 问题背景

用户测试时发现两个关键 BUG：

### BUG 1: 撤销/重做后语法高亮丢失
**现象**:
1. 在编辑区域右键执行"撤销"
2. 代码内容被撤销，但语法着色消失
3. 再右键执行"重做"
4. 代码恢复，但语法着色仍然没有

**影响**: 严重影响用户体验，代码可读性下降

### BUG 2: 实时语法高亮不工作
**现象**:
1. 删除字段的引号，着色消失（正常）
2. 重新加回引号，着色不恢复（BUG）
3. 需要手动触发语法检查才能恢复

**影响**: 不符合现代编辑器的实时反馈标准

### BUG 3: 打开错误文件时树形视图未清空
**现象**:
1. 打开一个正常的 JSON 文件（左侧显示树结构）
2. 再打开一个有语法错误的 JSON 文件
3. 右侧显示新文件的源码和错误
4. 左侧仍显示上一个文件的树结构（BUG）

**影响**: 数据不一致，用户困惑

## 🎯 目标

1. 撤销/重做后保持语法高亮
2. 实现实时语法高亮（类似 VS Code）
3. 打开错误文件时正确清空树形视图

## 📐 设计方案

### 方案 1: 撤销/重做后刷新语法高亮

**原因分析**:
- `undo()` 和 `redo()` 只调用了 Tkinter 的原生方法
- 没有触发语法高亮刷新

**解决方案**:
在撤销/重做后调用 `apply_syntax_highlight()`

```python
def undo(self):
    try:
        self.text_editor.edit_undo()
        self.apply_syntax_highlight()  # 添加
    except tk.TclError:
        pass

def redo(self):
    try:
        self.text_editor.edit_redo()
        self.apply_syntax_highlight()  # 添加
    except tk.TclError:
        pass
```

### 方案 2: 实时语法高亮优化

**原因分析**:
- 已有 `<KeyRelease>` 事件绑定
- 但可能存在性能问题或触发时机问题

**解决方案**:
1. 添加防抖机制（50ms 延迟）
2. 粘贴操作后刷新语法高亮
3. 优化事件处理顺序

```python
def on_key_release(self, event=None):
    # 取消之前的定时器（防抖）
    if hasattr(self, 'highlight_timer') and self.highlight_timer:
        self.text_editor.after_cancel(self.highlight_timer)
    
    # 立即更新行号和光标
    self.update_line_numbers()
    self.update_cursor_position()
    
    # 延迟50ms应用语法高亮
    self.highlight_timer = self.text_editor.after(50, self.apply_syntax_highlight)

def paste(self):
    try:
        self.text_editor.event_generate("<<Paste>>")
        # 延迟刷新，确保粘贴完成
        self.text_editor.after(10, self.apply_syntax_highlight)
    except tk.TclError:
        pass
```

### 方案 3: 错误文件处理时清空树

**原因分析**:
- 错误处理分支中只更新了编辑器
- 忘记清空树形视图

**解决方案**:
在所有错误处理分支中添加清空树的代码

```python
# JSON 格式错误
except json.JSONDecodeError as e:
    self.current_file = filepath
    self.json_data = None
    
    # 清空树形视图
    for item in self.tree.get_children():
        self.tree.delete(item)
    
    # ... 后续处理

# 编码错误
except UnicodeDecodeError:
    self.json_data = None
    
    # 清空树形视图
    for item in self.tree.get_children():
        self.tree.delete(item)
    
    # ... 错误提示

# 权限错误
except PermissionError:
    self.json_data = None
    
    # 清空树形视图
    for item in self.tree.get_children():
        self.tree.delete(item)
    
    # ... 错误提示
```

## ✅ 验收标准

### BUG 1: 撤销/重做
- [x] 撤销后语法高亮保持
- [x] 重做后语法高亮保持
- [x] 快捷键和右键菜单都正常

### BUG 2: 实时语法高亮
- [x] 删除引号后 50ms 内着色消失
- [x] 加回引号后 50ms 内着色恢复
- [x] 粘贴内容后自动着色
- [x] 连续输入时不卡顿（防抖生效）

### BUG 3: 错误文件处理
- [x] 打开语法错误文件时树被清空
- [x] 打开编码错误文件时树被清空
- [x] 打开权限错误文件时树被清空
- [x] 右侧正确显示错误信息

## 📝 实现细节

### 修改文件
- `json_viewer.py`

### 代码变更统计
- 修改方法: 4 个
  - `undo()` - 添加语法高亮刷新
  - `redo()` - 添加语法高亮刷新
  - `on_key_release()` - 添加防抖机制
  - `paste()` - 添加语法高亮刷新
- 修改异常处理: 3 处
  - `json.JSONDecodeError` - 添加清空树
  - `UnicodeDecodeError` - 添加清空树
  - `PermissionError` - 添加清空树

### 性能优化
- **防抖延迟**: 50ms
  - 人眼感觉不到延迟
  - 避免连续输入时频繁刷新
  - 提升性能和流畅度

- **粘贴延迟**: 10ms
  - 确保粘贴操作完成
  - 快速响应用户操作

## 🎨 用户体验提升

### 修复前
- ❌ 撤销/重做后代码变成纯文本
- ❌ 编辑时着色不实时更新
- ❌ 打开错误文件时数据不一致

### 修复后
- ✅ 撤销/重做保持语法高亮
- ✅ 实时语法高亮（50ms 响应）
- ✅ 错误文件处理正确清空树

## 🔄 兼容性

- ✅ 不影响现有功能
- ✅ 不改变用户操作习惯
- ✅ 性能优化（防抖机制）

## 📚 相关文档

- 主规格: [001-json-viewer-core](../001-json-viewer-core/spec.md)
- 系统主题: [002-system-theme-adaptation](../002-system-theme-adaptation/spec.md)
- 开发笔记: [history/开发笔记.md](../../history/开发笔记.md)

## 🏷️ 标签

`BUG修复` `语法高亮` `用户体验` `实时反馈`
