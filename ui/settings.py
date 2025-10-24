"""
设置页面
"""
import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
from utils import backup_database, restore_database, export_to_excel

class SettingsFrame(ctk.CTkFrame):
    def __init__(self, parent, db, app):
        super().__init__(parent)
        self.db = db
        self.app = app
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            self,
            text="⚙️ 设置",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.grid(row=0, column=0, padx=20, pady=20, sticky="w")
        
        # 创建滚动框架
        scroll_frame = ctk.CTkScrollableFrame(self)
        scroll_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        scroll_frame.grid_columnconfigure(0, weight=1)
        
        # 数据备份与恢复
        self.create_backup_section(scroll_frame)
        
        # 数据导出
        self.create_export_section(scroll_frame)
        
        # 支出分类管理
        self.create_category_section(scroll_frame)
        
        # 关于
        self.create_about_section(scroll_frame)
    
    def create_backup_section(self, parent):
        """创建备份恢复区域"""
        section = ctk.CTkFrame(parent, corner_radius=10)
        section.grid(row=0, column=0, sticky="ew", pady=(0, 20), padx=10)
        section.grid_columnconfigure(0, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            section,
            text="💾 数据备份与恢复",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        # 描述
        desc = ctk.CTkLabel(
            section,
            text="定期备份数据可以防止数据丢失",
            text_color="gray",
            font=ctk.CTkFont(size=12)
        )
        desc.grid(row=1, column=0, sticky="w", padx=20, pady=(0, 15))
        
        # 按钮
        btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 20))
        
        ctk.CTkButton(
            btn_frame,
            text="备份数据",
            command=self.backup_data,
            width=150,
            height=35
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="恢复数据",
            command=self.restore_data,
            width=150,
            height=35,
            fg_color="#FF8F00",
            hover_color="#F57C00"
        ).pack(side="left", padx=5)
    
    def create_export_section(self, parent):
        """创建导出区域"""
        section = ctk.CTkFrame(parent, corner_radius=10)
        section.grid(row=1, column=0, sticky="ew", pady=(0, 20), padx=10)
        section.grid_columnconfigure(0, weight=1)
        
        # 标题
        title = ctk.CTkLabel(
            section,
            text="📊 数据导出",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        # 描述
        desc = ctk.CTkLabel(
            section,
            text="导出项目数据为Excel文件，方便查看和分析",
            text_color="gray",
            font=ctk.CTkFont(size=12)
        )
        desc.grid(row=1, column=0, sticky="w", padx=20, pady=(0, 15))
        
        # 按钮
        btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 20))
        
        ctk.CTkButton(
            btn_frame,
            text="导出为Excel",
            command=self.export_excel,
            width=150,
            height=35
        ).pack(side="left", padx=5)
    
    def create_category_section(self, parent):
        """创建分类管理区域"""
        section = ctk.CTkFrame(parent, corner_radius=10)
        section.grid(row=2, column=0, sticky="ew", pady=(0, 20), padx=10)
        section.grid_columnconfigure(0, weight=1)
        
        # 标题
        title_frame = ctk.CTkFrame(section, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        title_frame.grid_columnconfigure(0, weight=1)
        
        title = ctk.CTkLabel(
            title_frame,
            text="🏷️ 支出分类管理",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w")
        
        ctk.CTkButton(
            title_frame,
            text="+ 添加分类",
            command=self.add_category,
            width=100,
            height=30
        ).grid(row=0, column=1, sticky="e")
        
        # 描述
        desc = ctk.CTkLabel(
            section,
            text="管理支出分类，支持编辑、删除和调整顺序（使用↑↓按钮）",
            text_color="gray",
            font=ctk.CTkFont(size=12)
        )
        desc.grid(row=1, column=0, sticky="w", padx=20, pady=(0, 15))
        
        # 分类列表框架
        self.category_list_frame = ctk.CTkFrame(section, fg_color="transparent")
        self.category_list_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 20))
        self.category_list_frame.grid_columnconfigure(0, weight=1)
        
        self.refresh_categories()
    
    def refresh_categories(self):
        """刷新分类列表"""
        # 清空
        for widget in self.category_list_frame.winfo_children():
            widget.destroy()
        
        # 获取分类
        categories = self.db.get_all_categories()
        
        for idx, category in enumerate(categories):
            cat_frame = ctk.CTkFrame(self.category_list_frame, fg_color=("gray90", "gray15"))
            cat_frame.grid(row=idx, column=0, sticky="ew", pady=2)
            cat_frame.grid_columnconfigure(0, weight=1)
            
            # 分类名称
            name_label = ctk.CTkLabel(
                cat_frame,
                text=category['name'],
                font=ctk.CTkFont(size=14)
            )
            name_label.grid(row=0, column=0, sticky="w", padx=15, pady=10)
            
            # 操作按钮容器
            action_frame = ctk.CTkFrame(cat_frame, fg_color="transparent")
            action_frame.grid(row=0, column=1, padx=10)
            
            # 上移按钮
            if idx > 0:  # 不是第一个
                up_btn = ctk.CTkButton(
                    action_frame,
                    text="↑",
                    command=lambda c=category: self.move_category_up(c),
                    width=35,
                    height=25,
                    fg_color="#2196F3",
                    hover_color="#1976D2"
                )
                up_btn.pack(side="left", padx=2)
            
            # 下移按钮
            if idx < len(categories) - 1:  # 不是最后一个
                down_btn = ctk.CTkButton(
                    action_frame,
                    text="↓",
                    command=lambda c=category: self.move_category_down(c),
                    width=35,
                    height=25,
                    fg_color="#2196F3",
                    hover_color="#1976D2"
                )
                down_btn.pack(side="left", padx=2)
            
            # 编辑按钮
            edit_btn = ctk.CTkButton(
                action_frame,
                text="编辑",
                command=lambda c=category: self.edit_category(c),
                width=60,
                height=25,
                fg_color="#757575",
                hover_color="#616161"
            )
            edit_btn.pack(side="left", padx=2)
            
            # 删除按钮
            delete_btn = ctk.CTkButton(
                action_frame,
                text="删除",
                command=lambda c=category: self.delete_category(c),
                width=60,
                height=25,
                fg_color="#D32F2F",
                hover_color="#B71C1C"
            )
            delete_btn.pack(side="left", padx=2)
    
    def create_about_section(self, parent):
        """创建关于区域"""
        section = ctk.CTkFrame(parent, corner_radius=10)
        section.grid(row=3, column=0, sticky="ew", pady=(0, 20), padx=10)
        
        # 标题
        title = ctk.CTkLabel(
            section,
            text="ℹ️ 关于",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        # 信息
        info_text = """
副业项目管理工具 v1.0.0

用于统计和记录副业项目的投入和收入

功能特点：
• 支持普通项目和电商项目管理
• 详细的收支记录
• 多维度数据统计分析
• 数据备份与导出

数据库位置：当前程序目录下的 money.db 文件
        """
        
        info = ctk.CTkLabel(
            section,
            text=info_text,
            font=ctk.CTkFont(size=12),
            justify="left"
        )
        info.grid(row=1, column=0, sticky="w", padx=20, pady=(0, 20))
    
    def backup_data(self):
        """备份数据"""
        # 选择保存位置
        backup_path = filedialog.askdirectory(title="选择备份保存位置")
        
        if not backup_path:
            return
        
        try:
            if backup_database(self.db.db_path, backup_path):
                messagebox.showinfo(
                    "成功",
                    f"数据已备份到：\n{backup_path}"
                )
            else:
                messagebox.showerror("错误", "备份失败")
        except Exception as e:
            messagebox.showerror("错误", f"备份失败：{str(e)}")
    
    def restore_data(self):
        """恢复数据"""
        # 警告
        result = messagebox.askyesnocancel(
            "警告",
            "恢复数据将覆盖当前所有数据！\n建议先备份当前数据。\n\n是否继续？"
        )
        
        if not result:
            return
        
        # 选择备份文件
        backup_file = filedialog.askopenfilename(
            title="选择备份文件",
            filetypes=[("数据库文件", "*.db"), ("所有文件", "*.*")]
        )
        
        if not backup_file:
            return
        
        try:
            if restore_database(backup_file, self.db.db_path):
                messagebox.showinfo(
                    "成功",
                    "数据已恢复！\n请重启程序以加载新数据。"
                )
            else:
                messagebox.showerror("错误", "恢复失败")
        except Exception as e:
            messagebox.showerror("错误", f"恢复失败：{str(e)}")
    
    def export_excel(self):
        """导出Excel"""
        # 选择保存位置
        excel_path = filedialog.asksaveasfilename(
            title="保存Excel文件",
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx"), ("所有文件", "*.*")]
        )
        
        if not excel_path:
            return
        
        try:
            # 准备数据
            projects = self.db.get_all_projects(include_archived=True)
            
            export_data = {
                'projects': []
            }
            
            # 收集项目统计
            for project in projects:
                stats = self.db.get_project_statistics(project['id'])
                export_data['projects'].append({
                    'name': project['name'],
                    'type': project['type'],
                    'status': project['status'],
                    'total_expense': stats['total_expense'],
                    'total_income': stats['total_income'],
                    'total_profit': stats['total_profit'],
                    'roi': stats['roi']
                })
            
            # 收集详细数据
            export_data['details'] = {}
            for project in projects:
                project_detail = {
                    'type': project['type'],
                    'expenses': self.db.get_project_expenses(project['id'])
                }
                
                if project['type'] == 'normal':
                    project_detail['incomes'] = self.db.get_project_normal_incomes(project['id'])
                else:
                    project_detail['sales'] = self.db.get_project_ecommerce_sales(project['id'])
                
                export_data['details'][project['name']] = project_detail
            
            # 导出
            if export_to_excel(export_data, excel_path):
                messagebox.showinfo(
                    "成功",
                    f"数据已导出到：\n{excel_path}"
                )
            else:
                messagebox.showerror("错误", "导出失败")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败：{str(e)}")
    
    def add_category(self):
        """添加分类"""
        dialog = CategoryDialog(self, self.db, None)
        self.wait_window(dialog)
        self.refresh_categories()
    
    def edit_category(self, category):
        """编辑分类"""
        dialog = CategoryDialog(self, self.db, category)
        self.wait_window(dialog)
        self.refresh_categories()
    
    def delete_category(self, category):
        """删除分类"""
        result = messagebox.askyesno(
            "确认删除",
            f"确定要删除分类「{category['name']}」吗？\n注意：删除后使用该分类的历史记录不会被删除，但将无法继续使用该分类。"
        )
        
        if result:
            if self.db.delete_category(category['id']):
                messagebox.showinfo("成功", "分类已删除")
                self.refresh_categories()
            else:
                messagebox.showerror("错误", "删除失败")
    
    def move_category_up(self, category):
        """上移分类"""
        if self.db.move_category_up(category['id']):
            self.refresh_categories()
    
    def move_category_down(self, category):
        """下移分类"""
        if self.db.move_category_down(category['id']):
            self.refresh_categories()


class CategoryDialog(ctk.CTkToplevel):
    """分类编辑对话框"""
    def __init__(self, parent, db, category=None):
        super().__init__(parent)
        self.db = db
        self.category = category
        self.is_edit = category is not None
        
        self.title("编辑分类" if self.is_edit else "添加分类")
        self.geometry("350x200")
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        # 窗口居中
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (350 // 2)
        y = (self.winfo_screenheight() // 2) - (200 // 2)
        self.geometry(f"350x200+{x}+{y}")
        
        self.create_widgets()
        
        # 如果是编辑，填充数据
        if self.is_edit:
            self.entry_name.insert(0, category['name'])
    
    def create_widgets(self):
        """创建控件"""
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # 分类名称
        ctk.CTkLabel(
            main_frame,
            text="分类名称 *",
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", pady=(5, 3))
        
        self.entry_name = ctk.CTkEntry(
            main_frame,
            placeholder_text="请输入分类名称"
        )
        self.entry_name.pack(fill="x", pady=(0, 15))
        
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
    
    def save(self):
        """保存"""
        name = self.entry_name.get().strip()
        
        if not name:
            messagebox.showerror("错误", "请输入分类名称")
            return
        
        try:
            if self.is_edit:
                # 编辑分类
                if self.db.update_category(self.category['id'], name):
                    messagebox.showinfo("成功", "分类已更新")
                    self.destroy()
                else:
                    messagebox.showerror("错误", "更新失败，分类名称可能已存在")
            else:
                # 添加分类
                category_id = self.db.add_category(name)
                
                if category_id > 0:
                    messagebox.showinfo("成功", "分类已添加")
                    self.destroy()
                elif category_id == -1:
                    messagebox.showerror("错误", "分类名称已存在")
                else:
                    messagebox.showerror("错误", "添加失败")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败：{str(e)}")

