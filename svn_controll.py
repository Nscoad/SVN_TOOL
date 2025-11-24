

import datetime
from svn_tool import SVNTool
from svn_data import GuiData,ToolData
class SVNController:
    def __init__(self, log_callback=None):
        self.tool = SVNTool()
        self.tool_data = ToolData()
        self.gui_data = GuiData()
        
        self.log_callback = log_callback
        self.tool.set_log_callback(self._handle_log)
    
                

    def _handle_log(self, message):
        """处理日志回调"""
        if self.log_callback:
            self.log_callback(message)
    
    # 项目相关操作
    def create_project(self, project_name):
        """创建新项目"""
        success = self.tool.create_project(project_name.strip())
        if success:
            self.log_message(f"成功创建项目: {project_name}")
        else:
            self.log_message(f"创建项目失败，项目可能已存在: {project_name}")
        return success
    
    def delete_project(self):
        """删除当前项目"""
        self.tool.delete_project()
        self.log_message("已删除当前项目")
    
    def switch_project(self, project_name):
        """切换项目"""
        self.tool.switch_project(project_name)
        self.log_message(f"已切换到项目: {project_name}")
    
    def get_project_list(self):
        """获取项目列表"""
        return self.tool.get_project_list_name()
    
    def get_current_project(self):
        """获取当前项目名称"""
        return self.tool.tool_data.current_project
    
    # 路径设置操作
    def set_svn_path(self, path):
        """设置SVN路径"""
        self.tool.set_local_path(path)
        self.log_message(f"已设置SVN目录: {path}")
    
    def set_project_path(self, path):
        """设置项目路径"""
        self.tool.set_project_path(path)
        self.log_message(f"已设置项目工程目录: {path}")
    
    def set_unity_exe_path(self, path):
        """设置Unity执行文件路径"""
        self.tool.set_unity_exe_path(path)
        self.log_message(f"已设置Unity执行文件: {path}")
    
    def set_unity_log_path(self, path):
        """设置Unity日志路径"""
        self.tool.set_unity_log_path(path)
        self.log_message(f"已设置日志文件路径: {path}")
    
    def set_unity_args(self, args):
        """设置Unity参数"""
        self.tool.set_unity_args(args)
        self.log_message(f"已设置Unity参数: {args}")
    
    # 操作命令
    def update_svn(self):
        """立即拉取SVN"""
        self.log_message("开始执行SVN更新...")
        self.tool.update_svn()
    
    def start_auto_pull(self):
        """开始自动拉取"""
        self.log_message("开始自动拉取...")
        self.tool.start_auto_pull()
    
    def stop_auto_pull(self):
        """停止自动拉取"""
        self.log_message("停止自动拉取")
        self.tool.stop_auto_pull()
    
    def set_auto_pull_time(self, time_str):
        """设置自动拉取时间"""
        self.tool.set_auto_pull_time(time_str)
        self.log_message(f"已设置自动拉取时间为: {time_str}")
    
    # 数据操作
    def log_message(self, message):
        """记录日志消息"""
        if self.log_callback:
            now_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.log_callback(f"[{now_time}] {message}")
    def save_project(self):
        """保存项目设置"""
        # 更新控制器中的设置
        self.set_svn_path(self.gui_data.svn_path.get())
        self.set_project_path(self.gui_data.project_path.get())
        self.set_unity_exe_path(self.gui_data.unity_path.get())
        self.set_unity_args(self.gui_data.unity_args.get())
        self.set_unity_log_path(self.gui_data.log_path.get())
        self.set_auto_pull_time(self.gui_data.auto_pull_time.get())

        # 保存到文件
        self.tool.save_current_project()
    
    def update_gui_data(self):
        """根据数据更新GUI界面"""
        data = self.tool.load_current_project()
        if data:
            # 更新界面变量
            self.gui_data.svn_path.set(data.get("local_path", ""))
            self.gui_data.project_path.set(data.get("project_path", ""))
            self.gui_data.unity_path.set(data.get("unity_exe_path", ""))
            self.gui_data.unity_args.set(data.get("unity_args", ""))
            self.gui_data.log_path.set(data.get("unity_log_path", ""))
            self.gui_data.auto_pull_time.set(data.get("auto_pull_time", ""))


    

   