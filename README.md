# SVN Unity 工具
[![Python](https://img.shields.io/badge/Python-3.6%2B-blue.svg)](https://www.python.org/)
[![uv](https://img.shields.io/badge/Package_Manager-uv-orange.svg)](https://github.com/astral-sh/uv)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green.svg)](https://docs.python.org/3/library/tkinter.html)
[![Nuitka](https://img.shields.io/badge/Compiler-Nuitka-yellow.svg)](https://github.com/astral-sh/uv)
## 介绍  

一个基于 Python 的图形化工具，用于自动拉取 SVN 代码并启动 Unity 编辑器。使用 **uv** 作为快速 Python 包管理器，并使用 **Nuitka** 编译为高性能原生可执行文件。

##  特性

- **多项目管理** - 支持创建和管理多个项目配置
- **定时自动拉取** - 设置定时任务，自动从 SVN 更新代码
- **Unity 自动启动** - 拉取完成后自动启动 Unity 编辑器
- **日志监控** - 实时显示操作状态和 Unity 编译日志
- **SVN 清理** - 自动执行 SVN 清理操作，确保更新顺利
- **配置持久化** - 自动保存项目设置，重启后恢复
- **用户友好界面** - 基于 Tkinter 的直观图形界面
- **高性能** - 使用 Nuitka 编译，启动速度快，运行效率高
- **快速部署** - 使用 uv 管理依赖，安装配置简单快捷

## 🚀快速入门

### 前提条件

- Python 3.6 或更高版本
- SVN 客户端（已安装并配置）
- Unity 编辑器
- [uv](https://github.com/astral-sh/uv) - 快速 Python 包管理器
- [Nuitka](https://nuitka.net/) - Python 编译器（可选，用于构建）

### 安装步骤

1. **克隆或下载项目**
   ```
   git clone http://10.11.144.231:3000/shenyouming/SVNTool.git
   cd SVNTOOL
   ```

2. **使用 uv 安装依赖**
    ```
    # 使用 uv 同步依赖
    uv sync

    # 或者直接安装包
    uv add pysvn schedule Pillow schedule nuitka
   ```

3. **运行应用**
    ```
    # 使用uv运行
    uv run python main.py

    # 或直接运行
    python main.py
    ```

### 首次启动
**1.创建新项目**
- 点击"新建项目"按钮
- 输入项目名称（如"newProject"）

**2.设置路径**
- SVN工作目录: 选择你的SVN工作副本路径
- Unity执行文件: 选择Unity编辑器的可执行文件
- 日志文件路径: 设置Unity日志输出路径

**3.配置参数**
- Unity参数: 添加启动Unity时需要的命令行参数
- 自动拉取时间: 设置定时自动拉取的时间（如09:00）

**4.保存设置**
- 点击"保存设置"按钮保存当前配置(切换到其他项目也会自动保存)

### 使用方法
**手动操作**  
1.选择目标项目  
2.点击"立即拉取"按钮  
3.工具将自动:
- 清理SVN工作副本
- 从SVN服务器拉取最新代码
- 启动Unity编辑器

**自动定时任务**  
1.设置自动拉取时间(如09:00, 13:30等)  
2.点击"自动拉取"按钮开启定时任务  
3.工具将在指定时间自动执行拉取操作  
4.点击"停止拉取"可关闭定时任务  

**项目管理**  
- **新建项目**: 为不同的Unity项目创建独立配置
- **切换项目**: 通过点击菜单快速切换不同项目
- **删除项目**: 删除当前的项目配置

## 🔧 开发与部署

### 开发环境设置
#### 使用uv管理开发环境
1.**初始化项目**
```
uv init

#如果没有uv.lock文件
uv add pysvn schedule Pillow schedule nuitka
```
2.**创建虚拟环境并安装依赖**
```
uv venv

uv sync
```
3.**运行开发版本**
uv run python main.py

### 项目结构
```
SVNTOOL/
├── main.py              # 应用入口点
├── svn_gui.py           # 图形用户界面
├── svn_tool.py          # 核心业务逻辑
├── svn_data.py          # 数据模型定义
├── images/              # 图标资源目录
│   ├── tupian.jpg      # 应用图标
│   └── tubiao.png      # 托盘图标
├── SaveData/           # 数据保存目录
│   └── Project_List.json # 项目配置数据
└── pyproject.toml      # 项目配置和依赖（uv）
```

## 🚨 故障排除
**Q: uv 命令未找到？**  
A: 请参考 [uv](https://github.com/astral-sh/uv) 官方安装指南 安装 uv。

**Q: 显示缺失pysvn**  
A:需卸载pysvn，然后重新安装pysvn
```
uv remove pysvn

uv add pysvn
```
**Q: 想取消关闭后直接退出不要最小化**  
A:在svn_gui.py中注释掉最小化代码
```
# 设置关闭按钮行为为最小化到系统托盘
#self.root.protocol("WM_DELETE_WINDOW", self.minimize_to_tray)
```
## 🛠️ 技术栈
- Python 3.6+ - 编程语言
- Tkinter - 图形用户界面
- pysvn - SVN 操作库
- schedule - 定时任务调度
- Pillow - 图像处理
- uv - Python 包管理
- Nuitka - Python 编译器