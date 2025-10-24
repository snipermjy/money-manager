"""
项目管理页面
"""
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from tkcalendar import DateEntry
from utils import format_currency, get_project_type_name, get_project_status_name
from ui.project_detail import ProjectDetailWindow

class ProjectsFrame(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.app = app
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # 顶部栏
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        top_frame.grid_columnconfigure(0, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            top_frame,
            text="📁 项目管理",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w")
        
        # 按钮组
        btn_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")
        
        # 新建项目按钮
        self.btn_new = ctk.CTkButton(
            btn_frame,
            text="+ 新建项目",
            command=self.add_project,
            width=120
        )
        self.btn_new.grid(row=0, column=0, padx=5)
        
        # 刷新按钮
        self.btn_refresh = ctk.CTkButton(
            btn_frame,
            text="🔄 刷新",
            command=self.refresh_list,
            width=80
        )
        self.btn_refresh.grid(row=0, column=1, padx=5)
        
        # 项目列表
        self.create_project_list()
    
    def create_project_list(self):
        """创建项目列表"""
        # 清除旧的列表框架（如果存在）
        if hasattr(self, 'list_frame'):
            self.list_frame.destroy()
        
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.list_frame.grid_columnconfigure(0, weight=1)
        
        # 获取所有项目
        projects = self.db.get_all_projects(include_archived=False)
        
        if not projects:
            # 空状态
            empty_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            empty_frame.grid(row=0, column=0, pady=100)
            
            ctk.CTkLabel(
                empty_frame,
                text="📁",
                font=ctk.CTkFont(size=64)
            ).pack(pady=(0, 20))
            
            ctk.CTkLabel(
                empty_frame,
                text="暂无项目",
                font=ctk.CTkFont(size=20, weight="bold"),
                text_color="gray"
            ).pack(pady=(0, 10))
            
            ctk.CTkLabel(
                empty_frame,
                text="点击上方「+ 新建项目」开始创建第一个项目",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            ).pack()
            return
        
        # 显示项目卡片
        for idx, project in enumerate(projects):
            self.create_project_card(self.list_frame, project, idx)
    
    def create_project_card(self, parent, project, row):
        """创建项目卡片"""
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=row, column=0, sticky="ew", pady=10, padx=10)
        card.grid_columnconfigure(0, weight=0, minsize=280)
        card.grid_columnconfigure(1, weight=1, minsize=450)
        card.grid_columnconfigure(2, weight=0)
        
        # 获取项目统计
        stats = self.db.get_project_statistics(project['id'])
        
        # 左侧：项目信息
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.grid(row=0, column=0, sticky="w", padx=20, pady=15)
        
        # 项目名称和状态
        name_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        name_frame.grid(row=0, column=0, sticky="w")
        
        name_label = ctk.CTkLabel(
            name_frame,
            text=project['name'],
            font=ctk.CTkFont(size=18, weight="bold")
        )
        name_label.grid(row=0, column=0, sticky="w")
        
        # 状态标签
        status_colors = {
            'active': ("#4CAF50", "#66BB6A"),
            'ended': ("#757575", "#9E9E9E"),
            'archived': ("#FF9800", "#FFB74D")
        }
        status_color = status_colors.get(project['status'], ("#757575", "#9E9E9E"))
        
        status_label = ctk.CTkLabel(
            name_frame,
            text=get_project_status_name(project['status']),
            font=ctk.CTkFont(size=11),
            fg_color=status_color,
            corner_radius=5,
            padx=10,
            pady=3
        )
        status_label.grid(row=0, column=1, padx=10)
        
        # 项目类型和日期
        # 计算运行天数
        from datetime import datetime
        try:
            start_date = datetime.strptime(project['start_date'], '%Y-%m-%d')
            if project['status'] == 'ended' and project['end_date']:
                end_date = datetime.strptime(project['end_date'], '%Y-%m-%d')
                days = (end_date - start_date).days
                days_text = f"共运行 {days} 天"
            else:
                days = (datetime.now() - start_date).days
                days_text = f"已进行 {days} 天"
        except:
            days_text = ""
        
        type_text = f"{get_project_type_name(project['type'])} | 开始于 {project['start_date']}"
        if days_text:
            type_text += f" | {days_text}"
        
        type_label = ctk.CTkLabel(
            info_frame,
            text=type_text,
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        type_label.grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        # 中间：统计数据
        stats_frame = ctk.CTkFrame(card, fg_color="transparent")
        stats_frame.grid(row=0, column=1, sticky="ew", padx=5, pady=15)
        for i in range(4):
            stats_frame.grid_columnconfigure(i, weight=1, minsize=95)
        
        self.create_mini_stat(stats_frame, "投入", format_currency(stats['total_expense']), 0)
        self.create_mini_stat(stats_frame, "收入", format_currency(stats['total_income']), 1)
        
        profit_color = "green" if stats['total_profit'] >= 0 else "red"
        self.create_mini_stat(stats_frame, "利润", format_currency(stats['total_profit']), 2, profit_color)
        self.create_mini_stat(stats_frame, "ROI", f"{stats['roi']:.1f}%", 3)
        
        # 右侧：操作按钮
        action_frame = ctk.CTkFrame(card, fg_color="transparent")
        action_frame.grid(row=0, column=2, sticky="e", padx=20, pady=15)
        
        btn_view = ctk.CTkButton(
            action_frame,
            text="查看详情",
            command=lambda p=project: self.view_project(p),
            width=90,
            height=32
        )
        btn_view.pack(side="top", pady=3)
        
        btn_edit = ctk.CTkButton(
            action_frame,
            text="编辑",
            command=lambda p=project: self.edit_project(p),
            width=90,
            height=32,
            fg_color="#757575",
            hover_color="#616161"
        )
        btn_edit.pack(side="top", pady=3)
        
        btn_delete = ctk.CTkButton(
            action_frame,
            text="删除",
            command=lambda p=project: self.delete_project(p),
            width=90,
            height=32,
            fg_color="#D32F2F",
            hover_color="#B71C1C"
        )
        btn_delete.pack(side="top", pady=3)
    
    def create_mini_stat(self, parent, label, value, col, text_color=None):
        """创建迷你统计显示"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=col, padx=8, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)
        
        label_widget = ctk.CTkLabel(
            frame,
            text=label,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("gray30", "gray70")
        )
        label_widget.grid(row=0, column=0, pady=(0, 3))
        
        value_widget = ctk.CTkLabel(
            frame,
            text=value,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=text_color,
            anchor="center"
        )
        value_widget.grid(row=1, column=0, pady=(3, 0), sticky="ew")
    
    def add_project(self):
        """新建项目"""
        dialog = ProjectEditDialog(self, self.db, None)
        self.wait_window(dialog)
        self.refresh_list()
    
    def edit_project(self, project):
        """编辑项目"""
        dialog = ProjectEditDialog(self, self.db, project)
        self.wait_window(dialog)
        self.refresh_list()
    
    def view_project(self, project):
        """查看项目详情"""
        detail_window = ProjectDetailWindow(self, self.db, self.app, project)
    
    def delete_project(self, project):
        """删除项目"""
        result = messagebox.askyesno(
            "确认删除",
            f"确定要删除项目「{project['name']}」吗？\n此操作将删除所有相关的收支记录，且无法恢复！"
        )
        
        if result:
            if self.db.delete_project(project['id']):
                messagebox.showinfo("成功", "项目已删除")
                self.refresh_list()
                self.app.refresh_current_view()
            else:
                messagebox.showerror("错误", "删除失败")
    
    def refresh_list(self):
        """刷新项目列表"""
        self.create_project_list()


class ProjectEditDialog(ctk.CTkToplevel):
    """项目编辑对话框"""
    def __init__(self, parent, db, project=None):
        super().__init__(parent)
        self.db = db
        self.project = project
        self.is_edit = project is not None
        
        # 窗口配置
        self.title("编辑项目" if self.is_edit else "新建项目")
        self.geometry("500x600")
        self.resizable(False, False)
        
        # 模态窗口
        self.transient(parent)
        self.grab_set()
        
        # 窗口居中
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"500x600+{x}+{y}")
        
        self.create_widgets()
        
        # 如果是编辑，填充数据
        if self.is_edit:
            self.fill_data()
    
    def create_widgets(self):
        """创建控件"""
        # 主容器（使用滚动框架）
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 项目名称
        ctk.CTkLabel(main_frame, text="项目名称 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.entry_name = ctk.CTkEntry(main_frame, placeholder_text="请输入项目名称")
        self.entry_name.pack(fill="x", pady=(0, 10))
        
        # 项目类型
        ctk.CTkLabel(main_frame, text="项目类型 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.type_var = ctk.StringVar(value="normal")
        type_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        type_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkRadioButton(
            type_frame,
            text="普通项目",
            variable=self.type_var,
            value="normal"
        ).pack(side="left", padx=10)
        
        ctk.CTkRadioButton(
            type_frame,
            text="电商项目",
            variable=self.type_var,
            value="ecommerce"
        ).pack(side="left", padx=10)
        
        # 开始日期
        ctk.CTkLabel(main_frame, text="开始日期 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.date_start = DateEntry(
            main_frame,
            width=30,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='yyyy-mm-dd'
        )
        self.date_start.pack(fill="x", pady=(0, 10))
        
        # 项目状态
        ctk.CTkLabel(main_frame, text="项目状态 *", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.status_var = ctk.StringVar(value="active")
        status_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        status_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkRadioButton(
            status_frame,
            text="进行中",
            variable=self.status_var,
            value="active",
            command=self.on_status_change
        ).pack(side="left", padx=10)
        
        ctk.CTkRadioButton(
            status_frame,
            text="已结束",
            variable=self.status_var,
            value="ended",
            command=self.on_status_change
        ).pack(side="left", padx=10)
        
        # 结束日期
        self.label_end_date = ctk.CTkLabel(main_frame, text="结束日期", font=ctk.CTkFont(weight="bold"))
        self.label_end_date.pack(anchor="w", pady=(5, 3))
        self.date_end = DateEntry(
            main_frame,
            width=30,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            date_pattern='yyyy-mm-dd'
        )
        self.date_end.pack(fill="x", pady=(0, 10))
        self.date_end.configure(state="disabled")
        
        # 项目描述
        ctk.CTkLabel(main_frame, text="项目描述", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 3))
        self.text_desc = ctk.CTkTextbox(main_frame, height=80)
        self.text_desc.pack(fill="x", pady=(0, 15))
        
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
    
    def on_status_change(self):
        """状态改变事件"""
        if self.status_var.get() == "ended":
            self.date_end.configure(state="normal")
        else:
            self.date_end.configure(state="disabled")
    
    def fill_data(self):
        """填充编辑数据"""
        if not self.project:
            return
        
        self.entry_name.insert(0, self.project['name'])
        self.type_var.set(self.project['type'])
        
        # 设置开始日期
        try:
            start_date = datetime.strptime(self.project['start_date'], '%Y-%m-%d')
            self.date_start.set_date(start_date)
        except:
            pass
        
        self.status_var.set(self.project['status'])
        
        # 设置结束日期
        if self.project['end_date']:
            try:
                end_date = datetime.strptime(self.project['end_date'], '%Y-%m-%d')
                self.date_end.set_date(end_date)
            except:
                pass
        
        if self.project['description']:
            self.text_desc.insert("1.0", self.project['description'])
        
        self.on_status_change()
    
    def save(self):
        """保存项目"""
        # 验证
        name = self.entry_name.get().strip()
        if not name:
            messagebox.showerror("错误", "请输入项目名称")
            return
        
        project_type = self.type_var.get()
        start_date = self.date_start.get_date().strftime('%Y-%m-%d')
        status = self.status_var.get()
        
        end_date = None
        if status == "ended":
            end_date = self.date_end.get_date().strftime('%Y-%m-%d')
        
        description = self.text_desc.get("1.0", "end-1c").strip()
        
        try:
            if self.is_edit:
                # 更新
                success = self.db.update_project(
                    self.project['id'],
                    name,
                    project_type,
                    start_date,
                    end_date,
                    status,
                    description
                )
                if success:
                    messagebox.showinfo("成功", "项目已更新")
                    self.destroy()
                else:
                    messagebox.showerror("错误", "更新失败")
            else:
                # 新建
                project_id = self.db.add_project(
                    name,
                    project_type,
                    start_date,
                    description
                )
                if project_id:
                    messagebox.showinfo("成功", "项目已创建")
                    self.destroy()
                else:
                    messagebox.showerror("错误", "创建失败")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败：{str(e)}")

