"""
副业项目管理工具 - 主程序
"""
import customtkinter as ctk
from database import Database
from ui.dashboard import DashboardFrame
from ui.projects import ProjectsFrame
from ui.statistics import StatisticsFrame
from ui.settings import SettingsFrame

# 设置主题
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class MoneyApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 初始化数据库
        self.db = Database()
        
        # 窗口配置
        self.title("副业项目管理工具")
        self.geometry("1200x700")
        self.minsize(1000, 600)
        
        # 创建主布局
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # 创建侧边栏
        self.create_sidebar()
        
        # 创建主内容区
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # 当前显示的页面
        self.current_frame = None
        
        # 默认显示项目管理
        self.show_projects()
    
    def create_sidebar(self):
        """创建侧边栏"""
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)
        
        # Logo/标题
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="💰 副业管理",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))
        
        # 导航按钮
        self.btn_projects = ctk.CTkButton(
            self.sidebar,
            text="📁 项目管理",
            command=self.show_projects,
            anchor="w",
            height=40
        )
        self.btn_projects.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.btn_dashboard = ctk.CTkButton(
            self.sidebar,
            text="📊 仪表盘",
            command=self.show_dashboard,
            anchor="w",
            height=40
        )
        self.btn_dashboard.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        self.btn_statistics = ctk.CTkButton(
            self.sidebar,
            text="📈 数据统计",
            command=self.show_statistics,
            anchor="w",
            height=40
        )
        self.btn_statistics.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        
        self.btn_settings = ctk.CTkButton(
            self.sidebar,
            text="⚙️ 设置",
            command=self.show_settings,
            anchor="w",
            height=40
        )
        self.btn_settings.grid(row=4, column=0, padx=20, pady=10, sticky="ew")
        
        # 版本信息
        self.version_label = ctk.CTkLabel(
            self.sidebar,
            text="v1.0.0",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.version_label.grid(row=6, column=0, padx=20, pady=(0, 20))
    
    def clear_main_frame(self):
        """清空主内容区"""
        if self.current_frame:
            self.current_frame.destroy()
            self.current_frame = None
    
    def show_dashboard(self):
        """显示仪表盘"""
        self.clear_main_frame()
        self.current_frame = DashboardFrame(self.main_frame, self.db, self)
        self.current_frame.grid(row=0, column=0, sticky="nsew")
        self.highlight_button(self.btn_dashboard)
    
    def show_projects(self):
        """显示项目管理"""
        self.clear_main_frame()
        self.current_frame = ProjectsFrame(self.main_frame, self.db, self)
        self.current_frame.grid(row=0, column=0, sticky="nsew")
        self.highlight_button(self.btn_projects)
    
    def show_statistics(self):
        """显示数据统计"""
        self.clear_main_frame()
        self.current_frame = StatisticsFrame(self.main_frame, self.db, self)
        self.current_frame.grid(row=0, column=0, sticky="nsew")
        self.highlight_button(self.btn_statistics)
    
    def show_settings(self):
        """显示设置"""
        self.clear_main_frame()
        self.current_frame = SettingsFrame(self.main_frame, self.db, self)
        self.current_frame.grid(row=0, column=0, sticky="nsew")
        self.highlight_button(self.btn_settings)
    
    def highlight_button(self, button):
        """高亮当前选中的按钮"""
        # 重置所有按钮
        for btn in [self.btn_projects, self.btn_dashboard, self.btn_statistics, self.btn_settings]:
            btn.configure(fg_color=["#3B8ED0", "#1F6AA5"])
        
        # 高亮当前按钮
        button.configure(fg_color=["#36719F", "#144870"])
    
    def refresh_current_view(self):
        """刷新当前视图"""
        if isinstance(self.current_frame, DashboardFrame):
            self.show_dashboard()
        elif isinstance(self.current_frame, ProjectsFrame):
            self.show_projects()
        elif isinstance(self.current_frame, StatisticsFrame):
            self.show_statistics()

if __name__ == "__main__":
    app = MoneyApp()
    app.mainloop()

