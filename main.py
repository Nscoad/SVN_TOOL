import pysvn
import os
import schedule
import time
import threading
import subprocess

class SVNTool:
    def __init__(self,local_path='', unity_exe_path='',unity_log_path=''):
        self.svn_client = pysvn.Client()
        self.local_path = local_path #本地目录路径
        self.unity_exe_path = unity_exe_path #unity路径
        self.unity_args = "" #添加命令行参数
        self.unity_log_path = unity_log_path #设置unity日志路径
        self.auto_pulling = False #自动拉取开关
        self.auto_pull_time = '02:00'  # 默认自动拉取时间
        self.status = "等待中"  # 运行状态
        self.auto_pull_thread = None  # 自动拉取线程
    
   
    def set_local_path(self, local_path):
        """设置本地路径"""
        self.local_path = local_path
        print(f"已设置本地路径: {local_path}")
    
    def set_unity_exe_path(self, unity_exe_path):
        """设置Unity启动脚本路径"""
        self.unity_exe_path = unity_exe_path
        print(f"已设置Unity启动脚本路径: {unity_exe_path}")
    
    def set_auto_pull_time(self, time_str):
        """设置自动拉取时间"""
        self.auto_pull_time = time_str
        print(f"已设置自动拉取时间: {time_str}")
    
    def set_unity_args(self,unity_args):
        """设置命令行参数"""
        self.unity_args = unity_args
        print(f"已设置命令行参数{unity_args}")

    def set_unity_log_path(self,unity_log_path):
        """设置unity日志路径"""
        self.unity_log_path = unity_log_path
        print(f"已设置unity日志路径:{self.unity_log_path}")

    def update_svn(self):
        """更新SVN代码"""
        self.status = "正在更新SVN代码"
        print(f"{self.status}")
        try:
            if os.path.exists(self.local_path):
                clean = self.clean_svn()
                if not clean:
                    return False
                print("找到本地文件夹,正在更新SVN到本地")
                self.svn_client.update(self.local_path)
                self.status = "SVN更新成功"
                print(f"{self.status}")
                return True
            else:
                print("没有找到本地文件夹")
                return False
        except Exception as e:
            self.status = f"SVN更新失败: {e}"
            print(f"{self.status}")
            return False
    
    def clean_svn(self):
        """清理SVN"""
        try:
            print(f"正在清理: {self.local_path}")
            self.svn_client.cleanup(self.local_path)
            print("清理成功")
            return True
        except Exception as e:
            print(f"清理失败: {e}")
            return False  
    
    def start_unity(self):
        """用exe脚本启动unity编辑器"""
        self.status = "正在启动Unity编辑器"
        print(f"{self.status}")
        try:
            print("正在启动unity编辑器")
            if not self.unity_exe_path:
                self.status = "启动失败: 未设置Unity启动脚本路径"
                print(f"{self.status}")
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
            print(f"执行命令{command}")
                
            result = subprocess.run(command,shell=True,capture_output=True, text=True)

            log_result = self.analyze_unity_log(result)

            if log_result:
                self.status = "Unity启动成功"
                print(f"{self.status}")
                return True
            else:
                self.status = "Unity启动失败"
                print(f"{self.status}")
                return False
        except Exception as e:
            self.status = f"启动失败: {e}"
            print(f"{self.status}")
            return False
    
    def analyze_unity_log(self,log_result):
        """分析Unity日志"""
        result = True
        error_list = ['error', 'exception', 'failed', 'failure']
        #检测返回码
        if log_result.returncode != 0 :
            print(f"Unity退出码:{log_result.returncode}")
            result = False
        #检查错误输出
        if os.path.exists(self.unity_log_path):
            try:
                with open(self.unity_log_path, 'r', encoding='utf-8') as f:
                    log_data = f.read()
                    
                lines = log_data.split('\n')
                error_lines = []
                for i, line in range(len(lines)):
                    line = lines[i]
                    line_lower = line.lower()
                    for i in error_list:
                        if i in line_lower:
                            error_lines.append(f"{line}")
                if error_lines:
                    return False   
            except Exception as e:
                print(f"读取编译日志失败: {e}")
            
        return result


        

    def auto_pull(self):
        """定时拉取"""
        if not self.auto_pulling:
            print("自动拉取已关闭")
            return
        
        schedule.clear()

        print(f"定时拉取启动，时间: {self.auto_pull_time}")
        schedule.every().day.at(self.auto_pull_time).do(self.update_svn)
        
        while self.auto_pulling:
            schedule.run_pending()
            time.sleep(10)
        
        print("自动拉取已停止")
    
    def start_auto_pull(self):
        """开始自动拉取"""
        if self.auto_pulling:
            print("自动拉取已经在运行中")
            return
        
        self.auto_pulling = True
        self.status = "自动拉取已开启"
        print(f"{self.status}")
        
        
        self.auto_pull_thread = threading.Thread(target=self.auto_pull, daemon=True)
        self.auto_pull_thread.start()
        print("自动拉取线程已启动")
    
    def stop_auto_pull(self):
        """停止自动拉取"""
        if not self.auto_pulling:
            print("自动拉取未在运行")
            return
            
        self.auto_pulling = False
        self.status = "自动拉取已关闭"
        print(f"{self.status}")
        
        schedule.clear()

        if self.auto_pull_thread and self.auto_pull_thread.is_alive():
            self.auto_pull_thread.join()
            print("自动拉取线程已停止")
    
   

def main():
    
    tool = SVNTool()

    tool.set_local_path("adadad")
    tool.set_unity_exe_path("asdasd")
   
    tool.set_auto_pull_time("02:00")
    
   

    tool.update_svn()
    
    tool.start_auto_pull()
    
    # tool.stop_auto_pull()
    

if __name__ == '__main__':
    main()