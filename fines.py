import tkinter as tk
from tkinter import ttk, messagebox
from utils import TableFrame, EntryDialog, ComboBoxDialog, show_error, show_info, show_warning, format_money, create_colored_button

class FineManagementFrame(ttk.Frame):
    """罚款管理界面"""
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.pack(fill=tk.BOTH, expand=True)
        
        # 创建标题
        title_label = ttk.Label(self, text="罚款管理", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # 创建按钮框架
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        create_colored_button(button_frame, "➕ 添加罚款", self.add_fine, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🗑️ 删除罚款", self.delete_fine, 'danger').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "📋 删除历史", self.show_delete_history, 'warning').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🔄 刷新", self.refresh, 'secondary').pack(side=tk.LEFT, padx=8)
        
        # 创建表格
        columns = ('罚款记录号', '借阅记录编号', '罚款金额')
        headings = ('罚款记录号', '借阅记录编号', '罚款金额')
        self.table = TableFrame(self, columns, headings)
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 加载数据
        self.refresh()
    
    def refresh(self):
        """刷新表格数据"""
        self.table.clear()
        
        # 获取所有罚款记录
        fines = self.db.get_all_fines()
        if not fines:
            return
        
        # 添加数据到表格
        for fine in fines:
            self.table.add_row((
                fine['罚款记录号'],
                fine['借阅记录编号'],
                format_money(fine['罚款金额'])
            ))
    
    def add_fine(self):
        """添加罚款"""
        # 获取所有借阅记录
        borrow_records = self.db.get_all_borrow_records()
        if not borrow_records:
            show_error("没有可用的借阅记录")
            return
        
        # 过滤出已归还的记录
        returned_records = [record for record in borrow_records if record['归还日期'] is not None]
        
        if not returned_records:
            show_error("没有已归还的借阅记录")
            return
        
        # 创建借阅记录选择对话框
        record_values = [f"{record['借阅记录编号']} - {record['索书号']} (归还日期: {record['归还日期']})" for record in returned_records]
        record_dialog = ComboBoxDialog(self, "选择借阅记录", "请选择借阅记录:", record_values)
        self.wait_window(record_dialog)
        
        if not record_dialog.result:
            return
        
        # 获取借阅记录ID
        borrow_id = record_dialog.result.split(' - ')[0]
        
        # 检查是否已有罚款记录
        existing_fine = self.db.get_fine_by_borrow_id(borrow_id)
        if existing_fine:
            show_error("该借阅记录已有罚款记录")
            return
        
        # 创建输入对话框
        fields = {
            '罚款金额': '罚款金额:'
        }
        
        dialog = EntryDialog(self, "添加罚款", fields)
        self.wait_window(dialog)
        
        if dialog.result:
            try:
                # 创建罚款数据
                fine_data = {
                    '借阅记录编号': int(borrow_id),
                    '罚款金额': float(dialog.result['罚款金额'])
                }
                
                # 添加罚款
                result = self.db.add_fine(fine_data)
                if result:
                    show_info("添加罚款成功")
                    self.refresh()
                else:
                    show_error("添加罚款失败")
            except ValueError:
                show_error("请输入有效的数字")
            except Exception as e:
                show_error(f"添加罚款时出错: {str(e)}")

    def delete_fine(self):
        """删除罚款记录 - 禁用独立删除，必须通过借阅记录删除"""
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要删除的罚款记录")
            return
        
        values = selected_item['values']
        fine_id = values[0]
        borrow_id = values[1]
        
        show_info(f"罚款记录必须与关联的借阅记录一起删除\n\n请到【借阅管理】中删除借阅记录 {borrow_id}，\n关联的罚款记录 {fine_id} 会自动被删除")

    def show_delete_history(self):
        """显示删除历史"""
        history = self.db.get_delete_history_by_table('fines')
        if not history:
            show_info("暂无删除记录")
            return
        
        history_window = tk.Toplevel(self)
        history_window.title("罚款记录删除历史")
        history_window.geometry("800x550")
        
        title_label = ttk.Label(history_window, text="罚款记录删除历史", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)
        
        # 添加说明文字
        info_frame = ttk.Frame(history_window)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        info_label = ttk.Label(info_frame, text="ℹ️  说明：罚款记录是随借阅记录一起删除的。\n如需恢复，请到【借阅管理】中恢复对应的借阅记录，罚款记录会自动一起恢复。", 
                               font=("Arial", 10), foreground="#0066CC")
        info_label.pack(anchor=tk.W, fill=tk.X)
        
        table_frame = ttk.Frame(history_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ('删除记录号', '罚款ID', '借阅ID', '罚款金额', '删除时间')
        tree = ttk.Treeview(table_frame, columns=columns, height=15, show='tree headings')
        tree.pack(fill=tk.BOTH, expand=True)
        
        tree.column('#0', width=0, stretch=tk.NO)
        for col in columns:
            tree.column(col, anchor=tk.W, width=140)
            tree.heading(col, text=col, anchor=tk.W)
        
        import json
        for record in history:
            data = json.loads(record['原始数据'])
            tree.insert('', 'end', values=(
                record['删除记录号'],
                data.get('罚款记录号', ''),
                data.get('借阅记录编号', ''),
                format_money(data.get('罚款金额', 0)),
                record['删除时间']
            ))
        
        button_frame = ttk.Frame(history_window)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        create_colored_button(button_frame, "✕ 关闭", history_window.destroy, 'secondary').pack(side=tk.LEFT, padx=8) 