"""
工具函数模块
"""
import os
import shutil
from datetime import datetime
from typing import Optional

def format_currency(amount: float) -> str:
    """格式化金额为 ¥1,234.56 格式"""
    return f"¥{amount:,.2f}"

def format_date(date_str: Optional[str]) -> str:
    """格式化日期显示"""
    if not date_str:
        return ""
    try:
        # 尝试解析日期
        if ' ' in date_str:
            # 包含时间
            dt = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            return dt.strftime('%Y-%m-%d')
        else:
            return date_str
    except:
        return date_str

def validate_positive_number(value: str) -> bool:
    """验证是否为正数"""
    try:
        num = float(value)
        return num > 0
    except:
        return False

def validate_positive_integer(value: str) -> bool:
    """验证是否为正整数"""
    try:
        num = int(value)
        return num > 0
    except:
        return False

def backup_database(db_path: str, backup_path: str) -> bool:
    """备份数据库"""
    try:
        if not os.path.exists(db_path):
            return False
        
        # 创建备份文件名（包含时间戳）
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = os.path.join(backup_path, f"money_backup_{timestamp}.db")
        
        # 复制数据库文件
        shutil.copy2(db_path, backup_file)
        return True
    except Exception as e:
        print(f"备份失败: {e}")
        return False

def restore_database(backup_file: str, db_path: str) -> bool:
    """恢复数据库"""
    try:
        if not os.path.exists(backup_file):
            return False
        
        # 备份当前数据库（以防万一）
        if os.path.exists(db_path):
            temp_backup = db_path + '.temp_backup'
            shutil.copy2(db_path, temp_backup)
        
        # 恢复数据库
        shutil.copy2(backup_file, db_path)
        
        # 删除临时备份
        if os.path.exists(db_path + '.temp_backup'):
            os.remove(db_path + '.temp_backup')
        
        return True
    except Exception as e:
        print(f"恢复失败: {e}")
        # 如果失败，尝试恢复临时备份
        if os.path.exists(db_path + '.temp_backup'):
            shutil.copy2(db_path + '.temp_backup', db_path)
            os.remove(db_path + '.temp_backup')
        return False

def export_to_excel(data: dict, excel_path: str) -> bool:
    """导出数据到Excel"""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        
        wb = Workbook()
        
        # 删除默认工作表
        if 'Sheet' in wb.sheetnames:
            wb.remove(wb['Sheet'])
        
        # 创建项目汇总表
        ws_summary = wb.create_sheet('项目汇总')
        ws_summary.append(['项目名称', '项目类型', '总投入', '总收入', '净利润', 'ROI(%)', '状态'])
        
        for project in data.get('projects', []):
            project_type_str = '电商项目' if project.get('type') == 'ecommerce' else '普通项目'
            status_str = {'active': '进行中', 'ended': '已结束', 'archived': '已归档'}.get(project.get('status', ''), '')
            
            ws_summary.append([
                project.get('name', ''),
                project_type_str,
                project.get('total_expense', 0),
                project.get('total_income', 0),
                project.get('total_profit', 0),
                round(project.get('roi', 0), 2),
                status_str
            ])
        
        # 设置表头样式
        header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_font = Font(bold=True, color='FFFFFF')
        
        for cell in ws_summary[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center')
        
        # 创建详细数据表（如果有）
        if 'details' in data:
            for project_name, project_data in data['details'].items():
                # 创建项目工作表
                ws = wb.create_sheet(project_name[:31])  # Excel工作表名称限制31个字符
                
                # 支出记录
                ws.append(['支出记录'])
                ws.append(['日期', '分类', '金额', '备注'])
                
                for expense in project_data.get('expenses', []):
                    ws.append([
                        expense.get('expense_date', ''),
                        expense.get('category_name', ''),
                        expense.get('amount', 0),
                        expense.get('note', '')
                    ])
                
                ws.append([])  # 空行
                
                # 收入记录
                if project_data.get('type') == 'normal':
                    ws.append(['收入记录'])
                    ws.append(['日期', '金额', '备注'])
                    
                    for income in project_data.get('incomes', []):
                        ws.append([
                            income.get('income_date', ''),
                            income.get('amount', 0),
                            income.get('note', '')
                        ])
                else:
                    ws.append(['销售记录'])
                    ws.append(['日期', '商品名称', '售价', '成本', '数量', '利润', '备注'])
                    
                    for sale in project_data.get('sales', []):
                        profit = (sale.get('price', 0) - sale.get('cost', 0)) * sale.get('quantity', 0)
                        ws.append([
                            sale.get('sale_date', ''),
                            sale.get('product_name', ''),
                            sale.get('price', 0),
                            sale.get('cost', 0),
                            sale.get('quantity', 0),
                            profit,
                            sale.get('note', '')
                        ])
        
        wb.save(excel_path)
        return True
    except Exception as e:
        print(f"导出Excel失败: {e}")
        return False

def get_project_type_name(project_type: str) -> str:
    """获取项目类型中文名"""
    return '电商项目' if project_type == 'ecommerce' else '普通项目'

def get_project_status_name(status: str) -> str:
    """获取项目状态中文名"""
    status_map = {
        'active': '进行中',
        'ended': '已结束',
        'archived': '已归档'
    }
    return status_map.get(status, status)

