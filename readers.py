import tkinter as tk
from tkinter import ttk, messagebox
from utils import TableFrame, EntryDialog, show_error, show_info, show_warning, create_colored_button, create_colored_title_frame
from borrows import BorrowHistoryWindow

class ReaderManagementFrame(ttk.Frame):
    """读者信息管理界面"""
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.pack(fill=tk.BOTH, expand=True)
        
        # 创建彩色标题框架
        create_colored_title_frame(self, "👥 读者信息管理")

        # 创建按钮框架
        button_frame = tk.Frame(self, bg='#f8fafc')
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        create_colored_button(button_frame, "➕ 添加读者", self.add_reader, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "✏️ 编辑读者", self.edit_reader, 'primary').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🗑️ 删除读者", self.delete_reader, 'danger').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "📋 删除历史", self.show_delete_history, 'warning').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "📚 查看借阅历史", self.view_borrow_history, 'info').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🔄 刷新", self.refresh, 'secondary').pack(side=tk.LEFT, padx=8)
        
        # 创建表格
        columns = ('读者卡号', '姓名', '证件号')
        headings = ('读者卡号', '姓名', '证件号')
        self.table = TableFrame(self, columns, headings)
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 加载数据
        self.refresh()
    
    def refresh(self):
        """刷新表格数据"""
        self.table.clear()
        
        # 获取所有读者
        readers = self.db.get_all_readers()
        if not readers:
            return
        
        # 添加数据到表格
        for reader in readers:
            self.table.add_row((
                reader['读者卡号'],
                reader['姓名'],
                reader['证件号']
            ))
    
    def add_reader(self):
        """添加读者"""
        # 创建输入对话框
        fields = {
            '读者卡号': '读者卡号:',
            '姓名': '姓名:',
            '证件号': '证件号:'
        }
        
        dialog = EntryDialog(self, "添加读者", fields)
        self.wait_window(dialog)
        
        if dialog.result:
            try:
                # 创建读者数据
                reader_data = {
                    '读者卡号': dialog.result['读者卡号'],
                    '姓名': dialog.result['姓名'],
                    '证件号': dialog.result['证件号']
                }
                
                # 添加读者
                result = self.db.add_reader(reader_data)
                if result:
                    show_info("添加读者成功")
                    self.refresh()
                else:
                    show_error("添加读者失败")
            except Exception as e:
                show_error(f"添加读者时出错: {str(e)}")
    
    def edit_reader(self):
        """编辑读者"""
        # 获取选中的读者
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要编辑的读者")
            return
        
        # 获取读者数据
        values = selected_item['values']
        reader_id = values[0]
        
        # 获取读者详细信息
        reader = self.db.get_reader_by_id(reader_id)
        if not reader:
            show_error("获取读者信息失败")
            return
        
        # 创建输入对话框
        fields = {
            '读者卡号': '读者卡号:',
            '姓名': '姓名:',
            '证件号': '证件号:'
        }
        
        dialog = EntryDialog(self, "编辑读者", fields)
        
        # 设置当前值
        dialog.entries['读者卡号'].insert(0, reader['读者卡号'])
        dialog.entries['姓名'].insert(0, reader['姓名'])
        dialog.entries['证件号'].insert(0, reader['证件号'])
        
        # 禁用读者卡号编辑
        dialog.entries['读者卡号'].config(state='disabled')
        
        self.wait_window(dialog)
        
        if dialog.result:
            try:
                # 创建读者数据
                reader_data = {
                    '读者卡号': reader['读者卡号'],  # 使用原始读者卡号
                    '姓名': dialog.result['姓名'],
                    '证件号': dialog.result['证件号']
                }
                
                # 更新读者
                result = self.db.update_reader(reader_data)
                if result:
                    show_info("更新读者成功")
                    self.refresh()
                else:
                    show_error("更新读者失败")
            except Exception as e:
                show_error(f"更新读者时出错: {str(e)}")
    
    def delete_reader(self):
        """删除读者"""
        # 获取选中的读者
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要删除的读者")
            return
        
        # 获取读者ID
        values = selected_item['values']
        reader_id = values[0]
        reader_name = values[1]
        
        # 确认删除
        if messagebox.askyesno("确认删除", f"确定要删除读者 '{reader_name}' 吗？\n删除后可以从删除历史恢复"):
            # 删除读者并记录历史
            result = self.db.delete_reader_with_history(reader_id, reason='用户手动删除')
            if result:
                show_info("删除读者成功\n可以在删除历史中恢复此读者")
                self.refresh()
            else:
                show_error("删除读者失败")

    def show_delete_history(self):
        """显示删除历史"""
        history = self.db.get_delete_history_by_table('readers')
        if not history:
            show_info("暂无删除记录")
            return
        
        # 创建删除历史窗口
        history_window = tk.Toplevel(self)
        history_window.title("读者删除历史")
        history_window.geometry("800x500")
        
        # 创建标题
        title_label = ttk.Label(history_window, text="读者删除历史", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)
        
        # 创建表格框架
        table_frame = ttk.Frame(history_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 创建表格
        columns = ('删除记录号', '读者卡号', '姓名', '证件号', '删除时间', '删除原因')
        
        # 创建Treeview
        tree = ttk.Treeview(table_frame, columns=columns, height=15, show='tree headings')
        tree.pack(fill=tk.BOTH, expand=True)
        
        # 添加列
        tree.column('#0', width=0, stretch=tk.NO)
        for col in columns:
            tree.column(col, anchor=tk.W, width=130)
            tree.heading(col, text=col, anchor=tk.W)
        
        # 添加数据
        import json
        for record in history:
            data = json.loads(record['原始数据'])
            tree.insert('', 'end', values=(
                record['删除记录号'],
                data.get('读者卡号', ''),
                data.get('姓名', ''),
                data.get('证件号', ''),
                record['删除时间'],
                record['删除原因'] or '无'
            ))
        
        # 创建按钮框架
        button_frame = ttk.Frame(history_window)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        def restore_selected():
            selected = tree.selection()
            if not selected:
                show_warning("请先选择要恢复的记录")
                return
            
            values = tree.item(selected[0])['values']
            history_id = values[0]
            
            if messagebox.askyesno("确认恢复", "确定要恢复这个读者吗？"):
                if self.db.restore_reader(history_id):
                    show_info("恢复成功")
                    history_window.destroy()
                    self.refresh()
                else:
                    show_error("恢复失败")
        
        create_colored_button(button_frame, "✔️ 恢复选中项", restore_selected, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "✕ 关闭", history_window.destroy, 'secondary').pack(side=tk.LEFT, padx=8)
    
    def view_borrow_history(self):
        """查看借阅历史"""
        # 获取选中的读者
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要查看借阅历史的读者")
            return
        
        # 获取读者ID
        values = selected_item['values']
        reader_id = values[0]
        
        # 创建借阅历史窗口
        BorrowHistoryWindow(self, self.db, reader_id, values[1]) 