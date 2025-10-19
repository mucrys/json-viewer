# JSON Viewer V2 项目治理原则

## 核心原则

### I. 轻量级优先
- 保持核心单文件架构，配置模块可独立（如 themes.py）
- 零第三方依赖（仅使用Python标准库：json, tkinter, re, os, sys）
- 打包后exe文件控制在15MB以内
- 启动时间 < 2秒
- 内存占用 < 100MB（10MB JSON文件）

### II. 用户体验至上
- 界面简洁现代，遵循Windows 11设计语言
- 所有核心操作提供快捷键支持
- 状态栏实时反馈操作结果和光标位置
- 错误提示清晰友好，精确定位错误位置（行:列）
- 双视图同步响应 < 100ms

### III. 代码质量
- 清晰的类结构和方法命名
- 关键功能添加注释说明
- 修改前必须创建备份到 `history/` 目录
- 每次修改更新 `history/开发笔记.md`
- 避免过度工程化，保持代码可读性

### IV. 性能标准
- 打开10MB以内JSON文件 < 3秒
- 树形视图展开/折叠响应 < 100ms
- 源码编辑输入无明显延迟
- 语法高亮实时渲染（< 500ms）
- 双视图同步定位 < 100ms

### V. 安全可靠
- 保存前必须验证JSON格式
- 格式错误时禁止保存，提示用户修复
- 不自动修复JSON（避免数据丢失）
- 文件操作异常处理完善
- UTF-8编码强制保证中文支持

## 技术约束

### 技术栈
- **语言**: Python 3.7+（保证Windows 10+兼容性）
- **GUI**: Tkinter（标准库，无需额外安装）
- **打包**: PyInstaller（生成独立exe）
- **编码**: UTF-8（完整中文支持）

### 禁止引入
- ❌ 重量级GUI框架（Qt/wxPython）
- ❌ Web框架（Flask/Django）
- ❌ 数据库依赖
- ❌ 网络请求库
- ❌ 第三方JSON解析库

### 代码结构
```python
class JsonViewer:
    # 初始化和配置
    def __init__(self, root, json_file=None)
    def setup_menu(self)
    def setup_ui(self)
    
    # 文件操作
    def open_file(self)
    def save_file(self)
    def export_json(self, format_type, indent)
    
    # 视图管理
    def refresh_tree_view(self)
    def refresh_source_view(self)
    def sync_tree_to_source(self, node)
    def sync_source_to_tree(self, line, col)
    
    # 编辑功能
    def apply_syntax_highlight(self)
    def check_syntax(self)
    def update_cursor_position(self)
    
    # 主题和样式
    def apply_theme(self, theme_name)
    def zoom_font(self, delta)
```

## 开发流程

### 功能开发
1. **需求确认** - 在规格文档中明确功能需求和验收标准
2. **技术方案** - 设计实现方案，评估性能影响
3. **任务分解** - 拆分为可独立测试的小任务
4. **增量开发** - 小步快跑，每个功能点独立测试
5. **用户验证** - 在Windows/macOS环境实际测试
6. **更新文档** - 同步更新README和开发笔记

### 版本管理
- **格式**: V主版本.次版本.修订号（如V2.0.0）
- **主版本**: 重大功能变更或架构调整
- **次版本**: 新增功能或显著改进
- **修订号**: Bug修复或小优化

### 质量检查
- 所有功能在Windows 10/11和macOS环境测试
- 快捷键冲突检查
- 主题切换一致性验证
- 大文件性能测试（1MB/5MB/10MB）
- 双视图同步准确性测试
- 语法检查错误定位准确性测试

## 功能优先级

### P1 - 核心必须（MVP）
- 文件打开/保存
- 树形视图展示
- 源码视图编辑
- 基础语法高亮
- 行号显示
- 语法检查（错误定位）

### P2 - 重要功能
- 双视图同步高亮
- 主题切换
- 格式化导出
- 字体缩放
- 右键菜单

### P3 - 增强体验
- 导出预览
- 快捷键优化
- 状态栏增强
- 性能优化

## 治理规则

### 变更管理
- 所有功能变更必须记录在开发笔记
- 破坏性变更需在README中明确标注
- 性能敏感功能需要基准测试

### 代码审查
- 关键功能修改需要二次验证
- UI变更需要截图对比
- 性能回归需要性能测试

### 文档要求
- README保持最新功能列表
- 快捷键表格完整准确
- 开发笔记记录设计决策和问题解决过程
- 规格文档保持与实现同步

**版本**: 1.0.0 | **制定日期**: 2025-10-19 | **最后修订**: 2025-10-19
