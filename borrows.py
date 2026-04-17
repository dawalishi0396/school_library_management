import tkinter as tk
from tkinter import ttk, messagebox
from utils import TableFrame, EntryDialog, ComboBoxDialog, show_error, show_info, show_warning, format_date, create_colored_button

class BorrowManagementFrame(ttk.Frame):
    """借阅管理界面"""
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.pack(fill=tk.BOTH, expand=True)
        
        # 创建标题
        title_label = ttk.Label(self, text="借阅管理", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # 创建按钮框架
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        create_colored_button(button_frame, "📤 借阅图书", self.borrow_book, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🗑️ 删除记录", self.delete_borrow_record, 'danger').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "📋 删除历史", self.show_delete_history, 'warning').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🔄 刷新", self.refresh, 'secondary').pack(side=tk.LEFT, padx=8)
        
        # 创建表格
        columns = ('借阅记录编号', '读者卡号', '索书号', '借阅日期', '应还日期', '归还日期')
        headings = ('借阅记录编号', '读者卡号', '索书号', '借阅日期', '应还日期', '归还日期')
        self.table = TableFrame(self, columns, headings)
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 加载数据
        self.refresh()
    
    def refresh(self):
        """刷新表格数据"""
        self.table.clear()
        
        try:
            # 获取所有借阅记录
            borrow_records = self.db.get_all_borrow_records()
            
            # 检查数据库连接是否成功
            if borrow_records is None:
                show_error("未能连接到数据库，请检查数据库连接")
                return
            
            # 如果没有记录，则不显示任何内容（这是正常的）
            if len(borrow_records) == 0:
                return
            
            # 添加数据到表格
            for record in borrow_records:
                self.table.add_row((
                    record['借阅记录编号'],
                    record['读者卡号'],
                    record['索书号'],
                    format_date(record['借阅日期']),
                    format_date(record['应还日期']),
                    format_date(record['归还日期']) if record['归还日期'] else '未归还'
                ))
        except Exception as e:
            show_error(f"加载借阅记录失败: {str(e)}")
    
    def borrow_book(self):
        """借阅图书"""
        # 获取所有读者
        readers = self.db.get_all_readers()
        if not readers:
            show_error("没有可用的读者")
            return
        
        # 获取所有可借阅的图书
        books = self.db.get_all_books()
        available_books = [book for book in books if book['在库数量'] > 0]
        
        if not available_books:
            show_error("没有可借阅的图书")
            return
        
        # 创建读者选择对话框
        reader_values = [f"{reader['读者卡号']} - {reader['姓名']}" for reader in readers]
        reader_dialog = ComboBoxDialog(self, "选择读者", "请选择读者:", reader_values)
        self.wait_window(reader_dialog)
        
        if not reader_dialog.result:
            return
        
        # 获取读者ID
        reader_id = reader_dialog.result.split(' - ')[0]
        
        # 创建图书选择对话框
        book_values = [f"{book['索书号']} - {book['书名']} (在库: {book['在库数量']})" for book in available_books]
        book_dialog = ComboBoxDialog(self, "选择图书", "请选择图书:", book_values)
        self.wait_window(book_dialog)
        
        if not book_dialog.result:
            return
        
        # 获取图书ID
        book_id = book_dialog.result.split(' - ')[0]
        
        # 调用借书存储过程
        result = self.db.borrow_book(reader_id, book_id)
        
        try:
            if result and len(result) >= 1:
                for res_set in result:
                    if len(res_set) > 0 and isinstance(res_set[0], dict):
                        output_params = res_set[0]
                        success = output_params.get('p_success', False)
                        message = output_params.get('p_message', '')
                        
                        if success:
                            show_info(message)
                            self.refresh()
                        else:
                            show_error(message)
                        return
                        
            show_error("借阅图书失败: 未能获取操作结果")
        except Exception as e:
            show_error(f"借阅图书失败: {str(e)}")

    def delete_borrow_record(self):
        """删除借阅记录"""
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要删除的借阅记录")
            return
        
        values = selected_item['values']
        borrow_id = values[0]
        
        if messagebox.askyesno("确认删除", f"确定要删除借阅记录 {borrow_id} 吗？\n删除后可以从删除历史恢复"):
            result = self.db.delete_borrow_record_with_history(borrow_id, reason='用户手动删除')
            if result:
                show_info("删除借阅记录成功\n可以在删除历史中恢复")
                self.refresh()
            else:
                show_error("删除借阅记录失败")

    def show_delete_history(self):
        """显示删除历史"""
        history = self.db.get_delete_history_by_table('borrow_records')
        if not history:
            show_info("暂无删除记录")
            return
        
        history_window = tk.Toplevel(self)
        history_window.title("借阅记录删除历史")
        history_window.geometry("900x500")
        
        title_label = ttk.Label(history_window, text="借阅记录删除历史", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)
        
        table_frame = ttk.Frame(history_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ('删除记录号', '借阅ID', '读者卡号', '索书号', '借阅日期', '应还日期', '删除时间')
        tree = ttk.Treeview(table_frame, columns=columns, height=15, show='tree headings')
        tree.pack(fill=tk.BOTH, expand=True)
        
        tree.column('#0', width=0, stretch=tk.NO)
        for col in columns:
            tree.column(col, anchor=tk.W, width=130)
            tree.heading(col, text=col, anchor=tk.W)
        
        import json
        for record in history:
            data = json.loads(record['原始数据'])
            tree.insert('', 'end', values=(
                record['删除记录号'],
                data.get('借阅记录编号', ''),
                data.get('读者卡号', ''),
                data.get('索书号', ''),
                format_date(data.get('借阅日期', '')),
                format_date(data.get('应还日期', '')),
                record['删除时间']
            ))
        
        button_frame = ttk.Frame(history_window)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        def restore_selected():
            selected = tree.selection()
            if not selected:
                show_warning("请先选择要恢复的记录")
                return
            
            values = tree.item(selected[0])['values']
            history_id = values[0]
            
            if messagebox.askyesno("确认恢复", "确定要恢复这条借阅记录吗？"):
                if self.db.restore_borrow_record(history_id):
                    show_info("恢复成功")
                    history_window.destroy()
                    self.refresh()
                else:
                    show_error("恢复失败")
        
        create_colored_button(button_frame, "✔️ 恢复选中项", restore_selected, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "✕ 关闭", history_window.destroy, 'secondary').pack(side=tk.LEFT, padx=8)


class ReturnManagementFrame(ttk.Frame):
    """归还管理界面"""
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.pack(fill=tk.BOTH, expand=True)
        
        # 创建标题
        title_label = ttk.Label(self, text="归还管理", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # 创建按钮框架
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        create_colored_button(button_frame, "📥 归还图书", self.return_book, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "📋 删除历史", self.show_delete_history, 'warning').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🔄 刷新", self.refresh, 'secondary').pack(side=tk.LEFT, padx=8)
        
        # 创建表格
        columns = ('借阅记录编号', '读者卡号', '索书号', '借阅日期', '应还日期', '归还日期')
        headings = ('借阅记录编号', '读者卡号', '索书号', '借阅日期', '应还日期', '归还日期')
        self.table = TableFrame(self, columns, headings)
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 加载数据
        self.refresh()
    
    def refresh(self):
        """刷新表格数据"""
        self.table.clear()
        
        try:
            # 获取所有未归还的借阅记录
            borrow_records = self.db.get_all_borrow_records()
            
            # 检查数据库连接是否成功
            if borrow_records is None:
                show_error("未能连接到数据库，请检查数据库连接")
                return
            
            # 过滤出未归还的记录
            unreturned_records = [record for record in borrow_records if record['归还日期'] is None]
            
            # 添加数据到表格
            for record in unreturned_records:
                self.table.add_row((
                    record['借阅记录编号'],
                    record['读者卡号'],
                    record['索书号'],
                    format_date(record['借阅日期']),
                    format_date(record['应还日期']),
                    '未归还'
                ))
        except Exception as e:
            show_error(f"加载未归还记录失败: {str(e)}")
    
    def return_book(self):
        """归还图书"""
        # 获取选中的借阅记录
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要归还的图书")
            return
        
        # 获取借阅记录ID
        values = selected_item['values']
        borrow_id = values[0]
        
        # 确认归还
        if messagebox.askyesno("确认归还", f"确定要归还图书 '{values[2]}' 吗？"):
            # 调用还书存储过程
            result = self.db.return_book(borrow_id)
            
            try:
                if result and len(result) >= 1:
                    for res_set in result:
                        if len(res_set) > 0 and isinstance(res_set[0], dict):
                            output_params = res_set[0]
                            success = output_params.get('p_success', False)
                            message = output_params.get('p_message', '')
                            fine = output_params.get('p_fine_amount', 0)
                            
                            if success:
                                if fine > 0:
                                    show_warning(f"{message}\n需缴纳罚款: ¥{fine:.2f}")
                                else:
                                    show_info(message)
                                self.refresh()
                            else:
                                show_error(message)
                            return
                            
                show_error("归还图书失败: 未能获取操作结果")
            except Exception as e:
                show_error(f"归还图书失败: {str(e)}")

    def show_delete_history(self):
        """显示删除历史"""
        history = self.db.get_delete_history_by_table('borrow_records')
        if not history:
            show_info("暂无删除记录")
            return
        
        history_window = tk.Toplevel(self)
        history_window.title("借阅记录删除历史")
        history_window.geometry("900x500")
        
        title_label = ttk.Label(history_window, text="借阅记录删除历史", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)
        
        table_frame = ttk.Frame(history_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ('删除记录号', '借阅ID', '读者卡号', '索书号', '借阅日期', '应还日期', '删除时间')
        tree = ttk.Treeview(table_frame, columns=columns, height=15, show='tree headings')
        tree.pack(fill=tk.BOTH, expand=True)
        
        tree.column('#0', width=0, stretch=tk.NO)
        for col in columns:
            tree.column(col, anchor=tk.W, width=130)
            tree.heading(col, text=col, anchor=tk.W)
        
        import json
        for record in history:
            data = json.loads(record['原始数据'])
            tree.insert('', 'end', values=(
                record['删除记录号'],
                data.get('借阅记录编号', ''),
                data.get('读者卡号', ''),
                data.get('索书号', ''),
                format_date(data.get('借阅日期', '')),
                format_date(data.get('应还日期', '')),
                record['删除时间']
            ))
        
        button_frame = ttk.Frame(history_window)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        def restore_selected():
            selected = tree.selection()
            if not selected:
                show_warning("请先选择要恢复的记录")
                return
            
            values = tree.item(selected[0])['values']
            history_id = values[0]
            
            if messagebox.askyesno("确认恢复", "确定要恢复这条借阅记录吗？"):
                if self.db.restore_borrow_record(history_id):
                    show_info("恢复成功")
                    history_window.destroy()
                    self.refresh()
                else:
                    show_error("恢复失败")
        
        create_colored_button(button_frame, "✔️ 恢复选中项", restore_selected, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "✕ 关闭", history_window.destroy, 'secondary').pack(side=tk.LEFT, padx=8)


class RenewManagementFrame(ttk.Frame):
    """续借管理界面"""
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.pack(fill=tk.BOTH, expand=True)
        
        # 创建标题
        title_label = ttk.Label(self, text="续借管理", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # 创建按钮框架
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        create_colored_button(button_frame, "🔁 续借图书", self.renew_book, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "📋 删除历史", self.show_delete_history, 'warning').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🔄 刷新", self.refresh, 'secondary').pack(side=tk.LEFT, padx=8)
        
        # 创建表格
        columns = ('借阅记录编号', '读者卡号', '索书号', '借阅日期', '应还日期', '归还日期')
        headings = ('借阅记录编号', '读者卡号', '索书号', '借阅日期', '应还日期', '归还日期')
        self.table = TableFrame(self, columns, headings)
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 加载数据
        self.refresh()
    
    def refresh(self):
        """刷新表格数据"""
        self.table.clear()
        
        try:
            # 获取所有未归还的借阅记录
            borrow_records = self.db.get_all_borrow_records()
            
            # 检查数据库连接是否成功
            if borrow_records is None:
                show_error("未能连接到数据库，请检查数据库连接")
                return
            
            # 过滤出未归还的记录
            unreturned_records = [record for record in borrow_records if record['归还日期'] is None]
            
            # 添加数据到表格
            for record in unreturned_records:
                self.table.add_row((
                    record['借阅记录编号'],
                    record['读者卡号'],
                    record['索书号'],
                    format_date(record['借阅日期']),
                    format_date(record['应还日期']),
                    '未归还'
                ))
        except Exception as e:
            show_error(f"加载续借记录失败: {str(e)}")
    
    def renew_book(self):
        """续借图书"""
        # 获取选中的借阅记录
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要续借的图书")
            return
        
        # 获取借阅记录ID
        values = selected_item['values']
        borrow_id = values[0]
        
        # 确认续借
        if messagebox.askyesno("确认续借", f"确定要续借图书 '{values[2]}' 吗？"):
            # 调用续借存储过程
            result = self.db.renew_book(borrow_id)
            
            try:
                if result and len(result) >= 1:
                    for res_set in result:
                        if len(res_set) > 0 and isinstance(res_set[0], dict):
                            output_params = res_set[0]
                            success = output_params.get('p_success', False)
                            message = output_params.get('p_message', '')
                            new_due_date = output_params.get('p_new_due_date', '')
                            
                            if success:
                                show_info(message)
                                self.refresh()
                            else:
                                show_error(message)
                            return
                            
                show_error("续借图书失败: 未能获取操作结果")
            except Exception as e:
                show_error(f"续借图书失败: {str(e)}")

    def show_delete_history(self):
        """显示删除历史"""
        history = self.db.get_delete_history_by_table('borrow_records')
        if not history:
            show_info("暂无删除记录")
            return
        
        history_window = tk.Toplevel(self)
        history_window.title("借阅记录删除历史")
        history_window.geometry("900x500")
        
        title_label = ttk.Label(history_window, text="借阅记录删除历史", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)
        
        table_frame = ttk.Frame(history_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ('删除记录号', '借阅ID', '读者卡号', '索书号', '借阅日期', '应还日期', '删除时间')
        tree = ttk.Treeview(table_frame, columns=columns, height=15, show='tree headings')
        tree.pack(fill=tk.BOTH, expand=True)
        
        tree.column('#0', width=0, stretch=tk.NO)
        for col in columns:
            tree.column(col, anchor=tk.W, width=130)
            tree.heading(col, text=col, anchor=tk.W)
        
        import json
        for record in history:
            data = json.loads(record['原始数据'])
            tree.insert('', 'end', values=(
                record['删除记录号'],
                data.get('借阅记录编号', ''),
                data.get('读者卡号', ''),
                data.get('索书号', ''),
                format_date(data.get('借阅日期', '')),
                format_date(data.get('应还日期', '')),
                record['删除时间']
            ))
        
        button_frame = ttk.Frame(history_window)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        def restore_selected():
            selected = tree.selection()
            if not selected:
                show_warning("请先选择要恢复的记录")
                return
            
            values = tree.item(selected[0])['values']
            history_id = values[0]
            
            if messagebox.askyesno("确认恢复", "确定要恢复这条借阅记录吗？"):
                if self.db.restore_borrow_record(history_id):
                    show_info("恢复成功")
                    history_window.destroy()
                    self.refresh()
                else:
                    show_error("恢复失败")
        
        create_colored_button(button_frame, "✔️ 恢复选中项", restore_selected, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "✕ 关闭", history_window.destroy, 'secondary').pack(side=tk.LEFT, padx=8)


class BorrowHistoryWindow(tk.Toplevel):
    """借阅历史窗口"""
    def __init__(self, parent, db, reader_id, reader_name):
        super().__init__(parent)
        self.db = db
        self.reader_id = reader_id
        self.reader_name = reader_name
        
        self.title(f"读者 '{reader_name}' 的借阅历史")
        self.geometry("800x600")
        
        # 创建标题
        title_label = ttk.Label(self, text=f"读者 '{reader_name}' 的借阅历史", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # 创建表格
        columns = ('借阅记录编号', '索书号', '书名', '作者', '出版社', '借阅日期', '应还日期', '归还日期', '状态', '超期天数', '罚款金额')
        headings = ('借阅记录编号', '索书号', '书名', '作者', '出版社', '借阅日期', '应还日期', '归还日期', '状态', '超期天数', '罚款金额')
        self.table = TableFrame(self, columns, headings)
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 加载数据
        self.load_data()
    
    def load_data(self):
        """加载借阅历史数据"""
        self.table.clear()
        
        # 调用查询读者借阅历史的存储过程
        result = self.db.get_reader_borrow_history(self.reader_id)
        
        if result and len(result) > 0:
            # 添加数据到表格
            for record in result[0]:
                self.table.add_row((
                    record['借阅记录编号'],
                    record['索书号'],
                    record['书名'],
                    record['作者'],
                    record['出版社'],
                    format_date(record['借阅日期']),
                    format_date(record['应还日期']),
                    format_date(record['归还日期']) if record['归还日期'] else '未归还',
                    record['状态'],
                    record['超期天数'],
                    f"¥{record['罚款金额']:.2f}" if record['罚款金额'] else '¥0.00'
                )) 