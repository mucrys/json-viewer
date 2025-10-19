# JSON Viewer V2 - 打包说明

## Windows 打包步骤

### 方法1：使用打包脚本（推荐）

1. **生成图标和打包**
   ```cmd
   build_windows_with_icon.bat
   ```
   - 自动安装依赖（PyInstaller, Pillow）
   - 自动生成图标（icon.ico）
   - 打包为单个 exe 文件

2. **仅打包（不生成图标）**
   ```cmd
   build_windows.bat
   ```

### 方法2：手动打包

1. **安装依赖**
   ```cmd
   pip install pyinstaller pillow
   ```

2. **生成图标（可选）**
   ```cmd
   python create_icon.py
   ```

3. **打包**
   ```cmd
   pyinstaller --name="JSON_Viewer_V2" --onefile --windowed --icon=icon.ico --add-data="themes.py;." json_viewer.py
   ```

4. **输出文件**
   - 位置：`dist\JSON_Viewer_V2.exe`
   - 大小：约 15-20 MB

## macOS 打包

```bash
# 安装依赖
pip3 install pyinstaller pillow

# 生成图标
python3 create_icon.py

# 打包
pyinstaller --name="JSON Viewer V2" \
    --onefile \
    --windowed \
    --icon=icon.icns \
    --add-data="themes.py:." \
    json_viewer.py

# 输出：dist/JSON Viewer V2.app
```

## 图标说明

### 自动生成的图标
- 蓝色圆角矩形背景（#0078d4）
- 白色花括号 `{}`
- 尺寸：256x256, 128x128, 64x64, 32x32, 16x16

### 自定义图标
如果要使用自定义图标：
1. 准备 PNG 图标（256x256）
2. 转换为 ICO 格式（Windows）或 ICNS 格式（macOS）
3. 替换 `icon.ico` 或 `icon.icns`
4. 运行打包脚本

## 打包配置

### PyInstaller 参数说明
- `--name`: 可执行文件名称
- `--onefile`: 打包为单个文件
- `--windowed`: 无控制台窗口（GUI应用）
- `--icon`: 图标文件
- `--add-data`: 包含额外文件（themes.py）
- `--hidden-import`: 显式导入模块

### 文件大小优化
如果需要减小文件大小：
```cmd
pyinstaller --name="JSON_Viewer_V2" ^
    --onefile ^
    --windowed ^
    --icon=icon.ico ^
    --add-data="themes.py;." ^
    --exclude-module=matplotlib ^
    --exclude-module=numpy ^
    json_viewer.py
```

## 测试

打包完成后测试：
1. 双击运行 `JSON_Viewer_V2.exe`
2. 打开 JSON 文件
3. 测试所有功能
4. 检查主题切换
5. 验证配置持久化

## 分发

打包后的文件可以直接分发：
- Windows: `JSON_Viewer_V2.exe`（单文件，无需安装）
- macOS: `JSON Viewer V2.app`（拖到应用程序文件夹）

## 常见问题

### Q: 打包后文件很大？
A: 正常，包含了 Python 解释器和所有依赖库。

### Q: 杀毒软件报警？
A: PyInstaller 打包的程序可能被误报，可以添加白名单。

### Q: 无法运行？
A: 检查是否有管理员权限，或在其他目录运行。

### Q: 图标不显示？
A: 确保 icon.ico 存在且格式正确。
