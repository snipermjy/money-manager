"""
仪表盘页面
"""
import customtkinter as ctk
from utils import format_currency, get_project_status_name

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.app = app
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            self,
            text="📊 仪表盘",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.grid(row=0, column=0, padx=20, pady=20, sticky="w")
        
        # 创建滚动框架
        scroll_frame = ctk.CTkScrollableFrame(self)
        scroll_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        scroll_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # 获取统计数据
        stats = self.db.get_all_projects_statistics()
        
        # 总体统计卡片
        self.create_stat_card(
            scroll_frame,
            "总投入",
            format_currency(stats['total_expense']),
            "🔴",
            0, 0
        )
        
        self.create_stat_card(
            scroll_frame,
            "总收入",
            format_currency(stats['total_income']),
            "🟢",
            0, 1
        )
        
        self.create_stat_card(
            scroll_frame,
            "净利润",
            format_currency(stats['total_profit']),
            "💰",
            0, 2
        )
        
        self.create_stat_card(
            scroll_frame,
            "活跃项目",
            f"{stats['active_projects']} 个",
            "📁",
            1, 0
        )
        
        self.create_stat_card(
            scroll_frame,
            "投资回报率",
            f"{stats['roi']:.2f}%",
            "📈",
            1, 1
        )
        
        # 项目列表
        projects_label = ctk.CTkLabel(
            scroll_frame,
            text="项目概览",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        projects_label.grid(row=2, column=0, columnspan=3, padx=10, pady=(30, 10), sticky="w")
        
        # 项目列表框架
        projects_frame = ctk.CTkFrame(scroll_frame)
        projects_frame.grid(row=3, column=0, columnspan=3, sticky="ew", padx=10, pady=(0, 10))
        projects_frame.grid_columnconfigure(0, weight=1)
        
        if stats['projects']:
            # 表头
            header_frame = ctk.CTkFrame(projects_frame, fg_color=("gray85", "gray20"))
            header_frame.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
            header_frame.grid_columnconfigure(0, weight=1, minsize=200)
            header_frame.grid_columnconfigure(1, weight=0, minsize=130)
            header_frame.grid_columnconfigure(2, weight=0, minsize=130)
            header_frame.grid_columnconfigure(3, weight=0, minsize=130)
            header_frame.grid_columnconfigure(4, weight=0, minsize=120)
            
            headers = ["项目名称", "总投入", "总收入", "净利润", "ROI"]
            aligns = ["w", "e", "e", "e", "e"]
            for i, header in enumerate(headers):
                label = ctk.CTkLabel(
                    header_frame,
                    text=header,
                    font=ctk.CTkFont(size=13, weight="bold"),
                    anchor=aligns[i]
                )
                label.grid(row=0, column=i, padx=15, pady=12, sticky=aligns[i])
            
            # 项目数据
            for idx, project in enumerate(stats['projects'][:10]):  # 最多显示10个
                row_frame = ctk.CTkFrame(projects_frame, fg_color="transparent")
                row_frame.grid(row=idx+1, column=0, sticky="ew", padx=2, pady=1)
                row_frame.grid_columnconfigure(0, weight=1, minsize=200)
                row_frame.grid_columnconfigure(1, weight=0, minsize=130)
                row_frame.grid_columnconfigure(2, weight=0, minsize=130)
                row_frame.grid_columnconfigure(3, weight=0, minsize=130)
                row_frame.grid_columnconfigure(4, weight=0, minsize=120)
                
                # 项目名称
                name_label = ctk.CTkLabel(
                    row_frame,
                    text=project['project_name'],
                    anchor="w"
                )
                name_label.grid(row=0, column=0, padx=15, pady=8, sticky="w")
                
                # 总投入
                expense_label = ctk.CTkLabel(
                    row_frame,
                    text=format_currency(project['total_expense']),
                    anchor="e"
                )
                expense_label.grid(row=0, column=1, padx=15, pady=8, sticky="e")
                
                # 总收入
                income_label = ctk.CTkLabel(
                    row_frame,
                    text=format_currency(project['total_income']),
                    anchor="e"
                )
                income_label.grid(row=0, column=2, padx=15, pady=8, sticky="e")
                
                # 净利润
                profit_color = "green" if project['total_profit'] >= 0 else "red"
                profit_label = ctk.CTkLabel(
                    row_frame,
                    text=format_currency(project['total_profit']),
                    text_color=profit_color,
                    anchor="e"
                )
                profit_label.grid(row=0, column=3, padx=15, pady=8, sticky="e")
                
                # ROI
                roi_label = ctk.CTkLabel(
                    row_frame,
                    text=f"{project['roi']:.2f}%",
                    anchor="e"
                )
                roi_label.grid(row=0, column=4, padx=15, pady=8, sticky="e")
        else:
            # 空状态
            empty_container = ctk.CTkFrame(projects_frame, fg_color="transparent")
            empty_container.grid(row=0, column=0, pady=40)
            
            ctk.CTkLabel(
                empty_container,
                text="📊",
                font=ctk.CTkFont(size=48)
            ).pack(pady=(0, 10))
            
            ctk.CTkLabel(
                empty_container,
                text="暂无项目数据",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="gray"
            ).pack(pady=(0, 5))
            
            ctk.CTkLabel(
                empty_container,
                text="点击左侧「项目管理」开始创建第一个项目",
                font=ctk.CTkFont(size=12),
                text_color="gray"
            ).pack()
    
    def create_stat_card(self, parent, title, value, icon, row, col):
        """创建统计卡片"""
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="ew")
        
        # Icon
        icon_label = ctk.CTkLabel(
            card,
            text=icon,
            font=ctk.CTkFont(size=32)
        )
        icon_label.grid(row=0, column=0, padx=(20, 10), pady=20, sticky="w")
        
        # 文本容器
        text_frame = ctk.CTkFrame(card, fg_color="transparent")
        text_frame.grid(row=0, column=1, padx=(0, 20), pady=20, sticky="w")
        
        # 标题
        title_label = ctk.CTkLabel(
            text_frame,
            text=title,
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        title_label.grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        # 值
        value_label = ctk.CTkLabel(
            text_frame,
            text=value,
            font=ctk.CTkFont(size=20, weight="bold")
        )
        value_label.grid(row=1, column=0, sticky="w", pady=(5, 0))

