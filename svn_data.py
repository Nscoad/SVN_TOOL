from dataclasses import dataclass, field

import tkinter as tk


class ToolData:
    """项目数据模型"""
    
    local_path: str = ""
    project_path: str = ""
    unity_exe_path: str = ""
    unity_args: str = ""
    unity_log_path: str = ""
    auto_pull_time: str = ""
    project: dict = {}
    current_project: str = ""

@dataclass
class GuiData:
    """GUI状态数据"""
    svn_path: tk.StringVar = field(default_factory=tk.StringVar)
    project_path: tk.StringVar = field(default_factory=tk.StringVar)
    unity_path: tk.StringVar = field(default_factory=tk.StringVar)
    log_path: tk.StringVar = field(default_factory=tk.StringVar)
    unity_args: tk.StringVar = field(default_factory=tk.StringVar)
    auto_pull_time: tk.StringVar = field(default_factory=tk.StringVar)
    current_project: tk.StringVar = field(default_factory=tk.StringVar)

