# svn_gui.py (修改后)
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox
import pystray
from PIL import Image, ImageDraw, ImageTk
import threading

from svn_data import GuiData
from svn_controll import SVNController  # 导入控制器


class SVNToolGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SVN工具")
        self.root.geometry("600x600")

        # 初始化控制器
        self.controller = SVNController(log_callback=self.log_message)

        # 设置关闭按钮行为为最小化到系统托盘
        self.root.protocol("WM_DELETE_WINDOW", self.minimize_to_tray)

        # 存储路径变量
        self.gui_data = GuiData()

        # 图标

        image = Image.open("images/tupian.jpg")
        photo = ImageTk.PhotoImage(image)
        self.root.iconphoto(True, photo)

        # 托盘图标
        self.tray_icon = None

        # 创建界面
        self.create_widgets()

        # 项目列表
        self.update_project_combo()

    def create_widgets(self):
        """创建界面组件"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(main_frame, text="SVN工具", font=16)
        title_label.pack(pady=10)

        # 项目选择
        project_frame = ttk.LabelFrame(main_frame, text="项目选择", padding="10")
        project_frame.pack(fill=tk.X, pady=5)

        self.create_project_selector(project_frame)

        # SVN目录选择
        svn_frame = ttk.LabelFrame(main_frame, text="SVN目录设置", padding="10")
        svn_frame.pack(fill=tk.X, pady=5)

        self.create_directory_selector(
            svn_frame, "SVN工作目录:", self.gui_data.svn_path, self.select_svn_path
        )
        self.create_directory_selector(
            svn_frame,
            "项目工程路径:",
            self.gui_data.project_path,
            self.select_project_path,
        )

        # Unity目录选择
        unity_frame = ttk.LabelFrame(main_frame, text="Unity设置", padding="10")
        unity_frame.pack(fill=tk.X, pady=5)

        self.create_directory_selector(
            unity_frame,
            "Unity执行文件:",
            self.gui_data.unity_path,
            self.select_unity_exe,
        )
        self.create_directory_selector(
            unity_frame, "日志文件路径:", self.gui_data.log_path, self.select_log_file
        )

        # 参数
        args_frame = ttk.Frame(unity_frame)
        args_frame.pack(fill=tk.X, pady=2)

        args_label = ttk.Label(args_frame, text="Unity参数:", width=15)
        args_label.pack(side=tk.LEFT, padx=(0, 10))

        args_entry = ttk.Entry(
            args_frame, textvariable=self.gui_data.unity_args, width=50
        )
        args_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # 操作按钮区域
        button_frame = ttk.LabelFrame(main_frame, text="操作", padding="10")
        button_frame.pack(fill=tk.X, pady=5)

        # 创建操作按钮
        self.create_operation_buttons(button_frame)

        # 状态显示区域
        status_frame = ttk.LabelFrame(main_frame, text="状态", padding="10")
        status_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        self.status_text = tk.Text(status_frame, height=10, wrap=tk.WORD)
        self.status_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def create_directory_selector(self, parent, label_text, stringvar, command):
        """创建目录选择器组件"""
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=2)

        label = ttk.Label(frame, text=label_text, width=15)
        label.pack(side=tk.LEFT, padx=(0, 10))

        entry = ttk.Entry(frame, textvariable=stringvar, width=50)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        browse_btn = ttk.Button(frame, text="浏览", command=command)
        browse_btn.pack(side=tk.RIGHT)

    def create_operation_buttons(self, parent):
        """创建操作按钮"""
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X)

        # 第一行：主要操作按钮
        top_button_frame = ttk.Frame(button_frame)
        top_button_frame.pack(fill=tk.X, pady=2)

        # 手动拉取按钮
        manual_pull_btn = ttk.Button(
            top_button_frame,
            text="立即拉取",
            command=self.controller.update_svn,  # 直接调用控制器方法
            width=12,
        )
        manual_pull_btn.pack(side=tk.LEFT, padx=5)

        # 自动拉取按钮
        auto_pull_btn = ttk.Button(
            top_button_frame,
            text="自动拉取",
            command=self.controller.start_auto_pull,
            width=12,
        )
        auto_pull_btn.pack(side=tk.LEFT, padx=5)

        # 停止拉取按钮
        stop_pull_btn = ttk.Button(
            top_button_frame,
            text="停止拉取",
            command=self.controller.stop_auto_pull,
            width=12,
        )
        stop_pull_btn.pack(side=tk.LEFT, padx=5)

        # 右侧时间设置区域
        right_time_frame = ttk.Frame(top_button_frame)
        right_time_frame.pack(side=tk.RIGHT)

        # 时间选择标签
        time_label = ttk.Label(right_time_frame, text="自动拉取时间:")
        time_label.pack(side=tk.LEFT, padx=(10, 5))

        # 时间选择下拉框
        project_combo = ttk.Combobox(
            right_time_frame,
            textvariable=self.gui_data.auto_pull_time,
            values=self.generate_time_options(),
            width=8,
            state="readonly",
        )
        project_combo.pack(side=tk.LEFT, padx=(0, 5))

        # 设置时间按钮
        set_time_btn = ttk.Button(
            right_time_frame, text="设置时间", command=self.set_auto_pull_time, width=8
        )
        set_time_btn.pack(side=tk.LEFT)

        # 第二行：设置按钮
        bottom_button_frame = ttk.Frame(button_frame)
        bottom_button_frame.pack(fill=tk.X, pady=2)

        # 保存设置按钮
        save_setting_btn = ttk.Button(
            bottom_button_frame,
            text="保存设置",
            command=self.controller.save_project,
            width=12,
        )
        save_setting_btn.pack(side=tk.LEFT, padx=5)

    def create_project_selector(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, padx=5)

        label = ttk.Label(frame, text="项目选择", width=15)
        label.pack(side=tk.LEFT)

        # 项目选择器
        self.project_combo = ttk.Combobox(
            frame, textvariable=self.gui_data.current_project, width=8, state="readonly"
        )
        self.project_combo.pack(side=tk.LEFT, padx=(0, 5))
        self.project_combo.bind("<<ComboboxSelected>>", self.on_project_selected)

        # 创建新项目按钮
        new_project_button = ttk.Button(
            frame, text="新建项目", command=self.create_project_name, width=12
        )
        new_project_button.pack(side=tk.LEFT, padx=5)

        # 删除项目
        delete_project_button = ttk.Button(
            frame, text="删除项目", command=self.delete_project, width=12
        )
        delete_project_button.pack(side=tk.LEFT, padx=5)

    def generate_time_options(self):
        """生成时间选项列表"""
        times = []
        for hour in range(0, 24):
            for minute in [0, 30]:
                time = f"{hour:02d}:{minute:02d}"
                times.append(time)
        return times

    def set_auto_pull_time(self):
        """设置自动拉取时间"""
        auto_time = self.gui_data.auto_pull_time.get()
        self.controller.set_auto_pull_time(auto_time)

    # 文件选择方法
    def select_svn_path(self):
        """选择SVN目录"""
        file_path = filedialog.askdirectory(title="选择SVN工作目录")
        if file_path:
            self.gui_data.svn_path.set(file_path)
            self.controller.set_svn_path(file_path)

    def select_project_path(self):
        """选择项目工程目录"""
        file_path = filedialog.askdirectory(title="选择项目工程目录")
        if file_path:
            self.gui_data.project_path.set(file_path)
            self.controller.set_project_path(file_path)

    def select_unity_exe(self):
        """选择Unity执行文件"""
        file_path = filedialog.askopenfilename(title="选择Unity执行文件")
        if file_path:
            self.gui_data.unity_path.set(file_path)
            self.controller.set_unity_exe_path(file_path)

    def select_log_file(self):
        """选择日志文件路径"""
        file_path = filedialog.asksaveasfilename(title="选择日志文件保存路径")
        if file_path:
            self.gui_data.log_path.set(file_path)
            self.controller.set_unity_log_path(file_path)

    # 项目相关方法
    def create_project_name(self):
        """创建新项目"""
        project_name = simpledialog.askstring("新建项目", "请输入项目名称：")
        if project_name:
            success = self.controller.create_project(project_name)
            if success:
                self.update_project_combo()
            else:
                messagebox.showwarning("警告", "列表已存在该项目")
        else:
            messagebox.showwarning("警告", "项目不能为空")

    def delete_project(self):
        """删除项目"""
        self.controller.delete_project()
        self.gui_data.current_project.set(self.controller.get_current_project())
        self.update_project_combo()
        self.controller.update_gui_data()

    def on_project_selected(self, event):
        """项目选择事件"""
        project = self.gui_data.current_project.get()
        self.controller.switch_project(project)
        self.controller.save_project()  # 保存当前项目设置
        self.controller.update_gui_data()

    def update_project_combo(self):
        """更新项目下拉框"""
        projects = self.controller.get_project_list()
        self.project_combo["values"] = projects
        self.gui_data.current_project.set(self.controller.get_current_project())
        self.controller.update_gui_data()

    # 系统托盘相关方法
    def create_tray_icon(self):
        """创建系统托盘图标"""
        try:
            image = Image.open("images/tubiao.png")
        except Exception as e:
            self.log_message(f"无法加载图标文件，使用默认图标: {e}")
            image = Image.new("RGB", (64, 64), color="blue")
            draw = ImageDraw.Draw(image)
            draw.text((20, 20), "SVN", fill="white")

        # 创建托盘菜单
        menu = pystray.Menu(
            pystray.MenuItem("显示", self.show_window),
            pystray.MenuItem("退出", self.quit_application),
        )

        # 创建托盘图标
        self.tray_icon = pystray.Icon("svn_tool", image, "SVN工具", menu)

        # 在新线程中运行托盘图标
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def minimize_to_tray(self):
        """最小化到系统托盘"""
        self.root.withdraw()  # 隐藏主窗口
        if not self.tray_icon:
            self.create_tray_icon()

    def show_window(self):
        """从系统托盘显示主窗口"""
        self.root.after(0, self.root.deiconify)
        self.log_message("应用程序窗口已显示")

    def quit_application(self):
        """完全退出应用程序"""
        self.log_message("正在退出应用程序...")
        # 停止托盘图标
        if self.tray_icon:
            self.tray_icon.stop()
        # 退出应用程序
        self.root.quit()
        self.root.destroy()

    def log_message(self, message):
        """添加日志消息"""
        self.status_text.insert(tk.END, f"{message}\n")
        self.status_text.see(tk.END)
        self.root.update_idletasks()

    def run(self):
        """运行应用程序"""
        self.root.mainloop()
