"""
数据库管理模块
"""
import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple

class Database:
    def __init__(self, db_path: str = "money.db"):
        """初始化数据库连接"""
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """获取数据库连接"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """初始化数据库表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 项目表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('normal', 'ecommerce')),
                start_date TEXT NOT NULL,
                end_date TEXT,
                status TEXT NOT NULL CHECK(status IN ('active', 'ended', 'archived')),
                description TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # 支出分类表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expense_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                is_custom INTEGER NOT NULL DEFAULT 0,
                sort_order INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        ''')
        
        # 为已存在的表添加 sort_order 字段（如果不存在）
        try:
            cursor.execute('ALTER TABLE expense_categories ADD COLUMN sort_order INTEGER NOT NULL DEFAULT 0')
        except:
            pass  # 字段已存在
        
        # 支出记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category_id INTEGER NOT NULL,
                expense_date TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE,
                FOREIGN KEY (category_id) REFERENCES expense_categories (id)
            )
        ''')
        
        # 普通收入表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS normal_incomes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                income_date TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        ''')
        
        # 电商销售记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ecommerce_sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                price REAL NOT NULL,
                cost REAL NOT NULL,
                quantity INTEGER NOT NULL,
                sale_date TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        ''')
        
        conn.commit()
        
        # 初始化预设支出分类
        self._init_default_categories(cursor)
        conn.commit()
        conn.close()
    
    def _init_default_categories(self, cursor):
        """初始化预设支出分类"""
        default_categories = [
            '广告费',
            '软件工具费用',
            'AI使用费用',
            '其他'
        ]
        
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        for idx, category in enumerate(default_categories):
            cursor.execute('''
                INSERT OR IGNORE INTO expense_categories (name, is_custom, sort_order, created_at)
                VALUES (?, 0, ?, ?)
            ''', (category, idx, now))
    
    # ==================== 项目管理 ====================
    
    def add_project(self, name: str, project_type: str, start_date: str, 
                    description: str = '') -> int:
        """添加项目"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO projects (name, type, start_date, status, description, created_at, updated_at)
            VALUES (?, ?, ?, 'active', ?, ?, ?)
        ''', (name, project_type, start_date, description, now, now))
        
        project_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return project_id
    
    def update_project(self, project_id: int, name: str, project_type: str, 
                       start_date: str, end_date: Optional[str], status: str, 
                       description: str) -> bool:
        """更新项目"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            UPDATE projects 
            SET name=?, type=?, start_date=?, end_date=?, status=?, description=?, updated_at=?
            WHERE id=?
        ''', (name, project_type, start_date, end_date, status, description, now, project_id))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def delete_project(self, project_id: int) -> bool:
        """删除项目"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM projects WHERE id=?', (project_id,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def archive_project(self, project_id: int) -> bool:
        """归档项目"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            UPDATE projects SET status='archived', updated_at=? WHERE id=?
        ''', (now, project_id))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def get_all_projects(self, include_archived: bool = False) -> List[Dict]:
        """获取所有项目"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if include_archived:
            cursor.execute('SELECT * FROM projects ORDER BY created_at DESC')
        else:
            cursor.execute('''
                SELECT * FROM projects 
                WHERE status != 'archived' 
                ORDER BY created_at DESC
            ''')
        
        columns = [description[0] for description in cursor.description]
        projects = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        return projects
    
    def get_project(self, project_id: int) -> Optional[Dict]:
        """获取单个项目"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM projects WHERE id=?', (project_id,))
        
        row = cursor.fetchone()
        if row:
            columns = [description[0] for description in cursor.description]
            project = dict(zip(columns, row))
        else:
            project = None
        
        conn.close()
        return project
    
    # ==================== 支出分类管理 ====================
    
    def get_all_categories(self) -> List[Dict]:
        """获取所有支出分类"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM expense_categories ORDER BY sort_order, id')
        
        columns = [description[0] for description in cursor.description]
        categories = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        return categories
    
    def add_category(self, name: str) -> int:
        """添加自定义分类"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        try:
            # 获取当前最大排序值
            cursor.execute('SELECT MAX(sort_order) FROM expense_categories')
            max_order = cursor.fetchone()[0] or 0
            
            cursor.execute('''
                INSERT INTO expense_categories (name, is_custom, sort_order, created_at)
                VALUES (?, 1, ?, ?)
            ''', (name, max_order + 1, now))
            category_id = cursor.lastrowid
            conn.commit()
        except sqlite3.IntegrityError:
            category_id = -1  # 分类已存在
        finally:
            conn.close()
        
        return category_id
    
    def update_category(self, category_id: int, name: str) -> bool:
        """更新分类名称"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE expense_categories 
                SET name=?
                WHERE id=?
            ''', (name, category_id))
            success = cursor.rowcount > 0
            conn.commit()
        except sqlite3.IntegrityError:
            success = False  # 分类名已存在
        finally:
            conn.close()
        
        return success
    
    def delete_category(self, category_id: int) -> bool:
        """删除分类（包括预设和自定义）"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM expense_categories 
            WHERE id=?
        ''', (category_id,))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def move_category_up(self, category_id: int) -> bool:
        """上移分类"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取当前分类的排序值
        cursor.execute('SELECT sort_order FROM expense_categories WHERE id=?', (category_id,))
        result = cursor.fetchone()
        if not result:
            conn.close()
            return False
        
        current_order = result[0]
        
        # 找到上一个分类
        cursor.execute('''
            SELECT id, sort_order FROM expense_categories 
            WHERE sort_order < ? 
            ORDER BY sort_order DESC 
            LIMIT 1
        ''', (current_order,))
        prev_result = cursor.fetchone()
        
        if prev_result:
            prev_id, prev_order = prev_result
            # 交换排序值
            cursor.execute('UPDATE expense_categories SET sort_order=? WHERE id=?', (prev_order, category_id))
            cursor.execute('UPDATE expense_categories SET sort_order=? WHERE id=?', (current_order, prev_id))
            conn.commit()
            conn.close()
            return True
        
        conn.close()
        return False
    
    def move_category_down(self, category_id: int) -> bool:
        """下移分类"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取当前分类的排序值
        cursor.execute('SELECT sort_order FROM expense_categories WHERE id=?', (category_id,))
        result = cursor.fetchone()
        if not result:
            conn.close()
            return False
        
        current_order = result[0]
        
        # 找到下一个分类
        cursor.execute('''
            SELECT id, sort_order FROM expense_categories 
            WHERE sort_order > ? 
            ORDER BY sort_order ASC 
            LIMIT 1
        ''', (current_order,))
        next_result = cursor.fetchone()
        
        if next_result:
            next_id, next_order = next_result
            # 交换排序值
            cursor.execute('UPDATE expense_categories SET sort_order=? WHERE id=?', (next_order, category_id))
            cursor.execute('UPDATE expense_categories SET sort_order=? WHERE id=?', (current_order, next_id))
            conn.commit()
            conn.close()
            return True
        
        conn.close()
        return False
    
    # ==================== 支出管理 ====================
    
    def add_expense(self, project_id: int, amount: float, category_id: int,
                    expense_date: str, note: str = '') -> int:
        """添加支出记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO expenses (project_id, amount, category_id, expense_date, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (project_id, amount, category_id, expense_date, note, now, now))
        
        expense_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return expense_id
    
    def update_expense(self, expense_id: int, amount: float, category_id: int,
                       expense_date: str, note: str) -> bool:
        """更新支出记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            UPDATE expenses 
            SET amount=?, category_id=?, expense_date=?, note=?, updated_at=?
            WHERE id=?
        ''', (amount, category_id, expense_date, note, now, expense_id))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def delete_expense(self, expense_id: int) -> bool:
        """删除支出记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM expenses WHERE id=?', (expense_id,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def get_project_expenses(self, project_id: int) -> List[Dict]:
        """获取项目的所有支出"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT e.*, c.name as category_name
            FROM expenses e
            JOIN expense_categories c ON e.category_id = c.id
            WHERE e.project_id = ?
            ORDER BY e.expense_date DESC
        ''', (project_id,))
        
        columns = [description[0] for description in cursor.description]
        expenses = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        return expenses
    
    # ==================== 普通收入管理 ====================
    
    def add_normal_income(self, project_id: int, amount: float, 
                          income_date: str, note: str = '') -> int:
        """添加普通收入"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO normal_incomes (project_id, amount, income_date, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (project_id, amount, income_date, note, now, now))
        
        income_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return income_id
    
    def update_normal_income(self, income_id: int, amount: float,
                             income_date: str, note: str) -> bool:
        """更新普通收入"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            UPDATE normal_incomes 
            SET amount=?, income_date=?, note=?, updated_at=?
            WHERE id=?
        ''', (amount, income_date, note, now, income_id))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def delete_normal_income(self, income_id: int) -> bool:
        """删除普通收入"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM normal_incomes WHERE id=?', (income_id,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def get_project_normal_incomes(self, project_id: int) -> List[Dict]:
        """获取项目的所有普通收入"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM normal_incomes
            WHERE project_id = ?
            ORDER BY income_date DESC
        ''', (project_id,))
        
        columns = [description[0] for description in cursor.description]
        incomes = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        return incomes
    
    # ==================== 电商销售管理 ====================
    
    def add_ecommerce_sale(self, project_id: int, product_name: str, price: float,
                           cost: float, quantity: int, sale_date: str, note: str = '') -> int:
        """添加电商销售记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO ecommerce_sales 
            (project_id, product_name, price, cost, quantity, sale_date, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (project_id, product_name, price, cost, quantity, sale_date, note, now, now))
        
        sale_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return sale_id
    
    def update_ecommerce_sale(self, sale_id: int, product_name: str, price: float,
                              cost: float, quantity: int, sale_date: str, note: str) -> bool:
        """更新电商销售记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            UPDATE ecommerce_sales 
            SET product_name=?, price=?, cost=?, quantity=?, sale_date=?, note=?, updated_at=?
            WHERE id=?
        ''', (product_name, price, cost, quantity, sale_date, note, now, sale_id))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def delete_ecommerce_sale(self, sale_id: int) -> bool:
        """删除电商销售记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM ecommerce_sales WHERE id=?', (sale_id,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def get_project_ecommerce_sales(self, project_id: int) -> List[Dict]:
        """获取项目的所有电商销售记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM ecommerce_sales
            WHERE project_id = ?
            ORDER BY sale_date DESC
        ''', (project_id,))
        
        columns = [description[0] for description in cursor.description]
        sales = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        return sales
    
    # ==================== 统计分析 ====================
    
    def get_project_statistics(self, project_id: int) -> Dict:
        """获取项目统计数据"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取项目信息
        project = self.get_project(project_id)
        if not project:
            conn.close()
            return {}
        
        # 总支出
        cursor.execute('''
            SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE project_id = ?
        ''', (project_id,))
        total_expense = cursor.fetchone()[0]
        
        stats = {
            'total_expense': total_expense,
            'total_income': 0,
            'total_profit': 0,
            'roi': 0
        }
        
        if project['type'] == 'normal':
            # 普通项目收入
            cursor.execute('''
                SELECT COALESCE(SUM(amount), 0) FROM normal_incomes WHERE project_id = ?
            ''', (project_id,))
            total_income = cursor.fetchone()[0]
            stats['total_income'] = total_income
            
        else:  # ecommerce
            # 电商项目收入和利润
            cursor.execute('''
                SELECT 
                    COALESCE(SUM(price * quantity), 0) as revenue,
                    COALESCE(SUM((price - cost) * quantity), 0) as gross_profit
                FROM ecommerce_sales 
                WHERE project_id = ?
            ''', (project_id,))
            row = cursor.fetchone()
            stats['total_income'] = row[0]
            stats['gross_profit'] = row[1]  # 毛利润
        
        # 净利润
        if project['type'] == 'normal':
            stats['total_profit'] = stats['total_income'] - total_expense
        else:
            stats['total_profit'] = stats['gross_profit'] - total_expense
        
        # ROI
        if total_expense > 0:
            stats['roi'] = (stats['total_profit'] / total_expense) * 100
        
        conn.close()
        return stats
    
    def get_all_projects_statistics(self) -> Dict:
        """获取所有项目的统计数据"""
        projects = self.get_all_projects(include_archived=False)
        
        total_stats = {
            'total_expense': 0,
            'total_income': 0,
            'total_profit': 0,
            'active_projects': 0,
            'projects': []
        }
        
        for project in projects:
            stats = self.get_project_statistics(project['id'])
            stats['project_name'] = project['name']
            stats['project_type'] = project['type']
            total_stats['projects'].append(stats)
            
            total_stats['total_expense'] += stats['total_expense']
            total_stats['total_income'] += stats['total_income']
            total_stats['total_profit'] += stats['total_profit']
            
            if project['status'] == 'active':
                total_stats['active_projects'] += 1
        
        if total_stats['total_expense'] > 0:
            total_stats['roi'] = (total_stats['total_profit'] / total_stats['total_expense']) * 100
        else:
            total_stats['roi'] = 0
        
        return total_stats
    
    def get_time_based_statistics(self, period: str = 'month') -> List[Dict]:
        """
        获取基于时间的统计数据
        period: 'month', 'quarter', 'year'
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 根据周期设置日期格式
        if period == 'month':
            date_format = '%Y-%m'
        elif period == 'quarter':
            # SQLite 没有直接的季度函数，我们需要自己处理
            date_format = '%Y'
        else:  # year
            date_format = '%Y'
        
        stats = []
        
        if period == 'quarter':
            # 季度统计比较复杂，需要特殊处理
            cursor.execute('''
                SELECT 
                    strftime('%Y', expense_date) as year,
                    CASE 
                        WHEN CAST(strftime('%m', expense_date) AS INTEGER) BETWEEN 1 AND 3 THEN 'Q1'
                        WHEN CAST(strftime('%m', expense_date) AS INTEGER) BETWEEN 4 AND 6 THEN 'Q2'
                        WHEN CAST(strftime('%m', expense_date) AS INTEGER) BETWEEN 7 AND 9 THEN 'Q3'
                        ELSE 'Q4'
                    END as quarter,
                    SUM(amount) as total_expense
                FROM expenses
                GROUP BY year, quarter
                ORDER BY year, quarter
            ''')
            expense_data = {f"{row[0]}-{row[1]}": row[2] for row in cursor.fetchall()}
            
            # 普通收入
            cursor.execute('''
                SELECT 
                    strftime('%Y', income_date) as year,
                    CASE 
                        WHEN CAST(strftime('%m', income_date) AS INTEGER) BETWEEN 1 AND 3 THEN 'Q1'
                        WHEN CAST(strftime('%m', income_date) AS INTEGER) BETWEEN 4 AND 6 THEN 'Q2'
                        WHEN CAST(strftime('%m', income_date) AS INTEGER) BETWEEN 7 AND 9 THEN 'Q3'
                        ELSE 'Q4'
                    END as quarter,
                    SUM(amount) as total_income
                FROM normal_incomes
                GROUP BY year, quarter
            ''')
            normal_income_data = {f"{row[0]}-{row[1]}": row[2] for row in cursor.fetchall()}
            
            # 电商收入
            cursor.execute('''
                SELECT 
                    strftime('%Y', sale_date) as year,
                    CASE 
                        WHEN CAST(strftime('%m', sale_date) AS INTEGER) BETWEEN 1 AND 3 THEN 'Q1'
                        WHEN CAST(strftime('%m', sale_date) AS INTEGER) BETWEEN 4 AND 6 THEN 'Q2'
                        WHEN CAST(strftime('%m', sale_date) AS INTEGER) BETWEEN 7 AND 9 THEN 'Q3'
                        ELSE 'Q4'
                    END as quarter,
                    SUM(price * quantity) as revenue,
                    SUM((price - cost) * quantity) as profit
                FROM ecommerce_sales
                GROUP BY year, quarter
            ''')
            ecom_data = {f"{row[0]}-{row[1]}": {'revenue': row[2], 'profit': row[3]} for row in cursor.fetchall()}
            
            # 合并所有时间段
            all_periods = set(expense_data.keys()) | set(normal_income_data.keys()) | set(ecom_data.keys())
            
            for period_key in sorted(all_periods):
                expense = expense_data.get(period_key, 0)
                normal_income = normal_income_data.get(period_key, 0)
                ecom_info = ecom_data.get(period_key, {'revenue': 0, 'profit': 0})
                
                total_income = normal_income + ecom_info['revenue']
                total_profit = normal_income + ecom_info['profit'] - expense
                
                stats.append({
                    'period': period_key,
                    'expense': expense,
                    'income': total_income,
                    'profit': total_profit
                })
        else:
            # 月度和年度统计
            cursor.execute(f'''
                SELECT 
                    strftime('{date_format}', expense_date) as period,
                    SUM(amount) as total_expense
                FROM expenses
                GROUP BY period
                ORDER BY period
            ''')
            expense_data = {row[0]: row[1] for row in cursor.fetchall()}
            
            # 普通收入
            cursor.execute(f'''
                SELECT 
                    strftime('{date_format}', income_date) as period,
                    SUM(amount) as total_income
                FROM normal_incomes
                GROUP BY period
            ''')
            normal_income_data = {row[0]: row[1] for row in cursor.fetchall()}
            
            # 电商收入
            cursor.execute(f'''
                SELECT 
                    strftime('{date_format}', sale_date) as period,
                    SUM(price * quantity) as revenue,
                    SUM((price - cost) * quantity) as profit
                FROM ecommerce_sales
                GROUP BY period
            ''')
            ecom_data = {row[0]: {'revenue': row[1], 'profit': row[2]} for row in cursor.fetchall()}
            
            # 合并所有时间段
            all_periods = set(expense_data.keys()) | set(normal_income_data.keys()) | set(ecom_data.keys())
            
            for period_key in sorted(all_periods):
                expense = expense_data.get(period_key, 0)
                normal_income = normal_income_data.get(period_key, 0)
                ecom_info = ecom_data.get(period_key, {'revenue': 0, 'profit': 0})
                
                total_income = normal_income + ecom_info['revenue']
                total_profit = normal_income + ecom_info['profit'] - expense
                
                stats.append({
                    'period': period_key,
                    'expense': expense,
                    'income': total_income,
                    'profit': total_profit
                })
        
        conn.close()
        return stats

