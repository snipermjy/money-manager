"""
数据统计页面
"""
import customtkinter as ctk
from utils import format_currency
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib
matplotlib.use('TkAgg')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

class StatisticsFrame(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.app = app
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            self,
            text="📈 数据统计",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.grid(row=0, column=0, padx=20, pady=20, sticky="w")
        
        # 时间段选择
        period_frame = ctk.CTkFrame(self, fg_color="transparent")
        period_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 10))
        
        ctk.CTkLabel(
            period_frame,
            text="统计周期：",
            font=ctk.CTkFont(size=14)
        ).pack(side="left", padx=(0, 10))
        
        self.period_var = ctk.StringVar(value="month")
        
        periods = [
            ("月度", "month"),
            ("季度", "quarter"),
            ("年度", "year")
        ]
        
        for text, value in periods:
            ctk.CTkRadioButton(
                period_frame,
                text=text,
                variable=self.period_var,
                value=value,
                command=self.refresh_statistics
            ).pack(side="left", padx=10)
        
        # 创建滚动框架
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.scroll_frame.grid_columnconfigure(0, weight=1)
        
        # 加载统计数据
        self.refresh_statistics()
    
    def refresh_statistics(self):
        """刷新统计数据"""
        # 清空
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        period = self.period_var.get()
        stats_data = self.db.get_time_based_statistics(period)
        
        if not stats_data:
            empty_container = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            empty_container.grid(row=0, column=0, pady=100)
            
            ctk.CTkLabel(
                empty_container,
                text="📈",
                font=ctk.CTkFont(size=64)
            ).pack(pady=(0, 20))
            
            ctk.CTkLabel(
                empty_container,
                text="暂无统计数据",
                font=ctk.CTkFont(size=20, weight="bold"),
                text_color="gray"
            ).pack(pady=(0, 10))
            
            ctk.CTkLabel(
                empty_container,
                text="创建项目并记录收支后，这里将显示统计数据",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            ).pack()
            return
        
        # 图表
        self.create_chart(self.scroll_frame, stats_data, period)
        
        # 数据表格
        self.create_table(self.scroll_frame, stats_data, period)
    
    def create_chart(self, parent, data, period):
        """创建图表"""
        chart_frame = ctk.CTkFrame(parent, corner_radius=10)
        chart_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20), padx=10)
        
        # 准备数据
        periods = [item['period'] for item in data]
        expenses = [item['expense'] for item in data]
        incomes = [item['income'] for item in data]
        profits = [item['profit'] for item in data]
        
        # 创建图表
        fig = Figure(figsize=(11, 5.5), dpi=100)
        fig.patch.set_facecolor('#F8F9FA')
        ax = fig.add_subplot(111)
        ax.set_facecolor('white')
        
        x = range(len(periods))
        width = 0.22
        
        # 简洁配色
        colors = {
            'expense': '#E74C3C',  # 红色-支出
            'income': '#2ECC71',   # 绿色-收入
            'profit': '#3498DB'    # 蓝色-利润
        }
        
        # 绘制柱状图
        bars1 = ax.bar([i - width for i in x], expenses, width, 
                       label='支出', color=colors['expense'], alpha=0.85)
        bars2 = ax.bar(x, incomes, width, 
                       label='收入', color=colors['income'], alpha=0.85)
        bars3 = ax.bar([i + width for i in x], profits, width, 
                       label='利润', color=colors['profit'], alpha=0.85)
        
        # 添加数值标签 - 简洁版
        def add_labels(bars, color):
            for bar in bars:
                height = bar.get_height()
                if abs(height) > 0:
                    # 金额格式化
                    if abs(height) >= 10000:
                        label = f'{height/10000:.1f}万'
                    elif abs(height) >= 1000:
                        label = f'{height/1000:.1f}k'
                    else:
                        label = f'{height:.0f}'
                    
                    # 标签位置
                    y_offset = 5 if height >= 0 else -5
                    va = 'bottom' if height >= 0 else 'top'
                    
                    ax.text(bar.get_x() + bar.get_width()/2., height + y_offset,
                           label, ha='center', va=va, 
                           fontsize=10, color=color, fontweight='600')
        
        add_labels(bars1, colors['expense'])
        add_labels(bars2, colors['income'])
        add_labels(bars3, colors['profit'])
        
        # 标题和标签
        period_names = {'month': '月度', 'quarter': '季度', 'year': '年度'}
        ax.set_title('收支统计', fontsize=15, fontweight='600', 
                    color='#2C3E50', pad=15, loc='left')
        ax.set_ylabel('金额 (元)', fontsize=11, color='#5D6D7E')
        
        # X轴
        ax.set_xticks(x)
        ax.set_xticklabels(periods, fontsize=11, color='#34495E')
        
        # 图例
        ax.legend(loc='upper right', frameon=False, fontsize=10.5)
        
        # 网格和边框
        ax.grid(axis='y', alpha=0.15, linestyle='-', linewidth=0.5)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#BDC3C7')
        ax.spines['bottom'].set_color('#BDC3C7')
        ax.tick_params(colors='#7F8C8D', length=4)
        
        # 调整布局
        fig.tight_layout(pad=1.5)
        
        # 嵌入
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
    
    def create_table(self, parent, data, period):
        """创建数据表格"""
        table_label = ctk.CTkLabel(
            parent,
            text="详细数据",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        table_label.grid(row=1, column=0, sticky="w", padx=10, pady=(20, 10))
        
        table_frame = ctk.CTkFrame(parent, corner_radius=10)
        table_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        table_frame.grid_columnconfigure(0, weight=1)
        
        # 表头
        header = ctk.CTkFrame(table_frame, fg_color=("gray85", "gray20"))
        header.grid(row=0, column=0, sticky="ew", padx=2, pady=2)
        header.grid_columnconfigure(0, weight=0, minsize=150)
        header.grid_columnconfigure(1, weight=1, minsize=150)
        header.grid_columnconfigure(2, weight=1, minsize=150)
        header.grid_columnconfigure(3, weight=1, minsize=150)
        header.grid_columnconfigure(4, weight=0, minsize=120)
        
        period_names = {
            'month': '月份',
            'quarter': '季度',
            'year': '年份'
        }
        
        headers = [
            period_names.get(period, '时间'),
            '总支出',
            '总收入',
            '净利润',
            'ROI'
        ]
        
        aligns = ["w", "e", "e", "e", "e"]
        for i, text in enumerate(headers):
            ctk.CTkLabel(
                header,
                text=text,
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor=aligns[i]
            ).grid(row=0, column=i, padx=15, pady=12, sticky=aligns[i])
        
        # 数据行
        total_expense = 0
        total_income = 0
        total_profit = 0
        
        for idx, item in enumerate(data):
            row_frame = ctk.CTkFrame(table_frame, fg_color="transparent")
            row_frame.grid(row=idx+1, column=0, sticky="ew", padx=2, pady=1)
            row_frame.grid_columnconfigure(0, weight=0, minsize=150)
            row_frame.grid_columnconfigure(1, weight=1, minsize=150)
            row_frame.grid_columnconfigure(2, weight=1, minsize=150)
            row_frame.grid_columnconfigure(3, weight=1, minsize=150)
            row_frame.grid_columnconfigure(4, weight=0, minsize=120)
            
            # 时间
            ctk.CTkLabel(
                row_frame,
                text=item['period'],
                anchor="w"
            ).grid(row=0, column=0, padx=15, pady=8, sticky="w")
            
            # 支出
            ctk.CTkLabel(
                row_frame,
                text=format_currency(item['expense']),
                text_color="red",
                anchor="e"
            ).grid(row=0, column=1, padx=15, pady=8, sticky="e")
            
            # 收入
            ctk.CTkLabel(
                row_frame,
                text=format_currency(item['income']),
                text_color="green",
                anchor="e"
            ).grid(row=0, column=2, padx=15, pady=8, sticky="e")
            
            # 利润
            profit_color = "green" if item['profit'] >= 0 else "red"
            ctk.CTkLabel(
                row_frame,
                text=format_currency(item['profit']),
                text_color=profit_color,
                anchor="e"
            ).grid(row=0, column=3, padx=15, pady=8, sticky="e")
            
            # ROI
            roi = (item['profit'] / item['expense'] * 100) if item['expense'] > 0 else 0
            ctk.CTkLabel(
                row_frame,
                text=f"{roi:.2f}%",
                anchor="e"
            ).grid(row=0, column=4, padx=15, pady=8, sticky="e")
            
            # 累计
            total_expense += item['expense']
            total_income += item['income']
            total_profit += item['profit']
        
        # 总计行
        total_row = ctk.CTkFrame(table_frame, fg_color=("gray90", "gray15"))
        total_row.grid(row=len(data)+1, column=0, sticky="ew", padx=2, pady=2)
        total_row.grid_columnconfigure(0, weight=0, minsize=150)
        total_row.grid_columnconfigure(1, weight=1, minsize=150)
        total_row.grid_columnconfigure(2, weight=1, minsize=150)
        total_row.grid_columnconfigure(3, weight=1, minsize=150)
        total_row.grid_columnconfigure(4, weight=0, minsize=120)
        
        ctk.CTkLabel(
            total_row,
            text="总计",
            font=ctk.CTkFont(weight="bold"),
            anchor="w"
        ).grid(row=0, column=0, padx=15, pady=10, sticky="w")
        
        ctk.CTkLabel(
            total_row,
            text=format_currency(total_expense),
            font=ctk.CTkFont(weight="bold"),
            text_color="red",
            anchor="e"
        ).grid(row=0, column=1, padx=15, pady=10, sticky="e")
        
        ctk.CTkLabel(
            total_row,
            text=format_currency(total_income),
            font=ctk.CTkFont(weight="bold"),
            text_color="green",
            anchor="e"
        ).grid(row=0, column=2, padx=15, pady=10, sticky="e")
        
        total_profit_color = "green" if total_profit >= 0 else "red"
        ctk.CTkLabel(
            total_row,
            text=format_currency(total_profit),
            font=ctk.CTkFont(weight="bold"),
            text_color=total_profit_color,
            anchor="e"
        ).grid(row=0, column=3, padx=15, pady=10, sticky="e")
        
        total_roi = (total_profit / total_expense * 100) if total_expense > 0 else 0
        ctk.CTkLabel(
            total_row,
            text=f"{total_roi:.2f}%",
            font=ctk.CTkFont(weight="bold"),
            anchor="e"
        ).grid(row=0, column=4, padx=15, pady=10, sticky="e")

