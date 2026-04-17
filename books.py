import tkinter as tk
from tkinter import ttk, messagebox
from utils import TableFrame, EntryDialog, ComboBoxDialog, show_error, show_info, show_warning, create_colored_button, create_colored_title_frame

class BookManagementFrame(ttk.Frame):
    """图书信息管理界面"""
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.pack(fill=tk.BOTH, expand=True)

        # 创建顶部装饰框架
        create_colored_title_frame(self, "📖 图书信息管理")

        # 创建按钮框架
        button_frame = tk.Frame(self, bg='#f8fafc')
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        # 创建按钮
        create_colored_button(button_frame, "➕ 添加", self.add_book, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "✏️ 编辑", self.edit_book, 'primary').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🗑️ 删除", self.delete_book, 'danger').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "📋 历史", self.show_delete_history, 'warning').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🔄 刷新", self.refresh, 'secondary').pack(side=tk.LEFT, padx=8)

        # 创建表格
        columns = ('索书号', '书名', '作者', '出版社', '类别id', '总数', '在库数量')
        headings = ('索书号', '书名', '作者', '出版社', '类别', '总数', '在库数量')
        self.table = TableFrame(self, columns, headings)
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 加载数据
        self.refresh()
    
    def refresh(self):
        """刷新表格数据"""
        self.table.clear()
        
        # 获取所有图书
        books = self.db.get_all_books()
        if not books:
            return
        
        # 获取所有出版社和类别
        publishers = {p['出版社号']: p['名称'] for p in self.db.get_all_publishers()}
        categories = {c['类别id']: c['类别名称'] for c in self.db.get_all_categories()}
        
        # 添加数据到表格
        for book in books:
            publisher_name = publishers.get(book['出版社'], str(book['出版社']))
            category_name = categories.get(book['类别id'], str(book['类别id']))
            
            self.table.add_row((
                book['索书号'],
                book['书名'],
                book['作者'],
                publisher_name,
                category_name,
                book['总数'],
                book['在库数量']
            ))
    
    def add_book(self):
        """添加图书"""
        # 获取出版社和类别列表
        publishers = self.db.get_all_publishers()
        categories = self.db.get_all_categories()
        
        # 创建出版社和类别的映射
        publisher_map = {p['名称']: p['出版社号'] for p in publishers}
        category_map = {c['类别名称']: c['类别id'] for c in categories}
        
        # 创建输入对话框
        fields = {
            '索书号': '索书号:',
            '书名': '书名:',
            '作者': '作者:',
            '出版社': '出版社:',
            '类别': '类别:',
            '总数': '总数:',
            '在库数量': '在库数量:'
        }
        
        dialog = EntryDialog(self, "添加图书", fields)
        self.wait_window(dialog)
        
        if dialog.result:
            try:
                # 第1步：先验证主键唯一性（索书号不能重复）
                book_id = dialog.result['索书号'].strip()
                existing_book = self.db.get_book_by_id(book_id)
                if existing_book:
                    show_error(f"❌ 主键重复：索书号 '{book_id}' 已存在")
                    return
                
                # 第2步：验证数值有效性
                try:
                    total_books = int(dialog.result['总数'])
                    available_books = int(dialog.result['在库数量'])
                except ValueError:
                    show_error("❌ CHECK约束违反：总数和在库数量必须是整数")
                    return
                
                # 第3步：验证CHECK约束（总数 > 0, 在库数量 >= 0, 在库数量 <= 总数）
                if total_books <= 0:
                    show_error("❌ CHECK约束违反：总数必须大于0")
                    return
                
                if available_books < 0:
                    show_error("❌ CHECK约束违反：在库数量不能为负数")
                    return
                
                if available_books > total_books:
                    show_error("❌ CHECK约束违反：在库数量不能大于总数")
                    return
                
                # 第4步：验证外键约束（出版社和类别必须存在）
                publisher_id = publisher_map.get(dialog.result['出版社'])
                category_id = category_map.get(dialog.result['类别'])
                
                if not publisher_id:
                    show_error(f"❌ 外键约束违反：出版社 '{dialog.result['出版社']}' 不存在")
                    return
                
                if not category_id:
                    show_error(f"❌ 外键约束违反：类别 '{dialog.result['类别']}' 不存在")
                    return
                
                # 创建图书数据
                book_data = {
                    '索书号': book_id,
                    '书名': dialog.result['书名'],
                    '作者': dialog.result['作者'],
                    '出版社': publisher_id,
                    '类别id': category_id,
                    '总数': total_books,
                    '在库数量': available_books
                }
                
                # 添加图书
                result = self.db.add_book(book_data)
                if result:
                    show_info("✅ 添加图书成功")
                    self.refresh()
                else:
                    show_error("❌ 添加图书失败")
            except ValueError as e:
                show_error(f"❌ 数据类型错误：{str(e)}")
            except Exception as e:
                # 捕获MySQL错误，识别具体的约束违反类型
                error_msg = str(e).lower()
                if "duplicate entry" in error_msg or "primary key" in error_msg:
                    show_error(f"❌ 主键约束违反：索书号已存在")
                elif "foreign key" in error_msg:
                    show_error(f"❌ 外键约束违反：出版社或类别不存在")
                elif "check constraint" in error_msg:
                    show_error(f"❌ CHECK约束违反：数据不符合约束条件")
                else:
                    show_error(f"❌ 添加图书时出错: {str(e)}")
    
    def edit_book(self):
        """编辑图书"""
        # 获取选中的图书
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要编辑的图书")
            return
        
        # 获取图书数据
        values = selected_item['values']
        book_id = values[0]
        
        # 获取图书详细信息
        book = self.db.get_book_by_id(book_id)
        if not book:
            show_error("获取图书信息失败")
            return
        
        # 获取出版社和类别列表
        publishers = self.db.get_all_publishers()
        categories = self.db.get_all_categories()
        
        # 创建出版社和类别的映射
        publisher_map = {p['名称']: p['出版社号'] for p in publishers}
        category_map = {c['类别名称']: c['类别id'] for c in categories}
        
        # 获取当前出版社和类别名称
        current_publisher = next((p['名称'] for p in publishers if p['出版社号'] == book['出版社']), '')
        current_category = next((c['类别名称'] for c in categories if c['类别id'] == book['类别id']), '')
        
        # 创建输入对话框
        fields = {
            '索书号': '索书号:',
            '书名': '书名:',
            '作者': '作者:',
            '出版社': '出版社:',
            '类别': '类别:',
            '总数': '总数:',
            '在库数量': '在库数量:'
        }
        
        dialog = EntryDialog(self, "编辑图书", fields)
        
        # 设置当前值
        dialog.entries['索书号'].insert(0, book['索书号'])
        dialog.entries['书名'].insert(0, book['书名'])
        dialog.entries['作者'].insert(0, book['作者'])
        dialog.entries['出版社'].insert(0, current_publisher)
        dialog.entries['类别'].insert(0, current_category)
        dialog.entries['总数'].insert(0, book['总数'])
        dialog.entries['在库数量'].insert(0, book['在库数量'])
        
        # 禁用索书号编辑
        dialog.entries['索书号'].config(state='disabled')
        
        self.wait_window(dialog)
        
        if dialog.result:
            try:
                # 转换出版社和类别为ID
                publisher_id = publisher_map.get(dialog.result['出版社'])
                category_id = category_map.get(dialog.result['类别'])
                
                if not publisher_id or not category_id:
                    show_error("出版社或类别不存在")
                    return
                
                # 创建图书数据
                book_data = {
                    '索书号': book['索书号'],  # 使用原始索书号
                    '书名': dialog.result['书名'],
                    '作者': dialog.result['作者'],
                    '出版社': publisher_id,
                    '类别id': category_id,
                    '总数': int(dialog.result['总数']),
                    '在库数量': int(dialog.result['在库数量'])
                }
                
                # 更新图书
                result = self.db.update_book(book_data)
                if result:
                    show_info("更新图书成功")
                    self.refresh()
                else:
                    show_error("更新图书失败")
            except ValueError:
                show_error("请输入有效的数字")
            except Exception as e:
                show_error(f"更新图书时出错: {str(e)}")
    
    def delete_book(self):
        """删除图书"""
        # 获取选中的图书
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要删除的图书")
            return
        
        # 获取图书ID
        values = selected_item['values']
        book_id = values[0]
        book_name = values[1]
        
        # 确认删除
        if messagebox.askyesno("确认删除", f"确定要删除图书 '{book_name}' 吗？\n删除后可以从删除历史恢复"):
            # 删除图书并记录历史
            result = self.db.delete_book_with_history(book_id, reason='用户手动删除')
            if result:
                show_info("删除图书成功\n可以在删除历史中恢复此图书")
                self.refresh()
            else:
                show_error("删除图书失败")

    def show_delete_history(self):
        """显示删除历史"""
        history = self.db.get_delete_history_by_table('books')
        if not history:
            show_info("暂无删除记录")
            return
        
        # 创建删除历史窗口
        history_window = tk.Toplevel(self)
        history_window.title("图书删除历史")
        history_window.geometry("800x500")
        
        # 创建标题
        title_label = ttk.Label(history_window, text="图书删除历史", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)
        
        # 创建表格框架
        table_frame = ttk.Frame(history_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 创建表格
        columns = ('删除记录号', '索书号', '书名', '作者', '删除时间', '删除原因')
        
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
                data.get('索书号', ''),
                data.get('书名', ''),
                data.get('作者', ''),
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
            
            if messagebox.askyesno("确认恢复", "确定要恢复这本图书吗？"):
                if self.db.restore_book(history_id):
                    show_info("恢复成功")
                    history_window.destroy()
                    self.refresh()
                else:
                    show_error("恢复失败")
        
        ttk.Button(button_frame, text="恢复选中项", command=restore_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="关闭", command=history_window.destroy).pack(side=tk.LEFT, padx=5)

class CategoryManagementFrame(ttk.Frame):
    """图书类别管理界面"""
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.pack(fill=tk.BOTH, expand=True)

        # 创建顶部装饰框架
        create_colored_title_frame(self, "📚 图书类别管理")

        # 创建按钮框架
        button_frame = tk.Frame(self, bg='#f8fafc')
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        # 创建按钮
        create_colored_button(button_frame, "➕ 添加", self.add_category, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🗑️ 删除", self.delete_category, 'danger').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "📋 历史", self.show_delete_history, 'warning').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🔄 刷新", self.refresh, 'secondary').pack(side=tk.LEFT, padx=8)

        # 创建表格
        columns = ('类别id', '类别名称')
        headings = ('类别ID', '类别名称')
        self.table = TableFrame(self, columns, headings)
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 加载数据
        self.refresh()
    
    def refresh(self):
        """刷新表格数据"""
        self.table.clear()
        
        # 获取所有类别
        categories = self.db.get_all_categories()
        if not categories:
            return
        
        # 添加数据到表格
        for category in categories:
            self.table.add_row((
                category['类别id'],
                category['类别名称']
            ))
    
    def add_category(self):
        """添加类别"""
        # 创建输入对话框
        fields = {
            '类别名称': '类别名称:'
        }

        dialog = EntryDialog(self, "添加类别", fields)
        self.wait_window(dialog)

        if dialog.result:
            try:
                # 添加类别
                result = self.db.add_category(dialog.result['类别名称'])
                if result:
                    show_info("添加类别成功")
                    self.refresh()
                else:
                    show_error("添加类别失败")
            except Exception as e:
                show_error(f"添加类别时出错: {str(e)}")

    def delete_category(self):
        """删除类别"""
        # 获取选中的类别
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要删除的类别")
            return

        # 获取类别ID和名称
        values = selected_item['values']
        category_id = values[0]
        category_name = values[1]

        # 检查是否有该类别的书籍
        book_count = self.db.get_books_by_category(category_id)

        if book_count > 0:
            # 获取关联书籍详情
            books = self.db.get_category_books_detail(category_id)

            # 构建详情信息
            books_info = "关联书籍:\n"
            for idx, book in enumerate(books[:10], 1):  # 最多显示10本
                books_info += f"{idx}. 《{book['书名']}》 - {book['作者']}\n"

            if len(books) > 10:
                books_info += f"... 还有 {len(books) - 10} 本书\n"

            # 有关联数据，给出警告并询问
            msg = f"警告：无法删除此类别！\n\n该类别下有 {book_count} 本书籍：\n{books_info}\n请先删除或更改这些书籍的类别。"
            show_error(msg)
            return

        # 确认删除
        if messagebox.askyesno("确认删除", f"确定要删除类别 '{category_name}' 吗？\n\n删除后可以从删除历史恢复。"):
            # 删除类别并记录历史
            result = self.db.delete_category_with_history(category_id, reason='用户手动删除')
            if result:
                show_info("删除类别成功\n可以在删除历史中恢复此类别")
                self.refresh()
            else:
                show_error("删除类别失败")

    def show_delete_history(self):
        """显示删除历史"""
        history = self.db.get_delete_history_by_table('categories')
        if not history:
            show_info("暂无删除记录")
            return

        # 创建删除历史窗口
        history_window = tk.Toplevel(self)
        history_window.title("类别删除历史")
        history_window.geometry("800x500")

        # 创建标题
        title_label = ttk.Label(history_window, text="类别删除历史", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)

        # 创建表格框架
        table_frame = ttk.Frame(history_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 创建表格
        columns = ('删除记录号', '类别ID', '类别名称', '删除时间', '删除原因')

        # 创建Treeview
        tree = ttk.Treeview(table_frame, columns=columns, height=15, show='tree headings')
        tree.pack(fill=tk.BOTH, expand=True)

        # 添加列
        tree.column('#0', width=0, stretch=tk.NO)
        for col in columns:
            tree.column(col, anchor=tk.W, width=150)
            tree.heading(col, text=col, anchor=tk.W)

        # 添加数据
        import json
        for record in history:
            data = json.loads(record['原始数据'])
            tree.insert('', 'end', values=(
                record['删除记录号'],
                data.get('类别id', ''),
                data.get('类别名称', ''),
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

            if messagebox.askyesno("确认恢复", "确定要恢复这个类别吗？"):
                if self.db.restore_category(history_id):
                    show_info("恢复成功")
                    history_window.destroy()
                    self.refresh()
                else:
                    show_error("恢复失败")

        ttk.Button(button_frame, text="恢复选中项", command=restore_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="关闭", command=history_window.destroy).pack(side=tk.LEFT, padx=5)

class PublisherManagementFrame(ttk.Frame):
    """出版社管理界面"""
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.pack(fill=tk.BOTH, expand=True)

        # 创建顶部装饰框架
        create_colored_title_frame(self, "🏢 出版社管理")

        # 创建按钮框架
        button_frame = tk.Frame(self, bg='#f8fafc')
        button_frame.pack(fill=tk.X, padx=10, pady=10)

        # 创建按钮
        create_colored_button(button_frame, "➕ 添加", self.add_publisher, 'success').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🗑️ 删除", self.delete_publisher, 'danger').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "📋 历史", self.show_delete_history, 'warning').pack(side=tk.LEFT, padx=8)
        create_colored_button(button_frame, "🔄 刷新", self.refresh, 'secondary').pack(side=tk.LEFT, padx=8)

        # 创建表格
        columns = ('出版社号', '名称', '地址', '联系电话')
        headings = ('出版社号', '名称', '地址', '联系电话')
        self.table = TableFrame(self, columns, headings)
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 加载数据
        self.refresh()
    
    def refresh(self):
        """刷新表格数据"""
        self.table.clear()
        
        # 获取所有出版社
        publishers = self.db.get_all_publishers()
        if not publishers:
            return
        
        # 添加数据到表格
        for publisher in publishers:
            self.table.add_row((
                publisher['出版社号'],
                publisher['名称'],
                publisher['地址'],
                publisher['联系电话']
            ))
    
    def add_publisher(self):
        """添加出版社"""
        # 创建输入对话框
        fields = {
            '名称': '名称:',
            '地址': '地址:',
            '联系电话': '联系电话:'
        }

        dialog = EntryDialog(self, "添加出版社", fields)
        self.wait_window(dialog)

        if dialog.result:
            try:
                # 创建出版社数据
                publisher_data = {
                    '名称': dialog.result['名称'],
                    '地址': dialog.result['地址'],
                    '联系电话': dialog.result['联系电话']
                }

                # 添加出版社
                result = self.db.add_publisher(publisher_data)
                if result:
                    show_info("添加出版社成功")
                    self.refresh()
                else:
                    show_error("添加出版社失败")
            except Exception as e:
                show_error(f"添加出版社时出错: {str(e)}")

    def delete_publisher(self):
        """删除出版社"""
        # 获取选中的出版社
        selected_item = self.table.get_selected_item()
        if not selected_item:
            show_warning("请先选择要删除的出版社")
            return

        # 获取出版社号和名称
        values = selected_item['values']
        publisher_id = values[0]
        publisher_name = values[1]

        # 检查是否有该出版社的书籍
        book_count = self.db.get_books_by_publisher(publisher_id)

        if book_count > 0:
            # 获取关联书籍详情
            books = self.db.get_publisher_books_detail(publisher_id)

            # 构建详情信息
            books_info = "关联书籍:\n"
            for idx, book in enumerate(books[:10], 1):  # 最多显示10本
                books_info += f"{idx}. 《{book['书名']}》 - {book['作者']}\n"

            if len(books) > 10:
                books_info += f"... 还有 {len(books) - 10} 本书\n"

            # 有关联数据，给出警告
            msg = f"警告：无法删除此出版社！\n\n该出版社下有 {book_count} 本书籍：\n{books_info}\n请先删除或更改这些书籍的出版社。"
            show_error(msg)
            return

        # 确认删除
        if messagebox.askyesno("确认删除", f"确定要删除出版社 '{publisher_name}' 吗？\n\n删除后可以从删除历史恢复。"):
            # 删除出版社并记录历史
            result = self.db.delete_publisher_with_history(publisher_id, reason='用户手动删除')
            if result:
                show_info("删除出版社成功\n可以在删除历史中恢复此出版社")
                self.refresh()
            else:
                show_error("删除出版社失败")

    def show_delete_history(self):
        """显示删除历史"""
        history = self.db.get_delete_history_by_table('publishers')
        if not history:
            show_info("暂无删除记录")
            return

        # 创建删除历史窗口
        history_window = tk.Toplevel(self)
        history_window.title("出版社删除历史")
        history_window.geometry("900x500")

        # 创建标题
        title_label = ttk.Label(history_window, text="出版社删除历史", font=("Arial", 14, "bold"))
        title_label.pack(pady=10)

        # 创建表格框架
        table_frame = ttk.Frame(history_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # 创建表格
        columns = ('删除记录号', '出版社号', '名称', '地址', '联系电话', '删除时间', '删除原因')

        # 创建Treeview
        tree = ttk.Treeview(table_frame, columns=columns, height=15, show='tree headings')
        tree.pack(fill=tk.BOTH, expand=True)

        # 添加列
        tree.column('#0', width=0, stretch=tk.NO)
        col_widths = [80, 80, 80, 100, 100, 130, 80]
        for col, width in zip(columns, col_widths):
            tree.column(col, anchor=tk.W, width=width)
            tree.heading(col, text=col, anchor=tk.W)

        # 添加数据
        import json
        for record in history:
            data = json.loads(record['原始数据'])
            tree.insert('', 'end', values=(
                record['删除记录号'],
                data.get('出版社号', ''),
                data.get('名称', ''),
                data.get('地址', ''),
                data.get('联系电话', ''),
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

            if messagebox.askyesno("确认恢复", "确定要恢复这个出版社吗？"):
                if self.db.restore_publisher(history_id):
                    show_info("恢复成功")
                    history_window.destroy()
                    self.refresh()
                else:
                    show_error("恢复失败")

        ttk.Button(button_frame, text="恢复选中项", command=restore_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="关闭", command=history_window.destroy).pack(side=tk.LEFT, padx=5) 