import tkinter as tk
from tkinter import ttk, messagebox
import datetime

class TableFrame(ttk.Frame):
    """创建一个带有滚动条的表格框架"""
    def __init__(self, parent, columns, headings, **kwargs):
        super().__init__(parent, **kwargs)

        # 配置表格样式
        style = ttk.Style()
        style.theme_use('clam')

        # 配置Treeview样式
        style.configure("Treeview",
                       background="#f8fafc",
                       foreground="#1e3a5f",
                       rowheight=25,
                       fieldbackground="#f8fafc",
                       font=('Arial', 10))

        style.configure("Treeview.Heading",
                       background="#1e3a5f",
                       foreground="#ffffff",
                       font=('Arial', 10, 'bold'),
                       relief='flat')

        # 禁用表头悬停效果，保持原色
        style.map('Treeview.Heading',
                 background=[('active', '#1e3a5f')],
                 foreground=[('active', '#ffffff')])

        style.map('Treeview',
                 background=[('selected', '#7dd3fc')],
                 foreground=[('selected', '#1e3a5f')])

        # 创建Treeview
        self.tree = ttk.Treeview(self, columns=columns, show='headings', style='Treeview')

        # 设置列标题
        for i, heading in enumerate(headings):
            self.tree.heading(columns[i], text=heading)
            self.tree.column(columns[i], width=100)  # 默认列宽

        # 创建滚动条
        self.scrollbar_y = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.scrollbar_x = ttk.Scrollbar(self, orient=tk.HORIZONTAL, command=self.tree.xview)

        # 配置Treeview的滚动
        self.tree.configure(yscrollcommand=self.scrollbar_y.set, xscrollcommand=self.scrollbar_x.set)

        # 布局
        self.tree.grid(row=0, column=0, sticky='nsew')
        self.scrollbar_y.grid(row=0, column=1, sticky='ns')
        self.scrollbar_x.grid(row=1, column=0, sticky='ew')

        # 配置网格权重
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
    
    def clear(self):
        """清空表格内容"""
        for item in self.tree.get_children():
            self.tree.delete(item)
    
    def add_row(self, values):
        """添加一行数据"""
        self.tree.insert('', 'end', values=values)
    
    def get_selected_item(self):
        """获取选中的行"""
        selected_items = self.tree.selection()
        if selected_items:
            return self.tree.item(selected_items[0])
        return None
    
    def get_all_items(self):
        """获取所有行"""
        items = []
        for item in self.tree.get_children():
            items.append(self.tree.item(item))
        return items

class EntryDialog(tk.Toplevel):
    """创建一个输入对话框"""
    def __init__(self, parent, title, fields, **kwargs):
        super().__init__(parent, **kwargs)

        self.title(title)
        self.result = None
        self.fields = fields
        self.entries = {}

        # 设置对话框背景
        self.configure(bg='#f8fafc')

        # 创建标题框架
        title_frame = tk.Frame(self, bg='#1e3a5f', height=50)
        title_frame.pack(fill=tk.X, padx=0, pady=0)
        title_frame.pack_propagate(False)

        title_label = tk.Label(
            title_frame,
            text='📝 ' + title,
            font=('Arial', 14, 'bold'),
            bg='#1e3a5f',
            fg='#ffffff'
        )
        title_label.pack(pady=12)

        # 创建内容框架
        content_frame = tk.Frame(self, bg='#f8fafc')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 创建输入框
        for i, (field, label) in enumerate(fields.items()):
            label_widget = tk.Label(
                content_frame,
                text=label,
                font=('Arial', 10),
                bg='#f8fafc',
                fg='#1e3a5f'
            )
            label_widget.grid(row=i, column=0, padx=5, pady=10, sticky='e')

            entry = tk.Entry(
                content_frame,
                font=('Arial', 10),
                relief=tk.FLAT,
                bg='#ffffff',
                fg='#1e3a5f',
                bd=1,
                highlightthickness=1,
                highlightcolor='#7dd3fc'
            )
            entry.grid(row=i, column=1, padx=5, pady=10, sticky='ew', ipadx=5, ipady=5)
            self.entries[field] = entry

        content_frame.grid_columnconfigure(1, weight=1)

        # 创建按钮框架
        button_frame = tk.Frame(self, bg='#f8fafc')
        button_frame.pack(fill=tk.X, padx=20, pady=15)

        ok_btn = tk.Button(
            button_frame,
            text='✓ 确定',
            command=self.on_ok,
            bg='#10b981',
            fg='#ffffff',
            font=('Arial', 10, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        ok_btn.pack(side=tk.LEFT, padx=5)

        cancel_btn = tk.Button(
            button_frame,
            text='✕ 取消',
            command=self.on_cancel,
            bg='#6b7280',
            fg='#ffffff',
            font=('Arial', 10, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)

        # 设置模态
        self.transient(parent)
        self.grab_set()

        # 居中显示
        self.update_idletasks()
        width = max(self.winfo_width(), 400)
        height = max(self.winfo_height(), 300)
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def on_ok(self):
        """确定按钮点击事件"""
        self.result = {field: entry.get() for field, entry in self.entries.items()}
        self.destroy()
    
    def on_cancel(self):
        """取消按钮点击事件"""
        self.destroy()

class ComboBoxDialog(tk.Toplevel):
    """创建一个下拉选择对话框"""
    def __init__(self, parent, title, label, values, **kwargs):
        super().__init__(parent, **kwargs)

        self.title(title)
        self.result = None

        # 设置对话框背景
        self.configure(bg='#f8fafc')

        # 创建标题框架
        title_frame = tk.Frame(self, bg='#1e3a5f', height=50)
        title_frame.pack(fill=tk.X, padx=0, pady=0)
        title_frame.pack_propagate(False)

        title_label = tk.Label(
            title_frame,
            text='📝 ' + title,
            font=('Arial', 14, 'bold'),
            bg='#1e3a5f',
            fg='#ffffff'
        )
        title_label.pack(pady=12)

        # 创建内容框架
        content_frame = tk.Frame(self, bg='#f8fafc')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 创建标签和下拉框
        label_widget = tk.Label(
            content_frame,
            text=label,
            font=('Arial', 10),
            bg='#f8fafc',
            fg='#1e3a5f'
        )
        label_widget.grid(row=0, column=0, padx=5, pady=10, sticky='e')

        self.combo = ttk.Combobox(
            content_frame,
            values=values,
            font=('Arial', 10),
            state='readonly'
        )
        self.combo.grid(row=0, column=1, padx=5, pady=10, sticky='ew', ipadx=5, ipady=5)
        content_frame.grid_columnconfigure(1, weight=1)

        # 创建按钮框架
        button_frame = tk.Frame(self, bg='#f8fafc')
        button_frame.pack(fill=tk.X, padx=20, pady=15)

        ok_btn = tk.Button(
            button_frame,
            text='✓ 确定',
            command=self.on_ok,
            bg='#10b981',
            fg='#ffffff',
            font=('Arial', 10, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        ok_btn.pack(side=tk.LEFT, padx=5)

        cancel_btn = tk.Button(
            button_frame,
            text='✕ 取消',
            command=self.on_cancel,
            bg='#6b7280',
            fg='#ffffff',
            font=('Arial', 10, 'bold'),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)

        # 设置模态
        self.transient(parent)
        self.grab_set()

        # 居中显示
        self.update_idletasks()
        width = max(self.winfo_width(), 400)
        height = max(self.winfo_height(), 200)
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def on_ok(self):
        """确定按钮点击事件"""
        self.result = self.combo.get()
        self.destroy()
    
    def on_cancel(self):
        """取消按钮点击事件"""
        self.destroy()

def show_error(message):
    """显示错误消息"""
    messagebox.showerror("错误", message)

def show_info(message):
    """显示信息消息"""
    messagebox.showinfo("信息", message)

def show_warning(message):
    """显示警告消息"""
    messagebox.showwarning("警告", message)

def format_date(date_str):
    """格式化日期字符串"""
    try:
        date = datetime.datetime.strptime(date_str, '%Y-%m-%d')
        return date.strftime('%Y-%m-%d')
    except:
        return date_str

def format_money(amount):
    """格式化金额"""
    try:
        return f"¥{float(amount):.2f}"
    except:
        return amount

def create_colored_button(parent, text, command, btn_type='primary', **kwargs):
    """创建带颜色的按钮

    btn_type options:
    - primary (蓝色)
    - success (绿色)
    - danger (红色)
    - warning (橙色)
    - secondary (灰色)
    """
    colors = {
        'primary': '#3b82f6',
        'success': '#10b981',
        'danger': '#dc2626',
        'warning': '#f59e0b',
        'secondary': '#6b7280'
    }

    color = colors.get(btn_type, colors['primary'])

    btn_style = {
        'font': ('Arial', 10),
        'padx': 12,
        'pady': 6,
        'relief': tk.FLAT,
        'cursor': 'hand2',
        'border': 1,
        'bg': color,
        'fg': '#ffffff',
        'command': command
    }

    btn_style.update(kwargs)

    return tk.Button(parent, text=text, **btn_style)

def create_colored_title_frame(parent, title_text):
    """创建带彩色背景的标题框架

    返回标题框架和分割线框架的元组，用于放置按钮
    """
    # 创建顶部装饰框架
    header_frame = tk.Frame(parent, bg='#1e3a5f', height=80)
    header_frame.pack(fill=tk.X, padx=0, pady=0)
    header_frame.pack_propagate(False)

    # 标题
    title_label = tk.Label(
        header_frame,
        text=title_text,
        font=("Arial", 20, "bold"),
        bg='#1e3a5f',
        fg='#ffffff'
    )
    title_label.pack(pady=15)

    # 分割线
    separator = tk.Frame(header_frame, bg='#7dd3fc', height=2)
    separator.pack(fill=tk.X, padx=0, pady=0)
    separator.pack_propagate(False)

    return header_frame 