import tkinter as tk
from tkinter import ttk, filedialog
import os

class SVNToolGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SVN工具")
        self.root.geometry("600x400")
        
        # 存储路径变量
        self.svn_path = tk.StringVar()
        self.unity_path = tk.StringVar()
        self.log_path = tk.StringVar()
        
        # 创建界面
        self.create_widgets()
        
    def create_widgets(self):
        """创建界面组件"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(main_frame, text="SVN工具", font=(16, "bold"))
        title_label.pack(pady=10)
        
        # SVN目录选择
        svn_frame = ttk.LabelFrame(main_frame, text="SVN目录设置", padding="10")
        svn_frame.pack(fill=tk.X, pady=5)
        
        self.create_directory_selector(svn_frame, "SVN工作目录:", self.svn_path, self.select_svn_directory)
        
        # Unity目录选择
        unity_frame = ttk.LabelFrame(main_frame, text="Unity设置", padding="10")
        unity_frame.pack(fill=tk.X, pady=5)
        
        self.create_directory_selector(unity_frame, "Unity执行文件:", self.unity_path, self.select_unity_exe)
        self.create_directory_selector(unity_frame, "日志文件路径:", self.log_path, self.select_log_file)
        
        # 状态显示区域
        status_frame = ttk.LabelFrame(main_frame, text="状态", padding="10")
        status_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.status_text = tk.Text(status_frame, height=10, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(status_frame, orient=tk.VERTICAL, command=self.status_text.yview)
        self.status_text.configure(yscrollcommand=scrollbar.set)
        
        self.status_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_directory_selector(self, parent, label_text, variable, command):
        """创建目录选择器组件"""
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=2)
        
        label = ttk.Label(frame, text=label_text, width=15)
        label.pack(side=tk.LEFT, padx=(0, 10))
        
        entry = ttk.Entry(frame, textvariable=variable, width=50)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_btn = ttk.Button(frame, text="浏览", command=command)
        browse_btn.pack(side=tk.RIGHT)
    
    def select_svn_directory(self):
        """选择SVN目录"""
        directory = filedialog.askdirectory(title="选择SVN工作目录")
        if directory:
            self.svn_path.set(directory)
            self.log_message(f"已设置SVN目录: {directory}")
    
    def select_unity_exe(self):
        """选择Unity执行文件"""
        file_path = filedialog.askopenfilename(
            title="选择Unity执行文件",
            
        )
        if file_path:
            self.unity_path.set(file_path)
            self.log_message(f"已设置Unity执行文件: {file_path}")
    
    def select_log_file(self):
        """选择日志文件路径"""
        file_path = filedialog.asksaveasfilename(
            title="选择日志文件保存路径"

        )
        if file_path:
            self.log_path.set(file_path)
            self.log_message(f"已设置日志文件路径: {file_path}")
    
    def log_message(self, message):
        """添加日志消息"""
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.root.update_idletasks()
    
    def run(self):
        """运行应用程序"""
        self.root.mainloop()

if __name__ == "__main__":
    app = SVNToolGUI()
    app.run()