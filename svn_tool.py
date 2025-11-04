
import os
import schedule
import time
import threading
import subprocess
import json

class SVNTool:

    def __init__(self,local_path='',project_path='', unity_exe_path='',unity_log_path=''):
        
        self.local_path = local_path #拉取目录路径
        self.project_path = project_path #项目工程路径
        self.unity_exe_path = unity_exe_path #unity路径
        self.unity_args = "" #添加命令行参数
        self.unity_log_path = unity_log_path #设置unity日志路径
        self.auto_pulling = False #自动拉取开关
        self.auto_pull_time = ""  # 默认自动拉取时间
       
        self.auto_pull_thread = None  # 自动拉取线程
        self.log_callback = None #状态回调函数
        
        self.project = {} #项目列表
        self.current_project = "" #当前列表
        
        self.load_project_list()

    def set_log_callback(self,callback):
        self.log_callback = callback
    
    
    def log_message(self, message):
        """记录状态消息"""
        if self.log_callback:
            self.log_callback(message)
        else:
            print(message)
   
    def set_local_path(self, local_path):
        """设置拉取路径"""
        self.local_path = local_path
       
    def set_project_path(self, project_path):
        """设置项目工程路径"""
        self.project_path = project_path

    def set_unity_exe_path(self, unity_exe_path):
        """设置Unity启动脚本路径"""
        self.unity_exe_path = unity_exe_path
       

    def set_unity_log_path(self,unity_log_path):
        """设置unity日志路径"""
        self.unity_log_path = unity_log_path
       
    
    def set_auto_pull_time(self, time_str):
        """设置自动拉取时间"""
        self.auto_pull_time = time_str
    
    def set_unity_args(self,unity_args):
        """设置命令行参数"""
        self.unity_args = unity_args
    
    

    def update_svn(self):
        """更新SVN代码"""
       
        try:
            if os.path.exists(self.local_path):
                clean = self.clean_svn()
                if not clean:
                    return False
                self.log_message("找到本地文件夹,正在更新SVN到本地")
                self.status = "正在更新SVN代码"
                self.log_message(f"{self.status}")
                
                result = subprocess.run(['svn', 'update', self.local_path], 
                                      capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.status = "SVN更新成功"
                    self.log_message(f"{self.status}")
                    self.start_unity()
                    return True
                else:
                    self.status = f"SVN更新失败: {result.stderr}"
                    self.log_message(f"{self.status}")
                    return False
            else:
                self.log_message("没有找到本地文件夹")
                return False
        except Exception as e:
            self.status = f"SVN更新失败: {e}"
            self.log_message(f"{self.status}")
            return False
    
    def clean_svn(self):
        """清理SVN"""
        try:
            self.log_message(f"正在清理: {self.local_path}")
            
           
            result = subprocess.run(['svn', 'cleanup', self.local_path], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                self.log_message("清理成功")
                return True
            else:
                self.log_message(f"清理失败: {result.stderr}")
                return False
        except subprocess.TimeoutExpired:
            self.log_message("清理超时")
            return False
        except Exception as e:
            self.log_message(f"清理失败: {e}")
            return False  
    
    def start_unity(self):
        """用exe脚本启动unity编辑器"""
         
        self.log_message("正在启动Unity编辑器")
        try:
            self.log_message("正在启动unity编辑器")
            if not self.unity_exe_path:
                 
                self.log_message("启动失败: 未设置Unity启动脚本路径")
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
                self.log_message( "Unity启动成功")
                return True
            else:
                self.log_message( "Unity启动失败")
                return False
        except Exception as e:
            self.log_message(f"启动失败: {e}")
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
        if not self.auto_pulling:
            self.log_message("自动拉取已关闭")
            return
        
        schedule.clear()
        if self.auto_pull_time:
            self.log_message(f"定时拉取启动，时间: {self.auto_pull_time}")
            schedule.every().day.at(self.auto_pull_time).do(self.update_svn)
            
            while self.auto_pulling:
                schedule.run_pending()
                time.sleep(10)
            self.log_message("自动拉取已停止")
    
    def start_auto_pull(self):
        """开始自动拉取"""
        if self.auto_pulling:
            self.log_message("自动拉取已经在运行中")
            return
        if not self.auto_pull_time:
            self.log_message("未设置时间")
            return
        self.auto_pulling = True
        
        self.log_message( "自动拉取已开启")
        
        
        self.auto_pull_thread = threading.Thread(target=self.auto_pull, daemon=True).start()
        self.log_message("自动拉取线程已启动")
    
    def stop_auto_pull(self):
        """停止自动拉取"""
        if not self.auto_pulling:
            self.log_message("自动拉取未在运行")
            return
            
        self.auto_pulling = False
        
        self.log_message( "自动拉取已关闭")
        
        schedule.clear()

        if self.auto_pull_thread and self.auto_pull_thread.is_alive():
            self.auto_pull_thread.join()
            self.log_message("自动拉取线程已停止")
    
    def save_project_list(self):
        """保存项目列表"""
        try:
            if not os.path.exists("SaveData"):
                    os.makedirs("SaveData")
            file = os.path.join("SaveData","Project_List.json")
            with open(file,"w",encoding="UTF-8") as f:
                json.dump(self.project,f,ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            self.log_message(f"{e}")
            return False
    def load_project_list(self):
        """读取项目列表"""
        try:
            if not os.path.exists("SaveData"):
                    os.makedirs("SaveData")
            file = os.path.join("SaveData","Project_List.json")
            if os.path.exists(file):
                with open(file,"r",encoding="UTF-8") as f:
                    self.project = json.load(f)
                if self.project:
                    current_name = list(self.project.keys())
                    self.current_project = current_name[0]
            else:
                self.project = {}
            return True
        except Exception as e:
            self.log_message(f"{e}")
            return False
    
    def create_project(self,name):
        """创建项目"""
        if name in self.project:
            return False 
        self.project[name] = {
            
            "local_path":"",
            "project_path":"",
            "unity_exe_path":"", 
            "unity_args": "",
            "unity_log_path":"", 
            "auto_pull_time":""
        }
        self.save_project_list()
        self.load_project_list()
        self.current_project = name
        self.load_current_project()
        self.log_message(f"已创建{name}")
        return True


    def get_project_list_name(self):
        """获取所有项目名称"""
        return list(self.project.keys())
    
    def load_current_project(self):
        """加载当前项目数据"""
        if self.project: 
            data = self.project[self.current_project]
            self.local_path = data.get("local_path", "")
            self.project_path = data.get("project_path", "")
            self.unity_exe_path = data.get("unity_exe_path", "")
            self.unity_args = data.get("unity_args", "")
            self.unity_log_path = data.get("unity_log_path", "")
            self.auto_pull_time = data.get("auto_pull_time", "")
            return data

    def save_current_project(self):
        """保存当前项目数据"""
        data = self.project[self.current_project]
        data["local_path"] = self.local_path
        data["project_path"] = self.project_path
        data["unity_exe_path"] = self.unity_exe_path
        data["unity_args"] = self.unity_args
        data["unity_log_path"] = self.unity_log_path
        data["auto_pull_time"] = self.auto_pull_time
        
        self.save_project_list()
        self.log_message("数据已保存")

    def switch_project(self,name):
        """切换项目"""
        if self.current_project != name:
            self.save_current_project()
        self.current_project = name
        self.load_current_project()
        self.log_message(f'已切换到"{name}"数据')
    
    def delete_project(self):
        old_name = self.current_project
        current_name = list(self.project.keys())
        for i in current_name:
            if i != old_name:
                self.current_project = i
            break    
        del self.project[old_name]
        self.save_project_list()
        self.load_project_list()
        self.load_current_project()
        self.log_message(f"已删除{old_name}")
        

        
       
    