import pysvn
import os
import schedule
import time
import threading
import subprocess
import json

class SVNTool:

    def __init__(self,local_path='', unity_exe_path='',unity_log_path=''):
        
        self.svn_client = pysvn.Client()
        self.local_path = local_path #本地目录路径
        self.unity_exe_path = unity_exe_path #unity路径
        self.unity_args = "" #添加命令行参数
        self.unity_log_path = unity_log_path #设置unity日志路径
        self.Auto_Pulling = False #自动拉取开关
        self.Auto_pull_Time = ""  # 默认自动拉取时间
        self.Status = "等待中"  # 运行状态
        self.Auto_Pull_Threat = None  # 自动拉取线程
        self.Log_Callback = None #状态回调函数
        
        self.Project= {}
        self.Select_Project = ""

        self.load_project_list()
    def set_Log_Callback(self,callback):
        self.Log_Callback = callback
    
    
    def log_message(self, message):
        """记录状态消息"""
        if self.Log_Callback:
            self.Log_Callback(message)
        else:
            print(message)
   
    def set_local_path(self, local_path):
        """设置本地路径"""
        self.local_path = local_path
       
    
    def set_unity_exe_path(self, unity_exe_path):
        """设置Unity启动脚本路径"""
        self.unity_exe_path = unity_exe_path
       

    def set_unity_log_path(self,unity_log_path):
        """设置unity日志路径"""
        self.unity_log_path = unity_log_path
       
    
    def set_Auto_pull_Time(self, time_str):
        """设置自动拉取时间"""
        self.Auto_pull_Time = time_str
    
    def set_unity_args(self,unity_args):
        """设置命令行参数"""
        self.unity_args = unity_args
    
    def set_Select_Project(self,select_project):
        self.Select_Project = select_project
        return self.Select_Project

    def update_svn(self):
        """更新SVN代码"""
       
        try:
            if os.path.exists(self.local_path):
                clean = self.clean_svn()
                if not clean:
                    return False
                self.log_message("找到本地文件夹,正在更新SVN到本地")
                self.Status = "正在更新SVN代码"
                self.log_message(f"{self.Status}")
                self.svn_client.update(self.local_path)
                self.Status = "SVN更新成功"
                self.log_message(f"{self.Status}")
                self.start_unity()
                return True
            else:
                self.log_message("没有找到本地文件夹")
                return False
        except Exception as e:
            self.Status = f"SVN更新失败: {e}"
            self.log_message(f"{self.Status}")
            return False
    
    def clean_svn(self):
        """清理SVN"""
        try:
            self.log_message(f"正在清理: {self.local_path}")
            self.svn_client.cleanup(self.local_path)
            self.log_message("清理成功")
            return True
        except Exception as e:
            self.log_message(f"清理失败: {e}")
            return False  
    
    def start_unity(self):
        """用exe脚本启动unity编辑器"""
        self.Status = "正在启动Unity编辑器"
        self.log_message(f"{self.Status}")
        try:
            self.log_message("正在启动unity编辑器")
            if not self.unity_exe_path:
                self.Status = "启动失败: 未设置Unity启动脚本路径"
                self.log_message(f"{self.Status}")
                return False
            
            #构建命令行
            command = f'"{self.unity_exe_path}"'
            if self.unity_args:
                command += f' "{self.unity_args}"'
            
            #写入unity日志
            if self.unity_log_path:
                log_path = os.path.dirname(self.unity_log_path)
                if not os.path.exists(log_path):
                    os.makedirs(log_path)
            command += f' -logFile "{self.unity_log_path}"'
            self.log_message(f"执行命令{command}")
                
            result = subprocess.run(command,shell=True,text=True)

            log_result = self.analyze_unity_log(result)

            if log_result:
                self.Status = "Unity启动成功"
                self.log_message(f"{self.Status}")
                return True
            else:
                self.Status = "Unity启动失败"
                self.log_message(f"{self.Status}")
                return False
        except Exception as e:
            self.Status = f"启动失败: {e}"
            self.log_message(f"{self.Status}")
            return False
    
    def analyze_unity_log(self,log_result):
        """分析Unity日志"""
        result = True
        error_list = ['error', 'exception', 'failed', 'failure']
        #检测返回码
        if log_result.returncode != 0 :
            self.log_message(f"Unity退出码:{log_result.returncode}")
            result = False
        #检查错误输出
        if os.path.exists(self.unity_log_path):
            try:
                with open(self.unity_log_path, 'r', encoding='utf-8') as f:
                    log_data = f.read()
                    
                lines = log_data.split(' ')
                error_lines = []
                for i in range(len(lines)):
                    line = lines[i]
                    line_lower = line.lower()
                    for i in error_list:
                        if i in line_lower:
                            error_lines.append(f"{line}")
                if error_lines:
                    return False   
            except Exception as e:
                self.log_message(f"读取编译日志失败: {e}")
            
        return result


        

    def auto_pull(self):
        """定时拉取"""
        if not self.Auto_Pulling:
            self.log_message("自动拉取已关闭")
            return
        
        schedule.clear()
        if self.Auto_pull_Time:
            self.log_message(f"定时拉取启动，时间: {self.Auto_pull_Time}")
            schedule.every().day.at(self.Auto_pull_Time).do(self.update_svn)
            
            while self.Auto_Pulling:
                schedule.run_pending()
                time.sleep(10)
            self.log_message("自动拉取已停止")
    
    def start_auto_pull(self):
        """开始自动拉取"""
        if self.Auto_Pulling:
            self.log_message("自动拉取已经在运行中")
            return
        if not self.Auto_pull_Time:
            self.log_message("未设置时间")
            return
        if not self.local_path:
            self.log_message("未设置SVN目录")
            return
        if not self.unity_exe_path:
            self.log_message("未设置unity路径")
            return
        if not self.unity_log_path:
            self.log_message("未设置日志路径")
            return 
        self.Auto_Pulling = True
        self.Status = "自动拉取已开启"
        self.log_message(f"{self.Status}")
        
        
        self.Auto_Pull_Threat = threading.Thread(target=self.auto_pull, daemon=True).start()
        self.log_message("自动拉取线程已启动")
    
    def stop_auto_pull(self):
        """停止自动拉取"""
        if not self.Auto_Pulling:
            self.log_message("自动拉取未在运行")
            return
            
        self.Auto_Pulling = False
        self.Status = "自动拉取已关闭"
        self.log_message(f"{self.Status}")
        
        schedule.clear()

        if self.Auto_Pull_Threat and self.Auto_Pull_Threat.is_alive():
            self.Auto_Pull_Threat.join()
            self.log_message("自动拉取线程已停止")
    

    def read_setting(self, file):
        try:
            with open(file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.local_path = data.get("local_path", "")
            self.unity_exe_path = data.get("unity_exe_path", "")
            self.unity_args = data.get("unity_args", "")
            self.unity_log_path = data.get("unity_log_path", "")
            self.Auto_pull_Time = data.get("Auto_pull_Time", "")
            
            self.log_message(f"设置读取成功: {file}")
            return data  
            
        except Exception as e:
            self.log_message(f"读取设置失败: {e}")
            return None

    def load_project_list(self):
        """加载项目列表"""
        try:
            if not os.path.exists("SaveData"):
                os.makedirs("SaveData")
            file = os.path.join("SaveData","project_list.json")
            if os.path.exists(file):
                with open(file,'r',encoding="UTF-8") as f:
                    self.Project = json.load(f)
                if self.Project:
                    self.Select_Project = list(self.Project.keys())[0]
                    self.load_select_project_data()
                else:
                    self.projects = {}
                    self.log_message("未找到项目列表，创建新的项目列表")
        except Exception as e:
            self.log_message(f"加载项目列表失败: {e}")
            self.projects = {}
    def save_project_list(self):
        """保存项目列表"""
        try:
            if not os.path.exists("SaveData"):
                os.makedirs("SaveData")
            
            project_list_file = os.path.join("SaveData", "project_list.json")
            with open(project_list_file, 'w', encoding='utf-8') as f:
                json.dump(self.Project, f, ensure_ascii=False, indent=4)
            
            self.log_message("项目列表已保存")
            return True
        except Exception as e:
            self.log_message(f"保存项目列表失败: {e}")
            return False
    def save_select_project_setting(self):
        """保存当前项目数据"""
        self.Project[self.Select_Project] = {
            "local_path": self.local_path,
            "unity_exe_path": self.unity_exe_path,
            "unity_args": self.unity_args,
            "unity_log_path": self.unity_log_path,
            "auto_pull_time": self.Auto_pull_Time
        }
    def load_select_project_data(self):
        """加载当前项目数据"""
        data = self.projects[self.Select_Project]
        self.local_path = data.get("local_path", "")
        self.unity_exe_path = data.get("unity_exe_path", "")
        self.unity_args = data.get("unity_args", "")
        self.unity_log_path = data.get("unity_log_path", "")
        self.auto_pull_time = data.get("auto_pull_time", "")
        
    def create_project(self, project_name):
        """创建新项目"""
        if project_name in self.projects:
            self.log_message(f"项目 '{project_name}' 已存在")
            return False
        
        # 创建新项目数据
        new_project_data = {
            "local_path": "",
            "unity_exe_path": "",
            "unity_args": "",
            "unity_log_path": "",
            "auto_pull_time": ""
        }
        
        self.projects[project_name] = new_project_data
        self.current_project = project_name
        self.load_select_project_data()
        self.save_project_list()
        self.log_message(f"已创建项目: {project_name}")
        return True
    
    def switch_project(self,project_name):
        self.save_select_project_setting()

        self.Select_Project = project_name
        self.load_select_project_data()
        self.log_message(f"已切换到项目: {project_name}")
        return True

    def save_setting(self):
        """保存当前项目设置"""
        if not self.Select_Project:
            self.log_message("请先选择或创建项目")
            return False
            
        self.save_select_project_setting()
        return self.save_project_list()
        
