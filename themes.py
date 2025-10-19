"""
JSON Viewer V2 - 主题配置

定义4套主题配色方案
"""

THEMES = {
    'github_light': {
        'name': 'GitHub 亮色',
        'editor_bg': '#ffffff',
        'editor_fg': '#24292f',
        'line_number_bg': '#f6f8fa',
        'line_number_fg': '#57606a',
        'status_bar_bg': '#f5f5f5',
        'status_bar_fg': '#666666',
        'separator': '#e5e5e5',
        'insert_bg': '#24292f',
        'select_bg': '#ddf4ff',
        'sync_highlight': '#fff9db',
        'error_highlight': '#fff1f0',
        'syntax': {
            'key': '#0550ae',
            'string': '#0a3069',
            'number': '#0550ae',
            'bool': '#8250df',
            'null': '#6e7781',
        }
    },
    
    'github_dark': {
        'name': 'GitHub 暗色',
        'editor_bg': '#0d1117',
        'editor_fg': '#e6edf3',
        'line_number_bg': '#161b22',
        'line_number_fg': '#7d8590',
        'status_bar_bg': '#161b22',
        'status_bar_fg': '#8b949e',
        'separator': '#30363d',
        'insert_bg': '#e6edf3',
        'select_bg': '#1f6feb',
        'sync_highlight': '#3d2b00',
        'error_highlight': '#490b0b',
        'syntax': {
            'key': '#79c0ff',
            'string': '#a5d6ff',
            'number': '#79c0ff',
            'bool': '#d2a8ff',
            'null': '#7d8590',
        }
    },
    
    'vscode_light': {
        'name': 'VS Code 亮色',
        'editor_bg': '#ffffff',
        'editor_fg': '#000000',
        'line_number_bg': '#f3f3f3',
        'line_number_fg': '#237893',
        'status_bar_bg': '#007acc',
        'status_bar_fg': '#ffffff',
        'separator': '#e7e7e7',
        'insert_bg': '#000000',
        'select_bg': '#add6ff',
        'sync_highlight': '#ffffe0',
        'error_highlight': '#ffeaea',
        'syntax': {
            'key': '#0451a5',
            'string': '#a31515',
            'number': '#098658',
            'bool': '#0000ff',
            'null': '#808080',
        }
    },
    
    'vscode_dark': {
        'name': 'VS Code 暗色',
        'editor_bg': '#1e1e1e',
        'editor_fg': '#d4d4d4',
        'line_number_bg': '#1e1e1e',
        'line_number_fg': '#858585',
        'status_bar_bg': '#007acc',
        'status_bar_fg': '#ffffff',
        'separator': '#3e3e3e',
        'insert_bg': '#d4d4d4',
        'select_bg': '#264f78',
        'sync_highlight': '#3a3d41',
        'error_highlight': '#5a1d1d',
        'syntax': {
            'key': '#9cdcfe',
            'string': '#ce9178',
            'number': '#b5cea8',
            'bool': '#569cd6',
            'null': '#808080',
        }
    }
}


def get_theme(theme_name):
    """获取主题配置"""
    return THEMES.get(theme_name, THEMES['github_light'])


def get_theme_names():
    """获取所有主题名称"""
    return list(THEMES.keys())
