#!/opt/homebrew/bin/python3
# -*- coding: utf-8 -*-
"""
JSON Viewer V2 - 轻量级JSON文件查看和编辑工具

版本: V2.0.0
作者: PCHDC
日期: 2025-10-19
许可: MIT License
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, font
import json
import sys
import os
import re
from themes import get_theme, get_theme_names


class JsonViewer:
    """JSON查看器主类"""
    
    def __init__(self, root, json_file=None):
        """初始化"""
        self.root = root
        self.root.title("JSON Viewer V2.0.0")
        self.root.geometry("1200x800")
        
        # 版本信息
        self.version = "V2.0.0"
        self.copyright = "Copyright © 2025 PCHDC"
        
        # 数据和状态
        self.current_file = json_file
        self.json_data = None
        self.modified = False
        self.syntax_error_msg = None  # 保存语法错误信息
        self.syntax_error_msg = None  # 保存语法错误信息
        
        # 配置
        self.current_theme = 'github_light'
        self.font_size = 10
        self.config_file = os.path.expanduser('~/.json_viewer_config.json')
        
        # 加载配置
        self.load_config()
        
        # 双视图同步映射
        self.node_to_position = {}  # {node_path: (start_line, start_col, end_line, end_col)}
        self.position_to_node = {}  # {(line, col): node_path}
        
        # 防抖定时器
        self.sync_timer = None
        
        # 创建UI
        self.setup_menu()
        self.setup_context_menu()
        self.setup_ui()
        
        # 延迟加载文件（等待UI完全初始化）
        if json_file and os.path.exists(json_file):
            self.root.after(100, lambda: self.load_json_file(json_file))
        
        # 应用主题
        self.root.after(200, lambda: self.apply_theme(self.current_theme))
    
    def setup_menu(self):
        """设置菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="保存", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="另存为...", command=self.save_as_file)
        file_menu.add_separator()
        file_menu.add_command(label="导出...", command=self.export_json, accelerator="Ctrl+E")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.quit_app)
        
        # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        edit_menu.add_command(label="撤销", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="重做", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="剪切", command=self.cut, accelerator="Ctrl+X")
        edit_menu.add_command(label="复制", command=self.copy, accelerator="Ctrl+C")
        edit_menu.add_command(label="粘贴", command=self.paste, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="全选", command=self.select_all, accelerator="Ctrl+A")
        
        # 视图菜单
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="视图", menu=view_menu)
        
        # 主题子菜单
        theme_menu = tk.Menu(view_menu, tearoff=0)
        view_menu.add_cascade(label="主题", menu=theme_menu)
        theme_menu.add_command(label="GitHub 亮色", command=lambda: self.apply_theme('github_light'))
        theme_menu.add_command(label="GitHub 暗色", command=lambda: self.apply_theme('github_dark'))
        theme_menu.add_command(label="VS Code 亮色", command=lambda: self.apply_theme('vscode_light'))
        theme_menu.add_command(label="VS Code 暗色", command=lambda: self.apply_theme('vscode_dark'))
        
        # 工具菜单
        tool_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="工具", menu=tool_menu)
        tool_menu.add_command(label="语法检查", command=self.check_syntax, accelerator="F5")
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)
        
        # 快捷键绑定
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<Control-s>', lambda e: self.save_file())
        self.root.bind('<Control-e>', lambda e: self.export_json('pretty', 4))
        self.root.bind('<F5>', lambda e: self.check_syntax())
        self.root.bind('<Control-z>', lambda e: self.undo())
        self.root.bind('<Control-y>', lambda e: self.redo())
        self.root.bind('<Control-x>', lambda e: self.cut())
        self.root.bind('<Control-c>', lambda e: self.copy())
        self.root.bind('<Control-v>', lambda e: self.paste())
        self.root.bind('<Control-a>', lambda e: self.select_all())
        
        # 字体缩放
        self.root.bind('<Control-plus>', lambda e: self.zoom_font(1))
        self.root.bind('<Control-equal>', lambda e: self.zoom_font(1))  # Ctrl+=
        self.root.bind('<Control-minus>', lambda e: self.zoom_font(-1))
        self.root.bind('<Control-0>', lambda e: self.reset_font())
    
    def setup_context_menu(self):
        """设置右键菜单"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="撤销", command=self.undo, accelerator="Ctrl+Z")
        self.context_menu.add_command(label="重做", command=self.redo, accelerator="Ctrl+Y")
        self.context_menu.add_separator()
        self.context_menu.add_command(label="剪切", command=self.cut, accelerator="Ctrl+X")
        self.context_menu.add_command(label="复制", command=self.copy, accelerator="Ctrl+C")
        self.context_menu.add_command(label="粘贴", command=self.paste, accelerator="Ctrl+V")
        self.context_menu.add_separator()
        self.context_menu.add_command(label="全选", command=self.select_all, accelerator="Ctrl+A")
    
    def open_file(self):
        """打开文件"""
        # 将在 T-104 中实现
        pass
    
    def save_as_file(self):
        """另存为"""
        # 将在 T-105 中实现
        pass
    
    def export_json(self):
        """导出JSON（带预览）"""
        if self.json_data is None:
            self.status_bar.config(text="⚠ 没有可导出的数据")
            return
        
        # 显示预览窗口
        self.show_export_preview()
    
    def show_export_preview(self, default_format='pretty_4', default_indent=4):
        """显示导出预览窗口"""
        preview_window = tk.Toplevel(self.root)
        preview_window.title("导出预览")
        preview_window.geometry("800x600")
        
        # 格式选择区域
        control_frame = tk.Frame(preview_window, bg='#f5f5f5', padx=10, pady=10)
        control_frame.pack(side=tk.TOP, fill=tk.X)
        
        tk.Label(control_frame, text="格式:", bg='#f5f5f5').pack(side=tk.LEFT, padx=5)
        
        format_var = tk.StringVar(value=default_format)
        indent_var = tk.IntVar(value=default_indent)
        
        # 格式选项
        formats = [
            ("压缩", "compact"),
            ("美化 (2空格)", "pretty_2"),
            ("美化 (4空格)", "pretty_4"),
            ("美化 (Tab)", "pretty_tab")
        ]
        
        for text, value in formats:
            tk.Radiobutton(
                control_frame,
                text=text,
                variable=format_var,
                value=value,
                bg='#f5f5f5',
                command=lambda: update_preview()
            ).pack(side=tk.LEFT, padx=5)
        
        # 预览文本区域
        preview_text = tk.Text(
            preview_window,
            font=('Courier', 11),
            bg='#ffffff',
            fg='#24292f',
            wrap='none'
        )
        preview_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 滚动条
        scroll_y = ttk.Scrollbar(preview_text, orient=tk.VERTICAL, command=preview_text.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        preview_text.config(yscrollcommand=scroll_y.set)
        
        def update_preview():
            """更新预览内容"""
            fmt = format_var.get()
            
            if fmt == 'compact':
                content = json.dumps(self.json_data, ensure_ascii=False, separators=(',', ':'))
            elif fmt == 'pretty_2':
                content = json.dumps(self.json_data, ensure_ascii=False, indent=2)
            elif fmt == 'pretty_4':
                content = json.dumps(self.json_data, ensure_ascii=False, indent=4)
            elif fmt == 'pretty_tab':
                content = json.dumps(self.json_data, ensure_ascii=False, indent='\t')
            else:
                content = json.dumps(self.json_data, ensure_ascii=False, indent=4)
            
            preview_text.delete('1.0', tk.END)
            preview_text.insert('1.0', content)
        
        # 按钮区域
        button_frame = tk.Frame(preview_window, padx=10, pady=10)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        def do_export():
            """执行导出"""
            fmt = format_var.get()
            
            # 文件保存对话框
            filepath = filedialog.asksaveasfilename(
                title="导出JSON",
                defaultextension=".json",
                filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")],
                initialfile=f"{os.path.splitext(os.path.basename(self.current_file))[0]}_exported.json" if self.current_file else "exported.json"
            )
            
            if not filepath:
                return
            
            try:
                content = preview_text.get('1.0', tk.END).strip()
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                self.status_bar.config(text=f"✓ 已导出: {os.path.basename(filepath)}")
                preview_window.destroy()
                
            except Exception as e:
                self.status_bar.config(text=f"✗ 导出失败: {str(e)}")
        
        tk.Button(
            button_frame,
            text="导出",
            command=do_export,
            width=10
        ).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(
            button_frame,
            text="取消",
            command=preview_window.destroy,
            width=10
        ).pack(side=tk.RIGHT, padx=5)
        
        # 初始化预览
        update_preview()
    
    def apply_theme(self, theme_name):
        """应用主题（仅编辑区域）"""
        self.current_theme = theme_name
        theme = get_theme(theme_name)
        
        # 应用到编辑器
        self.text_editor.config(
            bg=theme['editor_bg'],
            fg=theme['editor_fg'],
            insertbackground=theme['insert_bg'],
            selectbackground=theme['select_bg']
        )
        
        # 应用到行号
        self.line_numbers.config(
            bg=theme['line_number_bg'],
            fg=theme['line_number_fg']
        )
        
        # 更新语法高亮颜色
        self.text_editor.tag_config('key', foreground=theme['syntax']['key'])
        self.text_editor.tag_config('string', foreground=theme['syntax']['string'])
        self.text_editor.tag_config('number', foreground=theme['syntax']['number'])
        self.text_editor.tag_config('bool', foreground=theme['syntax']['bool'])
        self.text_editor.tag_config('null', foreground=theme['syntax']['null'])
        
        # 更新高亮背景
        self.text_editor.tag_config('sync_highlight', background=theme['sync_highlight'])
        self.text_editor.tag_config('error', background=theme['error_highlight'])
        
        # 保存配置
        self.save_config()
    
    def check_syntax(self):
        """语法检查"""
        content = self.text_editor.get('1.0', tk.END).strip()
        
        if not content:
            self.syntax_error_msg = "⚠ 文档为空"
            self.update_cursor_position()
            return
        
        try:
            json.loads(content)
            # 清除错误信息和错误高亮
            self.syntax_error_msg = None
            self.text_editor.tag_remove('error', '1.0', tk.END)
            self.update_cursor_position()
        except json.JSONDecodeError as e:
            # 定位错误位置
            error_line = e.lineno
            error_col = e.colno
            
            # 跳转到错误位置
            self.text_editor.mark_set(tk.INSERT, f"{error_line}.{error_col}")
            self.text_editor.see(tk.INSERT)
            self.text_editor.focus_set()
            
            # 高亮错误行
            self.text_editor.tag_remove('error', '1.0', tk.END)
            self.text_editor.tag_add('error', f"{error_line}.0", f"{error_line}.end")
            self.text_editor.tag_config('error', background='#fff1f0')
            
            # 翻译错误信息为中文
            error_msg_cn = self._translate_json_error(e.msg)
            
            # 保存错误信息
            self.syntax_error_msg = f"✗ 语法错误: {error_msg_cn}"
            self.update_cursor_position()
    
    def _translate_json_error(self, error_msg):
        """翻译JSON错误信息为中文"""
        translations = {
            "Expecting property name enclosed in double quotes": "缺少双引号包裹的属性名",
            "Expecting ',' delimiter": "缺少逗号分隔符",
            "Expecting ':' delimiter": "缺少冒号分隔符",
            "Expecting value": "缺少值",
            "Extra data": "存在多余数据",
            "Unterminated string": "字符串未正确结束",
            "Invalid \\escape": "无效的转义字符",
            "Invalid control character": "无效的控制字符",
            "Expecting object": "期望对象",
            "Expecting array": "期望数组",
            "Unterminated string starting at": "字符串未正确结束",
            "Invalid escape": "无效的转义字符",
            "Expecting property name": "缺少属性名",
            "Expecting '}'": "缺少右花括号",
            "Expecting ']'": "缺少右方括号",
            "Invalid \\uXXXX escape": "无效的Unicode转义",
            "Duplicate keys": "存在重复的键",
            "Trailing comma": "多余的逗号",
        }
        
        # 尝试匹配翻译
        for en, cn in translations.items():
            if en in error_msg:
                return cn
        
        # 未匹配则返回通用中文提示
        return f"JSON格式错误（{error_msg}）"
    
    def undo(self):
        """撤销"""
        try:
            self.text_editor.edit_undo()
            self.apply_syntax_highlight()
        except tk.TclError:
            pass  # 无可撤销操作
    
    def redo(self):
        """重做"""
        try:
            self.text_editor.edit_redo()
            self.apply_syntax_highlight()
        except tk.TclError:
            pass  # 无可重做操作
    
    def cut(self):
        """剪切"""
        try:
            self.text_editor.event_generate("<<Cut>>")
        except tk.TclError:
            pass
    
    def copy(self):
        """复制"""
        try:
            self.text_editor.event_generate("<<Copy>>")
        except tk.TclError:
            pass
    
    def paste(self):
        """粘贴"""
        try:
            self.text_editor.event_generate("<<Paste>>")
            # 延迟刷新语法高亮，确保粘贴完成
            self.text_editor.after(10, self.apply_syntax_highlight)
        except tk.TclError:
            pass
    
    def select_all(self):
        """全选"""
        self.text_editor.tag_add(tk.SEL, "1.0", tk.END)
        self.text_editor.mark_set(tk.INSERT, "1.0")
        self.text_editor.see(tk.INSERT)
        return 'break'  # 阻止默认行为
    
    def show_context_menu(self, event):
        """显示右键菜单"""
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
    
    def zoom_font(self, delta):
        """字体缩放"""
        new_size = self.font_size + delta
        
        # 限制字体大小范围
        if new_size < 8 or new_size > 20:
            return
        
        self.font_size = new_size
        
        # 更新编辑器字体
        self.text_editor.config(font=('Courier', self.font_size))
        
        # 更新行号字体
        self.line_numbers.config(font=('Courier', self.font_size))
        
        # 更新树形视图字体
        self.tree_font.configure(size=self.font_size)
        self.tree_style.configure('Treeview', rowheight=int(self.font_size * 2))
        
        # 更新行号
        self.update_line_numbers()
        
        # 保存配置
        self.save_config()
    
    def reset_font(self):
        """重置字体大小"""
        self.font_size = 12
        self.text_editor.config(font=('Courier', 12))
        self.line_numbers.config(font=('Courier', 12))
        self.update_line_numbers()
    
    def load_config(self):
        """加载配置"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.current_theme = config.get('theme', 'github_light')
                    self.font_size = config.get('font_size', 12)
        except Exception:
            pass  # 配置加载失败，使用默认值
    
    def save_config(self):
        """保存配置"""
        try:
            config = {
                'theme': self.current_theme,
                'font_size': self.font_size
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2)
        except Exception:
            pass  # 配置保存失败，静默处理
    
    def expand_all(self):
        """展开所有节点"""
        def expand_recursive(item):
            self.tree.item(item, open=True)
            for child in self.tree.get_children(item):
                expand_recursive(child)
        
        for item in self.tree.get_children():
            expand_recursive(item)
    
    def collapse_all(self):
        """收起所有节点"""
        def collapse_recursive(item):
            self.tree.item(item, open=False)
            for child in self.tree.get_children(item):
                collapse_recursive(child)
        
        for item in self.tree.get_children():
            collapse_recursive(item)
    
    def show_about(self):
        """显示关于对话框"""
        messagebox.showinfo(
            "关于",
            f"JSON Viewer {self.version}\n\n"
            f"轻量级JSON文件查看和编辑工具\n\n"
            f"{self.copyright}\n\n"
            f"MIT License"
        )
    
    def quit_app(self):
        """退出应用"""
        if self.modified:
            result = messagebox.askyesnocancel(
                "未保存的更改",
                "文件已修改，是否保存？"
            )
            if result is None:  # 取消
                return
            elif result:  # 是
                self.save_file()
        
        self.root.quit()
    
    def on_text_modified(self, event=None):
        """文本修改事件"""
        if self.text_editor.edit_modified():
            self.modified = True
            self.update_title()
            self.text_editor.edit_modified(False)
    
    def update_title(self):
        """更新窗口标题"""
        filename = os.path.basename(self.current_file) if self.current_file else "未命名"
        modified_mark = " *" if self.modified else ""
        self.root.title(f"JSON Viewer {self.version} - {filename}{modified_mark}")

    
    def setup_ui(self):
        """创建UI布局"""
        # 细分隔线（macOS Finder 风格）
        separator = tk.Frame(self.root, height=1)
        separator.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 状态栏
        self.status_bar = tk.Label(
            self.root,
            text="就绪",
            anchor=tk.W,
            font=('Arial', 11),
            padx=8,
            pady=4
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 主分割窗口
        paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=5)
        paned.pack(fill=tk.BOTH, expand=True)
        
        # 左侧：树形视图
        tree_frame = tk.Frame(paned)
        paned.add(tree_frame, width=400)
        
        # 树形视图工具栏
        tree_toolbar = tk.Frame(tree_frame, height=35)
        tree_toolbar.pack(side=tk.TOP, fill=tk.X)
        tree_toolbar.pack_propagate(False)
        
        tk.Button(
            tree_toolbar,
            text="展开全部",
            command=self.expand_all,
            relief=tk.FLAT,
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5, pady=5)
        
        tk.Button(
            tree_toolbar,
            text="收起全部",
            command=self.collapse_all,
            relief=tk.FLAT,
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5, pady=5)
        
        # 树形视图
        self.tree = ttk.Treeview(tree_frame, show='tree')
        tree_scroll = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 配置树形视图字体
        self.tree_font = font.Font(family='Courier', size=self.font_size)
        self.tree_style = ttk.Style()
        self.tree_style.configure('Treeview', 
                                   font=self.tree_font,
                                   rowheight=int(self.font_size * 2))
        
        # 配置树形视图的tag样式（彩色标签）
        self.tree.tag_configure('dict', foreground='#0078d4')    # 蓝色 - 对象
        self.tree.tag_configure('list', foreground='#107c10')    # 绿色 - 数组
        self.tree.tag_configure('str', foreground='#ca5010')     # 橙色 - 字符串
        self.tree.tag_configure('number', foreground='#8764b8')  # 紫色 - 数字
        self.tree.tag_configure('bool', foreground='#00b7c3')    # 青色 - 布尔
        self.tree.tag_configure('null', foreground='#8a8886')    # 灰色 - 空值
        
        # 绑定事件
        self.tree.bind('<Double-Button-1>', self.on_tree_double_click)
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        self.tree.bind('<Button-1>', self.on_tree_click)
        
        # 右侧：文本编辑器
        editor_frame = tk.Frame(paned)
        paned.add(editor_frame)
        
        # 源码视图工具栏
        editor_toolbar = tk.Frame(editor_frame, height=35)
        editor_toolbar.pack(side=tk.TOP, fill=tk.X)
        editor_toolbar.pack_propagate(False)
        
        tk.Button(
            editor_toolbar,
            text="✓ 语法检查 (F5)",
            command=self.check_syntax,
            relief=tk.FLAT,
            padx=10,
            pady=5
        ).pack(side=tk.LEFT, padx=5, pady=5)
        
        # 编辑器容器
        editor_container = tk.Frame(editor_frame)
        editor_container.pack(fill=tk.BOTH, expand=True)
        
        # 行号区域
        self.line_numbers = tk.Text(
            editor_container,
            width=5,
            font=('Courier', self.font_size),
            bg='#f6f8fa',
            fg='#57606a',
            state='disabled',
            borderwidth=0,
            highlightthickness=0,
            takefocus=0
        )
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
        
        # 编辑器
        self.text_editor = tk.Text(
            editor_container,
            font=('Courier', self.font_size),
            bg='#ffffff',
            fg='#24292f',
            insertbackground='#24292f',
            selectbackground='#ddf4ff',
            borderwidth=0,
            highlightthickness=0,
            wrap='none',
            undo=True,
            maxundo=-1
        )
        self.text_editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 滚动条
        editor_scroll_y = ttk.Scrollbar(editor_container, orient=tk.VERTICAL, command=self._on_scroll)
        editor_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_editor.config(yscrollcommand=editor_scroll_y.set)
        
        editor_scroll_x = ttk.Scrollbar(editor_container, orient=tk.HORIZONTAL, command=self.text_editor.xview)
        editor_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.text_editor.config(xscrollcommand=editor_scroll_x.set)
        
        # 配置语法高亮标签
        self.text_editor.tag_config('key', foreground='#0550ae')
        self.text_editor.tag_config('string', foreground='#0a3069')
        self.text_editor.tag_config('number', foreground='#0550ae')
        self.text_editor.tag_config('bool', foreground='#8250df')
        self.text_editor.tag_config('null', foreground='#6e7781')
        
        # 绑定事件
        self.text_editor.bind('<<Modified>>', self.on_text_modified)
        self.text_editor.bind('<KeyRelease>', self.on_key_release)
        self.text_editor.bind('<ButtonRelease-1>', self.on_editor_click)
        self.text_editor.bind('<Button-3>', self.show_context_menu)  # 右键菜单

    
    def load_json_file(self, filepath):
        """加载JSON文件"""
        try:
            self.current_file = filepath
            
            # 读取文件
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                self.json_data = json.loads(content)
            
            # 更新视图
            self.refresh_tree_view()
            self.refresh_source_view()
            
            # 更新状态
            self.modified = False
            self.update_title()
            self.text_editor.edit_modified(False)
            
            # 清除语法错误信息
            self.syntax_error_msg = None
            
            file_size = os.path.getsize(filepath)
            size_str = self.format_size(file_size)
            self.status_bar.config(text=f"文件: {os.path.basename(filepath)} | 大小: {size_str}")
            
        except json.JSONDecodeError as e:
            # JSON格式错误 - 仍然打开文件，显示源码
            self.current_file = filepath
            self.json_data = None  # 无法解析
            
            # 清空树形视图
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # 读取并显示源码
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 显示源码
                self.text_editor.delete('1.0', tk.END)
                self.text_editor.insert('1.0', content)
                self.text_editor.edit_modified(False)
                
                # 更新行号和语法高亮
                self.update_line_numbers()
                self.apply_syntax_highlight()
                
                # 定位到错误位置
                error_line = e.lineno
                error_col = e.colno
                
                # 跳转到错误位置
                self.text_editor.mark_set(tk.INSERT, f"{error_line}.{error_col}")
                self.text_editor.see(f"{error_line}.{error_col}")
                
                # 高亮错误行
                self.text_editor.tag_remove('error', '1.0', tk.END)
                self.text_editor.tag_add('error', f"{error_line}.0", f"{error_line}.end")
                self.text_editor.tag_config('error', background='#fff1f0')
                
                # 翻译错误信息
                error_msg_cn = self._translate_json_error(e.msg)
                
                # 设置错误信息
                self.syntax_error_msg = f"✗ 语法错误: {error_msg_cn}"
                self.update_cursor_position()
                
                # 更新标题
                self.modified = False
                self.update_title()
                
                # 提示用户
                error_detail = (
                    f"JSON格式错误，已打开文件但无法解析结构\n\n"
                    f"文件: {os.path.basename(filepath)}\n"
                    f"错误位置: 第 {error_line} 行，第 {error_col} 列\n"
                    f"错误原因: {error_msg_cn}\n\n"
                    f"已自动定位到错误位置（红色高亮），请修复后保存"
                )
                messagebox.showwarning("JSON格式错误", error_detail)
                
            except Exception as read_error:
                messagebox.showerror("无法打开文件", f"读取文件失败:\n{str(read_error)}")
            
        except UnicodeDecodeError:
            # 编码错误
            self.json_data = None
            
            # 清空树形视图
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            error_detail = (
                f"文件编码错误\n\n"
                f"文件: {os.path.basename(filepath)}\n"
                f"错误原因: 文件不是UTF-8编码\n\n"
                f"建议: 请将文件转换为UTF-8编码后重新打开"
            )
            messagebox.showerror("无法打开文件", error_detail)
            self.status_bar.config(text="✗ 打开失败: 文件编码错误")
            
        except PermissionError:
            # 权限错误
            self.json_data = None
            
            # 清空树形视图
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            error_detail = (
                f"文件权限错误\n\n"
                f"文件: {os.path.basename(filepath)}\n"
                f"错误原因: 没有读取权限\n\n"
                f"建议: 请检查文件权限或以管理员身份运行"
            )
            messagebox.showerror("无法打开文件", error_detail)
            self.status_bar.config(text="✗ 打开失败: 权限不足")
            
        except FileNotFoundError:
            # 文件不存在
            error_detail = (
                f"文件不存在\n\n"
                f"文件: {filepath}\n\n"
                f"建议: 请检查文件路径是否正确"
            )
            messagebox.showerror("无法打开文件", error_detail)
            self.status_bar.config(text="✗ 打开失败: 文件不存在")
            
        except Exception as e:
            # 其他错误
            error_detail = (
                f"打开文件时发生未知错误\n\n"
                f"文件: {os.path.basename(filepath)}\n"
                f"错误信息: {str(e)}\n\n"
                f"建议: 请检查文件是否损坏或联系开发者"
            )
            messagebox.showerror("无法打开文件", error_detail)
            self.status_bar.config(text=f"✗ 打开失败: {str(e)}")
    
    def open_file(self):
        """打开文件"""
        # 检查未保存更改
        if self.modified:
            result = messagebox.askyesnocancel(
                "未保存的更改",
                "当前文件已修改，是否保存？"
            )
            if result is None:  # 取消
                return
            elif result:  # 是
                self.save_file()
        
        # 文件对话框
        filepath = filedialog.askopenfilename(
            title="打开JSON文件",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if filepath:
            self.load_json_file(filepath)
    
    def save_file(self):
        """保存文件"""
        if not self.current_file:
            self.save_as_file()
            return
        
        try:
            # 获取内容
            content = self.text_editor.get('1.0', tk.END).strip()
            
            # 先保存文件（无论格式是否正确）
            with open(self.current_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            # 更新状态
            self.modified = False
            self.text_editor.edit_modified(False)
            self.update_title()
            
            # 然后验证JSON格式
            try:
                parsed_data = json.loads(content)
                
                # 格式正确 - 刷新树形视图
                self.json_data = parsed_data
                self.refresh_tree_view()
                
                # 重建位置映射（用于双视图同步）
                self.build_position_mapping()
                
                # 清除错误信息和高亮
                self.syntax_error_msg = None
                self.text_editor.tag_remove('error', '1.0', tk.END)
                
                self.status_bar.config(text=f"✓ 已保存: {os.path.basename(self.current_file)}")
                
            except json.JSONDecodeError as e:
                # 格式错误 - 但文件已保存
                error_line = e.lineno
                error_col = e.colno
                
                # 跳转到错误位置
                self.text_editor.mark_set(tk.INSERT, f"{error_line}.{error_col}")
                self.text_editor.see(tk.INSERT)
                
                # 高亮错误行
                self.text_editor.tag_remove('error', '1.0', tk.END)
                self.text_editor.tag_add('error', f"{error_line}.0", f"{error_line}.end")
                self.text_editor.tag_config('error', background='#fff1f0')
                
                # 翻译错误信息
                error_msg_cn = self._translate_json_error(e.msg)
                
                # 保存错误信息并更新状态栏
                self.syntax_error_msg = f"✗ 语法错误: {error_msg_cn}"
                self.status_bar.config(text=f"✓ 已保存（有语法错误）: {os.path.basename(self.current_file)}")
            
        except PermissionError:
            messagebox.showerror("权限错误", "无法写入文件，请检查文件权限或选择其他位置")
        except Exception as e:
            messagebox.showerror("保存失败", f"保存时发生错误:\n{str(e)}")
    
    def save_as_file(self):
        """另存为"""
        filepath = filedialog.asksaveasfilename(
            title="另存为",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if filepath:
            self.current_file = filepath
            self.save_file()
    
    def format_size(self, size_bytes):
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    def refresh_tree_view(self):
        """刷新树形视图"""
        if not self.tree:
            return
        
        # 清空树
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 构建树
        if self.json_data is not None:
            self._build_tree('', 'root', self.json_data)
            # 展开第一层
            for item in self.tree.get_children():
                self.tree.item(item, open=True)
    
    def _build_tree(self, parent, key, value):
        """递归构建树形结构"""
        icon = self._get_type_icon(value)
        tag = self._get_type_tag(value)
        
        if isinstance(value, dict):
            node = self.tree.insert(parent, 'end', text=f"{icon} {key} {{{len(value)}}}", tags=(tag,))
            for k, v in value.items():
                self._build_tree(node, k, v)
        elif isinstance(value, list):
            node = self.tree.insert(parent, 'end', text=f"{icon} {key} [{len(value)}]", tags=(tag,))
            for i, item in enumerate(value):
                self._build_tree(node, f"[{i}]", item)
        else:
            display_value = self._format_value(value)
            self.tree.insert(parent, 'end', text=f"{icon} {key}: {display_value}", tags=(tag,))
    
    def _get_type_icon(self, value):
        """获取数据类型图标"""
        if isinstance(value, dict):
            return "Obj"
        elif isinstance(value, list):
            return "Arr"
        elif isinstance(value, str):
            return "Str"
        elif isinstance(value, (int, float)):
            return "Num"
        elif isinstance(value, bool):
            return "Bool"
        elif value is None:
            return "Null"
        return "•"
    
    def _get_type_tag(self, value):
        """获取数据类型tag（用于着色）"""
        if isinstance(value, dict):
            return "dict"
        elif isinstance(value, list):
            return "list"
        elif isinstance(value, str):
            return "str"
        elif isinstance(value, bool):  # 必须在int之前检查
            return "bool"
        elif isinstance(value, (int, float)):
            return "number"
        elif value is None:
            return "null"
        return ""
    
    def _format_value(self, value):
        """格式化显示值"""
        if isinstance(value, str):
            if len(value) > 50:
                return f'"{value[:50]}..."'
            return f'"{value}"'
        elif isinstance(value, bool):
            return str(value).lower()
        elif value is None:
            return "null"
        return str(value)
    
    def refresh_source_view(self):
        """刷新源码视图"""
        if self.json_data is None:
            return
        
        formatted = json.dumps(self.json_data, ensure_ascii=False, indent=4)
        self.text_editor.delete('1.0', tk.END)
        self.text_editor.insert('1.0', formatted)
        self.text_editor.edit_modified(False)
        
        # 更新行号和语法高亮
        self.update_line_numbers()
        self.apply_syntax_highlight()
        self.update_cursor_position()
        
        # 构建位置映射
        self.build_position_mapping()
    
    def build_position_mapping(self):
        """构建节点路径到源码位置的映射"""
        self.node_to_position = {}
        self.position_to_node = {}
        
        if self.json_data is None:
            return
        
        # 获取格式化后的JSON文本
        content = self.text_editor.get('1.0', tk.END)
        lines = content.split('\n')
        
        # 递归构建映射
        self._map_json_structure(self.json_data, [], lines, 0)
    
    def _map_json_structure(self, data, path, lines, start_line):
        """递归映射JSON结构到源码位置"""
        current_line = start_line
        
        if isinstance(data, dict):
            for key in data.keys():
                # 查找键在源码中的位置
                key_pattern = f'"{key}"'
                for i in range(current_line, len(lines)):
                    if key_pattern in lines[i]:
                        node_path = '/'.join(path + [key])
                        col = lines[i].index(key_pattern)
                        self.node_to_position[node_path] = (i + 1, col)
                        self.position_to_node[(i + 1, col)] = node_path
                        
                        # 递归处理子节点
                        self._map_json_structure(data[key], path + [key], lines, i + 1)
                        current_line = i + 1
                        break
        
        elif isinstance(data, list):
            for idx, item in enumerate(data):
                # 递归处理数组元素
                self._map_json_structure(item, path + [f'[{idx}]'], lines, current_line)
                current_line += 1
    
    def on_tree_double_click(self, event):
        """树形视图双击事件"""
        item = self.tree.selection()
        if not item:
            return
        
        # 获取节点文本
        text = self.tree.item(item[0], 'text')
        
        # 提取值（去掉图标和键名）
        if ': ' in text:
            value = text.split(': ', 1)[1]
            # 去掉引号
            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            
            # 复制到剪贴板
            self.root.clipboard_clear()
            self.root.clipboard_append(value)
            self.status_bar.config(text=f"✓ 已复制: {value[:50]}{'...' if len(value) > 50 else ''}")
    
    def on_tree_click(self, event):
        """树形视图单击事件 - 点击空白区域取消选择"""
        # 获取点击位置的项目
        item = self.tree.identify_row(event.y)
        
        # 如果点击的是空白区域
        if not item:
            # 取消选择
            self.tree.selection_remove(self.tree.selection())
            # 清除编辑器高亮
            self.text_editor.tag_remove('sync_highlight', '1.0', tk.END)
    
    def on_tree_select(self, event):
        """树形视图选择事件 - 同步到源码（防抖）"""
        # 取消之前的定时器
        if self.sync_timer:
            self.root.after_cancel(self.sync_timer)
        
        # 设置新的定时器（延迟100ms）
        self.sync_timer = self.root.after(100, self._sync_tree_to_source)
    
    def _sync_tree_to_source(self):
        """树形到源码的实际同步"""
        selection = self.tree.selection()
        if not selection:
            return
        
        # 获取节点路径
        node_path = self._get_node_path(selection[0])
        
        # 查找源码位置
        if node_path in self.node_to_position:
            line, col = self.node_to_position[node_path]
            
            # 跳转并高亮
            self.text_editor.tag_remove('sync_highlight', '1.0', tk.END)
            self.text_editor.tag_add('sync_highlight', f"{line}.{col}", f"{line}.end")
            self.text_editor.tag_config('sync_highlight', background='#fff9db')
            
            self.text_editor.mark_set(tk.INSERT, f"{line}.{col}")
            self.text_editor.see(f"{line}.{col}")
    
    def _get_node_path(self, item_id):
        """获取树节点的完整路径"""
        path = []
        current = item_id
        
        while current:
            text = self.tree.item(current, 'text')
            # 提取键名（去掉图标和值）
            if ': ' in text:
                key = text.split(': ')[0].split(' ', 1)[1]
            elif ' {' in text or ' [' in text:
                key = text.split(' ')[1]
            else:
                key = text.split(' ', 1)[1] if ' ' in text else text
            
            path.insert(0, key)
            current = self.tree.parent(current)
        
        # 去掉root
        if path and path[0] == 'root':
            path = path[1:]
        
        return '/'.join(path)
    
    def _on_scroll(self, *args):
        """同步滚动行号和编辑器"""
        self.text_editor.yview(*args)
        self.line_numbers.yview(*args)
    
    def update_line_numbers(self):
        """更新行号"""
        line_count = int(self.text_editor.index('end-1c').split('.')[0])
        line_numbers_text = '\n'.join(str(i) for i in range(1, line_count + 1))
        
        self.line_numbers.config(state='normal')
        self.line_numbers.delete('1.0', tk.END)
        self.line_numbers.insert('1.0', line_numbers_text)
        self.line_numbers.config(state='disabled')
    
    def apply_syntax_highlight(self):
        """应用语法高亮"""
        content = self.text_editor.get('1.0', tk.END)
        
        # 清除所有标签
        for tag in ['key', 'string', 'number', 'bool', 'null']:
            self.text_editor.tag_remove(tag, '1.0', tk.END)
        
        # 字符串高亮
        for match in re.finditer(r'"[^"\\]*(?:\\.[^"\\]*)*"', content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            # 判断是键还是值
            line_start = content.rfind('\n', 0, match.start()) + 1
            before = content[line_start:match.start()].strip()
            if before == '' or before.endswith(','):
                self.text_editor.tag_add('key', start, end)
            else:
                self.text_editor.tag_add('string', start, end)
        
        # 数字高亮
        for match in re.finditer(r'\b-?\d+\.?\d*\b', content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_editor.tag_add('number', start, end)
        
        # 布尔值高亮
        for match in re.finditer(r'\b(true|false)\b', content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_editor.tag_add('bool', start, end)
        
        # null高亮
        for match in re.finditer(r'\bnull\b', content):
            start = f"1.0+{match.start()}c"
            end = f"1.0+{match.end()}c"
            self.text_editor.tag_add('null', start, end)
    
    def on_key_release(self, event=None):
        """按键释放事件"""
        # 取消之前的定时器
        if hasattr(self, 'highlight_timer') and self.highlight_timer:
            self.text_editor.after_cancel(self.highlight_timer)
        
        # 立即更新行号和光标位置
        self.update_line_numbers()
        self.update_cursor_position()
        
        # 延迟50ms应用语法高亮（防抖）
        self.highlight_timer = self.text_editor.after(50, self.apply_syntax_highlight)
    
    def on_editor_click(self, event=None):
        """编辑器点击事件 - 同步到树形"""
        self.update_cursor_position()
        
        # 获取光标位置
        cursor_pos = self.text_editor.index(tk.INSERT)
        line = int(cursor_pos.split('.')[0])
        
        # 查找最接近的节点
        best_match = None
        best_line = 0
        
        for (node_line, _), node_path in self.position_to_node.items():
            if node_line <= line and node_line > best_line:
                best_line = node_line
                best_match = node_path
        
        if best_match:
            self._select_tree_node(best_match)
    
    def _select_tree_node(self, node_path):
        """根据路径选中树节点"""
        # 从根节点开始查找
        path_parts = node_path.split('/')
        current_item = ''
        
        for part in path_parts:
            found = False
            children = self.tree.get_children(current_item)
            
            for child in children:
                text = self.tree.item(child, 'text')
                # 提取键名
                if ': ' in text:
                    key = text.split(': ')[0].split(' ', 1)[1]
                elif ' {' in text or ' [' in text:
                    key = text.split(' ')[1]
                else:
                    key = text.split(' ', 1)[1] if ' ' in text else text
                
                if key == part:
                    current_item = child
                    self.tree.item(child, open=True)
                    found = True
                    break
            
            if not found:
                return
        
        # 选中节点
        if current_item:
            self.tree.selection_set(current_item)
            self.tree.see(current_item)
    
    def update_cursor_position(self, event=None):
        """更新光标位置"""
        cursor_pos = self.text_editor.index(tk.INSERT)
        line, col = cursor_pos.split('.')
        
        # 构建状态栏信息
        if self.current_file:
            filename = os.path.basename(self.current_file)
            status_text = f"文件: {filename} | 行: {line}, 列: {col}"
        else:
            status_text = f"行: {line}, 列: {col}"
        
        # 追加语法错误信息
        if self.syntax_error_msg:
            status_text += f" | {self.syntax_error_msg}"
        
        self.status_bar.config(text=status_text)




def main():
    """主函数"""
    root = tk.Tk()
    
    # 获取命令行参数
    json_file = sys.argv[1] if len(sys.argv) > 1 else None
    
    # 创建应用
    app = JsonViewer(root, json_file)
    
    # 运行主循环
    root.mainloop()


if __name__ == "__main__":
    main()
