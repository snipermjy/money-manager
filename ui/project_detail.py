"""
项目详情窗口
"""
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from tkcalendar import DateEntry
from utils import format_currency, get_project_type_name, validate_positive_number, validate_positive_integer

class ProjectDetailWindow(ctk.CTkToplevel):
    """项目详情窗口"""
    def __init__(self, parent, db, app, project):
        super().__init__(parent)
        self.db = db
        self.app = app
        self.project = project
        
        # 窗口配置
        self.title(f"项目详情 - {project['name']}")
        self.geometry("1000x700")
        
        # 设置为置顶窗口
        self.transient(parent)
        self.lift()
        self.focus_force()
        
        # 窗口居中
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (1000 // 2)
        y = (self.winfo_screenheight() // 2) - (700 // 2)
        self.geometry(f"1000x700+{x}+{y}")
        
        # 再次提升窗口
        self.lift()
        self.focus_force()
        
        # 创建主布局
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # 顶部信息栏
        self.create_header()
        
        # 创建标签页
        self.create_tabs()
    
    def create_header(self):
        """创建顶部信息栏"""
        header = ctk.CTkFrame(self, corner_radius=10)
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        header.grid_columnconfigure(1, weight=1)
        
        # 左侧：项目基本信息
        info_frame = ctk.CTkFrame(header, fg_color="transparent")
        info_frame.grid(row=0, column=0, sticky="w", padx=20, pady=20)
        
        name_label = ctk.CTkLabel(
            info_frame,
            text=self.project['name'],
            font=ctk.CTkFont(size=20, weight="bold")
        )
        name_label.grid(row=0, column=0, sticky="w")
        
        type_label = ctk.CTkLabel(
            info_frame,
            text=get_project_type_name(self.project['type']),
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        type_label.grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        # 右侧：统计数据
        stats = self.db.get_project_statistics(self.project['id'])
        stats_frame = ctk.CTkFrame(header, fg_color="transparent")
        stats_frame.grid(row=0, column=1, sticky="e", padx=20, pady=20)
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        self.create_stat_item(stats_frame, "总投入", format_currency(stats['total_expense']), 0)
        self.create_stat_item(stats_frame, "总收入", format_currency(stats['total_income']), 1)
        
        profit_color = "green" if stats['total_profit'] >= 0 else "red"
        self.create_stat_item(stats_frame, "净利润", format_currency(stats['total_profit']), 2, profit_color)
        self.create_stat_item(stats_frame, "ROI", f"{stats['roi']:.2f}%", 3)
    
    def create_stat_item(self, parent, label, value, col, text_color=None):
        """创建统计项"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=col, padx=20, sticky="ew")
        
        label_widget = ctk.CTkLabel(
            frame,
            text=label,
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        label_widget.pack(pady=(5, 2))
        
        value_widget = ctk.CTkLabel(
            frame,
            text=value,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=text_color
        )
        value_widget.pack(pady=(2, 5))
    
    def create_tabs(self):
        """创建标签页"""
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # 支出标签页
        self.tab_expenses = self.tabview.add("💸 支出记录")
        self.create_expenses_tab()
        
        # 收入标签页
        if self.project['type'] == 'normal':
            self.tab_incomes = self.tabview.add("💰 收入记录")
            self.create_normal_income_tab()
        else:
            self.tab_sales = self.tabview.add("🛒 销售记录")
            self.create_sales_tab()
    
    def create_expenses_tab(self):
        """创建支出记录标签页"""
        self.tab_expenses.grid_columnconfigure(0, weight=1)
        self.tab_expenses.grid_rowconfigure(1, weight=1)
        
        # 顶部按钮
        btn_frame = ctk.CTkFrame(self.tab_expenses, fg_color="transparent")
        btn_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="+ 添加支出",
            command=self.add_expense,
            width=120
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="🔄 刷新",
            command=self.refresh_expenses,
            width=80
        ).pack(side="left", padx=5)
        
        # 支出列表
        self.expenses_list_frame = ctk.CTkScrollableFrame(self.tab_expenses)
        self.expenses_list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.expenses_list_frame.grid_columnconfigure(0, weight=1)
        
        self.refresh_expenses()
    
    def refresh_expenses(self):
        """刷新支出列表"""
        # 清空
        for widget in self.expenses_list_frame.winfo_children():
            widget.destroy()
        
        # 获取支出记录
        expenses = self.db.get_project_expenses(self.project['id'])
        
        if not expenses:
            empty_container = ctk.CTkFrame(self.expenses_list_frame, fg_color="transparent")
            empty_container.grid(row=0, column=0, pady=50)
            
            ctk.CTkLabel(
                empty_container,
                text="💸",
                font=ctk.CTkFont(size=48)
            ).pack(pady=(0, 10))
            
            ctk.CTkLabel(
                empty_container,
                text="暂无支出记录",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="gray"
            ).pack(pady=(0, 5))
            
            ctk.CTkLabel(
                empty_container,
                text="点击上方「+ 添加支出」按钮开始记录",
                font=ctk.CTkFont(size=12),
                text_color="gray"
            ).pack()
            return
        
        # 表头
        header = ctk.CTkFrame(self.expenses_list_frame, fg_color=("gray85", "gray20"))
        header.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        header.grid_columnconfigure(0, weight=0, minsize=120)
        header.grid_columnconfigure(1, weight=0, minsize=120)
        header.grid_columnconfigure(2, weight=0, minsize=120)
        header.grid_columnconfigure(3, weight=1, minsize=200)
        header.grid_columnconfigure(4, weight=0, minsize=140)
        
        headers = ["日期", "分类", "金额", "备注", "操作"]
        for i, text in enumerate(headers):
            ctk.CTkLabel(
                header,
                text=text,
                font=ctk.CTkFont(size=13, weight="bold")
            ).grid(row=0, column=i, padx=10, pady=12, sticky="w" if i < 4 else "ew")
        
        # 数据行
        for idx, expense in enumerate(expenses):
            self.create_expense_row(idx + 1, expense)
    
    def create_expense_row(self, row, expense):
        """创建支出记录行"""
        row_frame = ctk.CTkFrame(self.expenses_list_frame, fg_color="transparent")
        row_frame.grid(row=row, column=0, sticky="ew", pady=2)
        row_frame.grid_columnconfigure(0, weight=0, minsize=120)
        row_frame.grid_columnconfigure(1, weight=0, minsize=120)
        row_frame.grid_columnconfigure(2, weight=0, minsize=120)
        row_frame.grid_columnconfigure(3, weight=1, minsize=200)
        row_frame.grid_columnconfigure(4, weight=0, minsize=140)
        
        # 日期
        ctk.CTkLabel(row_frame, text=expense['expense_date'], anchor="w").grid(row=0, column=0, padx=10, pady=8, sticky="w")
        
        # 分类
        ctk.CTkLabel(row_frame, text=expense['category_name'], anchor="w").grid(row=0, column=1, padx=10, pady=8, sticky="w")
        
        # 金额
        ctk.CTkLabel(
            row_frame,
            text=format_currency(expense['amount']),
            text_color="red",
            anchor="w"
        ).grid(row=0, column=2, padx=10, pady=8, sticky="w")
        
        # 备注
        note_text = expense['note'][:30] + "..." if len(expense['note']) > 30 else expense['note']
        ctk.CTkLabel(row_frame, text=note_text or "-", anchor="w").grid(row=0, column=3, padx=10, pady=8, sticky="w")
        
        # 操作按钮
        action_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        action_frame.grid(row=0, column=4, padx=10, pady=5, sticky="w")
        
        ctk.CTkButton(
            action_frame,
            text="编辑",
            command=lambda e=expense: self.edit_expense(e),
            width=60,
            height=25
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            action_frame,
            text="删除",
            command=lambda e=expense: self.delete_expense(e),
            width=60,
            height=25,
            fg_color="#D32F2F",
            hover_color="#B71C1C"
        ).pack(side="left", padx=2)
    
    def add_expense(self):
        """添加支出"""
        dialog = ExpenseEditDialog(self, self.db, self.project['id'], None)
        self.wait_window(dialog)
        self.refresh_expenses()
        self.update_header()
    
    def edit_expense(self, expense):
        """编辑支出"""
        dialog = ExpenseEditDialog(self, self.db, self.project['id'], expense)
        self.wait_window(dialog)
        self.refresh_expenses()
        self.update_header()
    
    def delete_expense(self, expense):
        """删除支出"""
        result = messagebox.askyesno("确认删除", "确定要删除这条支出记录吗？")
        if result:
            if self.db.delete_expense(expense['id']):
                messagebox.showinfo("成功", "已删除")
                self.refresh_expenses()
                self.update_header()
            else:
                messagebox.showerror("错误", "删除失败")
    
    def create_normal_income_tab(self):
        """创建普通收入标签页"""
        self.tab_incomes.grid_columnconfigure(0, weight=1)
        self.tab_incomes.grid_rowconfigure(1, weight=1)
        
        # 顶部按钮
        btn_frame = ctk.CTkFrame(self.tab_incomes, fg_color="transparent")
        btn_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="+ 添加收入",
            command=self.add_income,
            width=120
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="🔄 刷新",
            command=self.refresh_incomes,
            width=80
        ).pack(side="left", padx=5)
        
        # 收入列表
        self.incomes_list_frame = ctk.CTkScrollableFrame(self.tab_incomes)
        self.incomes_list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.incomes_list_frame.grid_columnconfigure(0, weight=1)
        
        self.refresh_incomes()
    
    def refresh_incomes(self):
        """刷新收入列表"""
        # 清空
        for widget in self.incomes_list_frame.winfo_children():
            widget.destroy()
        
        # 获取收入记录
        incomes = self.db.get_project_normal_incomes(self.project['id'])
        
        if not incomes:
            empty_container = ctk.CTkFrame(self.incomes_list_frame, fg_color="transparent")
            empty_container.grid(row=0, column=0, pady=50)
            
            ctk.CTkLabel(
                empty_container,
                text="💰",
                font=ctk.CTkFont(size=48)
            ).pack(pady=(0, 10))
            
            ctk.CTkLabel(
                empty_container,
                text="暂无收入记录",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="gray"
            ).pack(pady=(0, 5))
            
            ctk.CTkLabel(
                empty_container,
                text="点击上方「+ 添加收入」按钮开始记录",
                font=ctk.CTkFont(size=12),
                text_color="gray"
            ).pack()
            return
        
        # 表头
        header = ctk.CTkFrame(self.incomes_list_frame, fg_color=("gray85", "gray20"))
        header.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        header.grid_columnconfigure(0, weight=0, minsize=150)
        header.grid_columnconfigure(1, weight=0, minsize=150)
        header.grid_columnconfigure(2, weight=1, minsize=250)
        header.grid_columnconfigure(3, weight=0, minsize=140)
        
        headers = ["日期", "金额", "备注", "操作"]
        for i, text in enumerate(headers):
            ctk.CTkLabel(
                header,
                text=text,
                font=ctk.CTkFont(size=13, weight="bold")
            ).grid(row=0, column=i, padx=10, pady=12, sticky="w" if i < 3 else "ew")
        
        # 数据行
        for idx, income in enumerate(incomes):
            self.create_income_row(idx + 1, income)
    
    def create_income_row(self, row, income):
        """创建收入记录行"""
        row_frame = ctk.CTkFrame(self.incomes_list_frame, fg_color="transparent")
        row_frame.grid(row=row, column=0, sticky="ew", pady=2)
        row_frame.grid_columnconfigure(0, weight=0, minsize=150)
        row_frame.grid_columnconfigure(1, weight=0, minsize=150)
        row_frame.grid_columnconfigure(2, weight=1, minsize=250)
        row_frame.grid_columnconfigure(3, weight=0, minsize=140)
        
        # 日期
        ctk.CTkLabel(row_frame, text=income['income_date'], anchor="w").grid(row=0, column=0, padx=10, pady=8, sticky="w")
        
        # 金额
        ctk.CTkLabel(
            row_frame,
            text=format_currency(income['amount']),
            text_color="green",
            anchor="w"
        ).grid(row=0, column=1, padx=10, pady=8, sticky="w")
        
        # 备注
        note_text = income['note'][:40] + "..." if len(income['note']) > 40 else income['note']
        ctk.CTkLabel(row_frame, text=note_text or "-", anchor="w").grid(row=0, column=2, padx=10, pady=8, sticky="w")
        
        # 操作按钮
        action_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        action_frame.grid(row=0, column=3, padx=10, pady=5, sticky="w")
        
        ctk.CTkButton(
            action_frame,
            text="编辑",
            command=lambda i=income: self.edit_income(i),
            width=60,
            height=25
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            action_frame,
            text="删除",
            command=lambda i=income: self.delete_income(i),
            width=60,
            height=25,
            fg_color="#D32F2F",
            hover_color="#B71C1C"
        ).pack(side="left", padx=2)
    
    def add_income(self):
        """添加收入"""
        dialog = IncomeEditDialog(self, self.db, self.project['id'], None)
        self.wait_window(dialog)
        self.refresh_incomes()
        self.update_header()
    
    def edit_income(self, income):
        """编辑收入"""
        dialog = IncomeEditDialog(self, self.db, self.project['id'], income)
        self.wait_window(dialog)
        self.refresh_incomes()
        self.update_header()
    
    def delete_income(self, income):
        """删除收入"""
        result = messagebox.askyesno("确认删除", "确定要删除这条收入记录吗？")
        if result:
            if self.db.delete_normal_income(income['id']):
                messagebox.showinfo("成功", "已删除")
                self.refresh_incomes()
                self.update_header()
            else:
                messagebox.showerror("错误", "删除失败")
    
    def create_sales_tab(self):
        """创建电商销售标签页"""
        self.tab_sales.grid_columnconfigure(0, weight=1)
        self.tab_sales.grid_rowconfigure(1, weight=1)
        
        # 顶部按钮
        btn_frame = ctk.CTkFrame(self.tab_sales, fg_color="transparent")
        btn_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="+ 添加销售",
            command=self.add_sale,
            width=120
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="🔄 刷新",
            command=self.refresh_sales,
            width=80
        ).pack(side="left", padx=5)
        
        # 销售列表
        self.sales_list_frame = ctk.CTkScrollableFrame(self.tab_sales)
        self.sales_list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.sales_list_frame.grid_columnconfigure(0, weight=1)
        
        self.refresh_sales()
    
    def refresh_sales(self):
        """刷新销售列表"""
        # 清空
        for widget in self.sales_list_frame.winfo_children():
            widget.destroy()
        
        # 获取销售记录
        sales = self.db.get_project_ecommerce_sales(self.project['id'])
        
        if not sales:
            empty_container = ctk.CTkFrame(self.sales_list_frame, fg_color="transparent")
            empty_container.grid(row=0, column=0, pady=50)
            
            ctk.CTkLabel(
                empty_container,
                text="🛒",
                font=ctk.CTkFont(size=48)
            ).pack(pady=(0, 10))
            
            ctk.CTkLabel(
                empty_container,
                text="暂无销售记录",
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="gray"
            ).pack(pady=(0, 5))
            
            ctk.CTkLabel(
                empty_container,
                text="点击上方「+ 添加销售」按钮开始记录",
                font=ctk.CTkFont(size=12),
                text_color="gray"
            ).pack()
            return
        
        # 表头
        header = ctk.CTkFrame(self.sales_list_frame, fg_color=("gray85", "gray20"))
        header.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        header.grid_columnconfigure(0, weight=0, minsize=110)
        header.grid_columnconfigure(1, weight=1, minsize=150)
        header.grid_columnconfigure(2, weight=0, minsize=100)
        header.grid_columnconfigure(3, weight=0, minsize=100)
        header.grid_columnconfigure(4, weight=0, minsize=80)
        header.grid_columnconfigure(5, weight=0, minsize=100)
        header.grid_columnconfigure(6, weight=0, minsize=140)
        
        headers = ["日期", "商品名称", "售价", "成本", "数量", "利润", "操作"]
        for i, text in enumerate(headers):
            ctk.CTkLabel(
                header,
                text=text,
                font=ctk.CTkFont(size=13, weight="bold")
            ).grid(row=0, column=i, padx=10, pady=12, sticky="w" if i < 6 else "ew")
        
        # 数据行
        for idx, sale in enumerate(sales):
            self.create_sale_row(idx + 1, sale)
    
    def create_sale_row(self, row, sale):
        """创建销售记录行"""
        row_frame = ctk.CTkFrame(self.sales_list_frame, fg_color="transparent")
        row_frame.grid(row=row, column=0, sticky="ew", pady=2)
        row_frame.grid_columnconfigure(0, weight=0, minsize=110)
        row_frame.grid_columnconfigure(1, weight=1, minsize=150)
        row_frame.grid_columnconfigure(2, weight=0, minsize=100)
        row_frame.grid_columnconfigure(3, weight=0, minsize=100)
        row_frame.grid_columnconfigure(4, weight=0, minsize=80)
        row_frame.grid_columnconfigure(5, weight=0, minsize=100)
        row_frame.grid_columnconfigure(6, weight=0, minsize=140)
        
        # 日期
        ctk.CTkLabel(row_frame, text=sale['sale_date'], anchor="w").grid(row=0, column=0, padx=10, pady=8, sticky="w")
        
        # 商品名称
        product_text = sale['product_name'][:20] + "..." if len(sale['product_name']) > 20 else sale['product_name']
        ctk.CTkLabel(row_frame, text=product_text, anchor="w").grid(row=0, column=1, padx=10, pady=8, sticky="w")
        
        # 售价
        ctk.CTkLabel(row_frame, text=format_currency(sale['price']), anchor="w").grid(row=0, column=2, padx=10, pady=8, sticky="w")
        
        # 成本
        ctk.CTkLabel(row_frame, text=format_currency(sale['cost']), anchor="w").grid(row=0, column=3, padx=10, pady=8, sticky="w")
        
        # 数量
        ctk.CTkLabel(row_frame, text=str(sale['quantity']), anchor="w").grid(row=0, column=4, padx=10, pady=8, sticky="w")
        
        # 利润
        profit = (sale['price'] - sale['cost']) * sale['quantity']
        profit_color = "green" if profit >= 0 else "red"
        ctk.CTkLabel(
            row_frame,
            text=format_currency(profit),
            text_color=profit_color,
            anchor="w"
        ).grid(row=0, column=5, padx=10, pady=8, sticky="w")
        
        # 操作按钮
        action_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        action_frame.grid(row=0, column=6, padx=10, pady=5, sticky="w")
        
        ctk.CTkButton(
            action_frame,
            text="编辑",
            command=lambda s=sale: self.edit_sale(s),
            width=60,
            height=25
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            action_frame,
            text="删除",
            command=lambda s=sale: self.delete_sale(s),
            width=60,
            height=25,
            fg_color="#D32F2F",
            hover_color="#B71C1C"
        ).pack(side="left", padx=2)
    
    def add_sale(self):
        """添加销售"""
        dialog = SaleEditDialog(self, self.db, self.project['id'], None)
        self.wait_window(dialog)
        self.refresh_sales()
        self.update_header()
    
    def edit_sale(self, sale):
        """编辑销售"""
        dialog = SaleEditDialog(self, self.db, self.project['id'], sale)
        self.wait_window(dialog)
        self.refresh_sales()
        self.update_header()
    
    def delete_sale(self, sale):
        """删除销售"""
        result = messagebox.askyesno("确认删除", "确定要删除这条销售记录吗？")
        if result:
            if self.db.delete_ecommerce_sale(sale['id']):
                messagebox.showinfo("成功", "已删除")
                self.refresh_sales()
                self.update_header()
            else:
                messagebox.showerror("错误", "删除失败")
    
    def update_header(self):
        """更新顶部统计信息"""
        self.destroy()
        ProjectDetailWindow(self.master, self.db, self.app, self.project)


class ExpenseEditDialog(ctk.CTkToplevel):
    """支出编辑对话框"""
    def __init__(self, parent, db, project_id, expense=None):
        super().__init__(parent)
        self.db = db
        self.project_id = project_id
        self.expense = expense
        self.is_edit = expense is not None
        
        self.title("编辑支出" if self.is_edit else "添加支出")
        self.geometry("450x500")
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        # 窗口居中
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.winfo_screenheight() // 2) - (500 // 2)
        self.geometry(f"450x500+{x}+{y}")
        
        self.create_widgets()
        
        if self.is_edit:
            self.fill_data()
    
    def create_widgets(self):
        """创建控件"""
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 金额
        ctk.CTkLabel(main_frame, text="金额 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.entry_amount = ctk.CTkEntry(main_frame, placeholder_text="请输入金额")
        self.entry_amount.pack(fill="x", pady=(0, 10))
        
        # 分类
        ctk.CTkLabel(main_frame, text="分类 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        categories = self.db.get_all_categories()
        self.category_var = ctk.StringVar(value=categories[0]['name'] if categories else "")
        
        category_menu = ctk.CTkOptionMenu(
            main_frame,
            variable=self.category_var,
            values=[c['name'] for c in categories]
        )
        category_menu.pack(fill="x", pady=(0, 10))
        
        # 保存分类ID映射
        self.category_map = {c['name']: c['id'] for c in categories}
        
        # 日期
        ctk.CTkLabel(main_frame, text="日期 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.date_picker = DateEntry(
            main_frame,
            width=30,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='yyyy-mm-dd'
        )
        self.date_picker.pack(fill="x", pady=(0, 10))
        
        # 备注
        ctk.CTkLabel(main_frame, text="备注", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.text_note = ctk.CTkTextbox(main_frame, height=70)
        self.text_note.pack(fill="x", pady=(0, 15))
        
        # 按钮
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(5, 5))
        
        ctk.CTkButton(
            btn_frame,
            text="保存",
            command=self.save,
            width=120,
            height=35
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="取消",
            command=self.destroy,
            fg_color="gray",
            hover_color="darkgray",
            width=120,
            height=35
        ).pack(side="right", padx=5)
    
    def fill_data(self):
        """填充数据"""
        if not self.expense:
            return
        
        self.entry_amount.insert(0, str(self.expense['amount']))
        
        # 设置分类
        categories = self.db.get_all_categories()
        for cat in categories:
            if cat['id'] == self.expense['category_id']:
                self.category_var.set(cat['name'])
                break
        
        # 设置日期
        try:
            date = datetime.strptime(self.expense['expense_date'], '%Y-%m-%d')
            self.date_picker.set_date(date)
        except:
            pass
        
        if self.expense['note']:
            self.text_note.insert("1.0", self.expense['note'])
    
    def save(self):
        """保存"""
        amount_str = self.entry_amount.get().strip()
        if not validate_positive_number(amount_str):
            messagebox.showerror("错误", "请输入有效的金额")
            return
        
        amount = float(amount_str)
        category_name = self.category_var.get()
        category_id = self.category_map.get(category_name)
        
        if not category_id:
            messagebox.showerror("错误", "请选择分类")
            return
        
        expense_date = self.date_picker.get_date().strftime('%Y-%m-%d')
        note = self.text_note.get("1.0", "end-1c").strip()
        
        try:
            if self.is_edit:
                success = self.db.update_expense(
                    self.expense['id'],
                    amount,
                    category_id,
                    expense_date,
                    note
                )
                if success:
                    messagebox.showinfo("成功", "已更新")
                    self.destroy()
                else:
                    messagebox.showerror("错误", "更新失败")
            else:
                expense_id = self.db.add_expense(
                    self.project_id,
                    amount,
                    category_id,
                    expense_date,
                    note
                )
                if expense_id:
                    messagebox.showinfo("成功", "已添加")
                    self.destroy()
                else:
                    messagebox.showerror("错误", "添加失败")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败：{str(e)}")


class IncomeEditDialog(ctk.CTkToplevel):
    """收入编辑对话框"""
    def __init__(self, parent, db, project_id, income=None):
        super().__init__(parent)
        self.db = db
        self.project_id = project_id
        self.income = income
        self.is_edit = income is not None
        
        self.title("编辑收入" if self.is_edit else "添加收入")
        self.geometry("450x450")
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        # 窗口居中
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.winfo_screenheight() // 2) - (450 // 2)
        self.geometry(f"450x450+{x}+{y}")
        
        self.create_widgets()
        
        if self.is_edit:
            self.fill_data()
    
    def create_widgets(self):
        """创建控件"""
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 金额
        ctk.CTkLabel(main_frame, text="金额 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.entry_amount = ctk.CTkEntry(main_frame, placeholder_text="请输入金额")
        self.entry_amount.pack(fill="x", pady=(0, 10))
        
        # 日期
        ctk.CTkLabel(main_frame, text="日期 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.date_picker = DateEntry(
            main_frame,
            width=30,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='yyyy-mm-dd'
        )
        self.date_picker.pack(fill="x", pady=(0, 10))
        
        # 备注
        ctk.CTkLabel(main_frame, text="备注", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.text_note = ctk.CTkTextbox(main_frame, height=70)
        self.text_note.pack(fill="x", pady=(0, 15))
        
        # 按钮
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(5, 5))
        
        ctk.CTkButton(
            btn_frame,
            text="保存",
            command=self.save,
            width=120,
            height=35
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="取消",
            command=self.destroy,
            fg_color="gray",
            hover_color="darkgray",
            width=120,
            height=35
        ).pack(side="right", padx=5)
    
    def fill_data(self):
        """填充数据"""
        if not self.income:
            return
        
        self.entry_amount.insert(0, str(self.income['amount']))
        
        try:
            date = datetime.strptime(self.income['income_date'], '%Y-%m-%d')
            self.date_picker.set_date(date)
        except:
            pass
        
        if self.income['note']:
            self.text_note.insert("1.0", self.income['note'])
    
    def save(self):
        """保存"""
        amount_str = self.entry_amount.get().strip()
        if not validate_positive_number(amount_str):
            messagebox.showerror("错误", "请输入有效的金额")
            return
        
        amount = float(amount_str)
        income_date = self.date_picker.get_date().strftime('%Y-%m-%d')
        note = self.text_note.get("1.0", "end-1c").strip()
        
        try:
            if self.is_edit:
                success = self.db.update_normal_income(
                    self.income['id'],
                    amount,
                    income_date,
                    note
                )
                if success:
                    messagebox.showinfo("成功", "已更新")
                    self.destroy()
                else:
                    messagebox.showerror("错误", "更新失败")
            else:
                income_id = self.db.add_normal_income(
                    self.project_id,
                    amount,
                    income_date,
                    note
                )
                if income_id:
                    messagebox.showinfo("成功", "已添加")
                    self.destroy()
                else:
                    messagebox.showerror("错误", "添加失败")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败：{str(e)}")


class SaleEditDialog(ctk.CTkToplevel):
    """销售编辑对话框"""
    def __init__(self, parent, db, project_id, sale=None):
        super().__init__(parent)
        self.db = db
        self.project_id = project_id
        self.sale = sale
        self.is_edit = sale is not None
        
        self.title("编辑销售" if self.is_edit else "添加销售")
        self.geometry("450x600")
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        # 窗口居中
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"450x600+{x}+{y}")
        
        self.create_widgets()
        
        if self.is_edit:
            self.fill_data()
    
    def create_widgets(self):
        """创建控件"""
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 商品名称
        ctk.CTkLabel(main_frame, text="商品名称 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.entry_product = ctk.CTkEntry(main_frame, placeholder_text="请输入商品名称")
        self.entry_product.pack(fill="x", pady=(0, 10))
        
        # 售价
        ctk.CTkLabel(main_frame, text="售价 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.entry_price = ctk.CTkEntry(main_frame, placeholder_text="请输入售价")
        self.entry_price.pack(fill="x", pady=(0, 10))
        
        # 成本
        ctk.CTkLabel(main_frame, text="成本 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.entry_cost = ctk.CTkEntry(main_frame, placeholder_text="请输入成本")
        self.entry_cost.pack(fill="x", pady=(0, 10))
        
        # 数量
        ctk.CTkLabel(main_frame, text="数量 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.entry_quantity = ctk.CTkEntry(main_frame, placeholder_text="请输入数量")
        self.entry_quantity.pack(fill="x", pady=(0, 10))
        
        # 日期
        ctk.CTkLabel(main_frame, text="销售日期 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.date_picker = DateEntry(
            main_frame,
            width=30,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='yyyy-mm-dd'
        )
        self.date_picker.pack(fill="x", pady=(0, 10))
        
        # 备注
        ctk.CTkLabel(main_frame, text="备注", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.text_note = ctk.CTkTextbox(main_frame, height=60)
        self.text_note.pack(fill="x", pady=(0, 15))
        
        # 按钮
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(5, 5))
        
        ctk.CTkButton(
            btn_frame,
            text="保存",
            command=self.save,
            width=120,
            height=35
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="取消",
            command=self.destroy,
            fg_color="gray",
            hover_color="darkgray",
            width=120,
            height=35
        ).pack(side="right", padx=5)
    
    def fill_data(self):
        """填充数据"""
        if not self.sale:
            return
        
        self.entry_product.insert(0, self.sale['product_name'])
        self.entry_price.insert(0, str(self.sale['price']))
        self.entry_cost.insert(0, str(self.sale['cost']))
        self.entry_quantity.insert(0, str(self.sale['quantity']))
        
        try:
            date = datetime.strptime(self.sale['sale_date'], '%Y-%m-%d')
            self.date_picker.set_date(date)
        except:
            pass
        
        if self.sale.get('note'):
            self.text_note.insert("1.0", self.sale['note'])
    
    def save(self):
        """保存"""
        product_name = self.entry_product.get().strip()
        if not product_name:
            messagebox.showerror("错误", "请输入商品名称")
            return
        
        price_str = self.entry_price.get().strip()
        if not validate_positive_number(price_str):
            messagebox.showerror("错误", "请输入有效的售价")
            return
        
        cost_str = self.entry_cost.get().strip()
        if not validate_positive_number(cost_str):
            messagebox.showerror("错误", "请输入有效的成本")
            return
        
        quantity_str = self.entry_quantity.get().strip()
        if not validate_positive_integer(quantity_str):
            messagebox.showerror("错误", "请输入有效的数量")
            return
        
        price = float(price_str)
        cost = float(cost_str)
        quantity = int(quantity_str)
        sale_date = self.date_picker.get_date().strftime('%Y-%m-%d')
        note = self.text_note.get("1.0", "end-1c").strip()
        
        try:
            if self.is_edit:
                success = self.db.update_ecommerce_sale(
                    self.sale['id'],
                    product_name,
                    price,
                    cost,
                    quantity,
                    sale_date,
                    note
                )
                if success:
                    messagebox.showinfo("成功", "已更新")
                    self.destroy()
                else:
                    messagebox.showerror("错误", "更新失败")
            else:
                sale_id = self.db.add_ecommerce_sale(
                    self.project_id,
                    product_name,
                    price,
                    cost,
                    quantity,
                    sale_date,
                    note
                )
                if sale_id:
                    messagebox.showinfo("成功", "已添加")
                    self.destroy()
                else:
                    messagebox.showerror("错误", "添加失败")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败：{str(e)}")

