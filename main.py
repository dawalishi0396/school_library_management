import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

# 导入自定义模块
from db_ops import DatabaseOperations
from utils import TableFrame, EntryDialog, ComboBoxDialog, show_error, show_info, show_warning

# 导入功能模块
from books import BookManagementFrame, CategoryManagementFrame, PublisherManagementFrame
from readers import ReaderManagementFrame
from borrows import BorrowManagementFrame, ReturnManagementFrame, RenewManagementFrame
from fines import FineManagementFrame
from queries import BookQueryFrame, BorrowQueryFrame, ReaderHistoryFrame
from ai_query_frame import AIQueryFrame

# ============ 颜色主题定义 ============
THEME = {
    'primary': '#1e3a5f',        # 深蓝
    'primary_dark': '#0f2438',   # 更深蓝
    'primary_light': '#2d5a8c',  # 浅蓝
    'accent': '#7dd3fc',         # 亮蓝
    'accent_light': '#e0e7ff',   # 非常浅蓝
    'hover': '#193a5f',          # 悬停颜色
    'danger': '#dc2626',         # 危险红
    'danger_dark': '#991b1b',    # 深红
    'success': '#10b981',        # 成功绿
    'text_primary': '#ffffff',   # 主文字
    'text_secondary': '#e0e7ff', # 副文字
    'bg_main': '#ffffff',        # 主背景
    'bg_secondary': '#f8fafc',   # 二级背景
}


class ModernNavigationBar:
    """现代化左侧导航栏 - 支持可折叠菜单和科技特效"""
    
    def __init__(self, parent, on_select_callback):
        self.parent = parent
        self.on_select_callback = on_select_callback
        self.expanded_items = {}
        self.selected_item = None  # 跟踪选中的菜单项
        self.submenu_frames = {}  # 存储子菜单框架
        self.arrow_labels = {}  # 存储箭头标签引用
        self.submenu_items = {}  # 存储所有子菜单项的引用，用于更新颜色
        
        # 创建导航栏框架
        self.nav_frame = tk.Frame(parent, bg=THEME['primary'], width=240, relief=tk.RAISED, bd=1)
        self.nav_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)
        self.nav_frame.pack_propagate(False)
        
        self.nav_width = 240
        self.nav_frame.config(width=self.nav_width)
        
        # 标题区域
        self.create_header()
        
        # 分割线
        separator = tk.Frame(self.nav_frame, bg=THEME['primary_light'], height=3)
        separator.pack(fill=tk.X, pady=10, padx=0)
        
        # 菜单容器
        self.menu_container = tk.Frame(self.nav_frame, bg=THEME['primary'])
        self.menu_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # 菜单项定义
        self.menu_items = [
            {
                'name': '📖 图书',
                'key': 'books',
                'subitems': [
                    ('信息', 'book_info'),
                    ('类别', 'book_category'),
                    ('出版', 'book_publisher'),
                ]
            },
            {
                'name': '👥 读者',
                'key': 'readers',
                'subitems': [
                    ('管理', 'reader_management'),
                ]
            },
            {
                'name': '📚 借阅',
                'key': 'borrows',
                'subitems': [
                    ('借书', 'borrow_book'),
                    ('还书', 'return_book'),
                    ('续借', 'renew_book'),
                ]
            },
            {
                'name': '💰 罚款',
                'key': 'fines',
                'subitems': [
                    ('管理', 'fine_management'),
                ]
            },
            {
                'name': '🔍 查询',
                'key': 'queries',
                'subitems': [
                    ('图书', 'query_book'),
                    ('借阅', 'query_borrow'),
                    ('历史', 'reader_history'),
                ]
            },
            {
                'name': '🤖 AI助手',
                'key': 'ai',
                'subitems': [
                    ('智能查询', 'ai_query'),
                ]
            },
            {
                'name': '⚙️  设置',
                'key': 'settings',
                'subitems': [
                    ('关于', 'about'),
                ]
            },
        ]
        
        # 创建菜单项
        self.create_menu_items()
        
        # 底部区域
        self.create_footer()
    
    def create_header(self):
        """创建头部标题区"""
        header_frame = tk.Frame(self.nav_frame, bg=THEME['primary_dark'], height=90)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)

        # 系统标题
        title_container = tk.Frame(header_frame, bg=THEME['primary_dark'])
        title_container.pack(pady=10)

        title_label = tk.Label(
            title_container,
            text='📚 图书管理系统',
            bg=THEME['primary_dark'],
            fg=THEME['text_primary'],
            font=('Arial', 13, 'bold'),
            justify=tk.CENTER
        )
        title_label.pack()

        # 英文标题
        subtitle_label = tk.Label(
            title_container,
            text='Library Management System',
            bg=THEME['primary_dark'],
            fg=THEME['accent_light'],
            font=('Arial', 9),
            justify=tk.CENTER
        )
        subtitle_label.pack()
    
    def create_menu_items(self):
        """创建菜单项"""
        for menu_item in self.menu_items:
            self.create_menu_group(menu_item)
    
    def create_menu_group(self, menu_item):
        """创建可折叠的菜单组"""
        group_key = menu_item['key']
        self.expanded_items[group_key] = False

        # 主菜单项框架
        main_item_frame = tk.Frame(self.menu_container, bg=THEME['primary'], height=50)
        main_item_frame.pack(fill=tk.X, padx=0, pady=2)
        main_item_frame.pack_propagate(False)

        # 按钮框架
        main_btn_frame = tk.Frame(main_item_frame, bg=THEME['primary'], relief=tk.FLAT)
        main_btn_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 左边框线
        indicator = tk.Frame(main_btn_frame, bg=THEME['accent'], width=3)
        indicator.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10), pady=2)

        # 菜单名称
        menu_label = tk.Label(
            main_btn_frame,
            text=menu_item['name'],
            bg=THEME['primary'],
            fg=THEME['text_primary'],
            font=('Arial', 12, 'bold'),
            justify=tk.LEFT
        )
        menu_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # 下拉箭头
        arrow_label = tk.Label(
            main_btn_frame,
            text='▼',
            bg=THEME['primary'],
            fg=THEME['accent'],
            font=('Arial', 9)
        )
        arrow_label.pack(side=tk.RIGHT, padx=5)

        # 悬停效果
        def on_main_hover(event=None):
            main_btn_frame.config(bg=THEME['hover'])
            menu_label.config(bg=THEME['hover'])
            arrow_label.config(bg=THEME['hover'])

        def on_main_leave(event=None):
            main_btn_frame.config(bg=THEME['primary'])
            menu_label.config(bg=THEME['primary'])
            arrow_label.config(bg=THEME['primary'])

        main_btn_frame.bind('<Enter>', on_main_hover)
        main_btn_frame.bind('<Leave>', on_main_leave)
        menu_label.bind('<Enter>', on_main_hover)
        menu_label.bind('<Leave>', on_main_leave)
        arrow_label.bind('<Enter>', on_main_hover)
        arrow_label.bind('<Leave>', on_main_leave)

        # 子菜单容器
        submenu_frame = tk.Frame(self.menu_container, bg=THEME['primary'])
        # 不立即pack，在展开时才pack
        self.submenu_frames[group_key] = submenu_frame
        self.arrow_labels[group_key] = arrow_label

        # 切换子菜单
        def toggle_submenu():
            self.expanded_items[group_key] = not self.expanded_items[group_key]
            self.refresh_submenu(submenu_frame, menu_item, arrow_label, group_key, main_item_frame)

        main_btn_frame.bind('<Button-1>', lambda e: toggle_submenu())
        main_btn_frame.config(cursor='hand2')
        menu_label.config(cursor='hand2')
        arrow_label.config(cursor='hand2')
        menu_label.bind('<Button-1>', lambda e: toggle_submenu())
        arrow_label.bind('<Button-1>', lambda e: toggle_submenu())

        # 初始状态
        self.refresh_submenu(submenu_frame, menu_item, arrow_label, group_key, main_item_frame)
    
    def refresh_submenu(self, submenu_frame, menu_item, arrow_label, group_key, main_item_frame):
        """刷新子菜单显示"""
        if self.expanded_items[group_key]:
            arrow_label.config(text='▲')
            # 清除旧的子菜单项
            for widget in submenu_frame.winfo_children():
                widget.destroy()
            # pack submenu_frame 到 main_item_frame 之后
            submenu_frame.pack(fill=tk.X, padx=0, pady=0, after=main_item_frame)
            # 创建新的子菜单项
            for subitem_name, subitem_key in menu_item['subitems']:
                self.create_submenu_item(submenu_frame, subitem_name, subitem_key, menu_item['key'])
        else:
            arrow_label.config(text='▼')
            # 隐藏 submenu_frame
            submenu_frame.pack_forget()
    
    def create_submenu_item(self, parent, name, key, parent_key):
        """创建子菜单项"""
        # 确定背景颜色：如果被选中则使用强调色
        is_selected = (self.selected_item == key)
        bg_color = THEME['accent'] if is_selected else THEME['primary_dark']
        fg_color = THEME['primary_dark'] if is_selected else THEME['text_secondary']
        
        sub_frame = tk.Frame(parent, bg=bg_color, height=40)
        sub_frame.pack(fill=tk.X, padx=0, pady=0)
        sub_frame.pack_propagate(False)
        
        # 保存菜单项引用用于后续更新
        if key not in self.submenu_items:
            self.submenu_items[key] = []
        self.submenu_items[key].append(('frame', sub_frame))
        
        # 保存原始颜色以便恢复
        original_bg = bg_color
        original_fg = fg_color
        
        def on_hover(event=None):
            if self.selected_item != key:
                sub_frame.config(bg=THEME['hover'])
                label.config(bg=THEME['hover'])
        
        def on_leave(event=None):
            if self.selected_item != key:
                sub_frame.config(bg=THEME['primary_dark'])
                label.config(bg=THEME['primary_dark'])
            else:
                sub_frame.config(bg=THEME['accent'])
                label.config(bg=THEME['accent'])
        
        def on_click(event=None):
            # 更新全局选中状态
            self.selected_item = key
            
            # 更新所有菜单项的颜色
            for item_key in self.submenu_items:
                for item_type, item_widget in self.submenu_items[item_key]:
                    if item_type == 'frame':
                        if item_key == key:
                            # 选中的项目
                            item_widget.config(bg=THEME['accent'])
                        else:
                            # 未选中的项目
                            item_widget.config(bg=THEME['primary_dark'])
                    elif item_type == 'label':
                        if item_key == key:
                            item_widget.config(fg=THEME['primary_dark'], bg=THEME['accent'])
                        else:
                            item_widget.config(fg=THEME['text_secondary'], bg=THEME['primary_dark'])
            
            # 调用回调函数
            self.on_select_callback(key)
        
        sub_frame.bind('<Enter>', on_hover)
        sub_frame.bind('<Leave>', on_leave)
        sub_frame.bind('<Button-1>', on_click)
        sub_frame.config(cursor='hand2')
        
        label = tk.Label(
            sub_frame,
            text=f'  ◆ {name}',
            bg=bg_color,
            fg=fg_color,
            font=('Arial', 11),
            justify=tk.LEFT
        )
        label.pack(fill=tk.BOTH, expand=True, padx=20, pady=8)
        
        # 存储 label 引用
        self.submenu_items[key].append(('label', label))
        
        label.bind('<Enter>', on_hover)
        label.bind('<Leave>', on_leave)
        label.bind('<Button-1>', on_click)
        label.config(cursor='hand2')

    def create_footer(self):
        """创建底部"""
        footer_frame = tk.Frame(self.nav_frame, bg=THEME['primary_dark'], height=70)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=0, pady=0)
        footer_frame.pack_propagate(False)
        
        # 退出按钮
        exit_btn = tk.Button(
            footer_frame,
            text='🚪 退出系统',
            bg=THEME['danger'],
            fg=THEME['text_primary'],
            font=('Arial', 11, 'bold'),
            border=0,
            relief=tk.FLAT,
            command=self.parent.quit,
            activebackground=THEME['danger_dark'],
            activeforeground=THEME['text_primary'],
            cursor='hand2',
            padx=10,
            pady=8
        )
        exit_btn.pack(fill=tk.X, padx=10, pady=10)


class ModernLibrarySystem:
    """现代化图书管理系统主程序"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("学校图书管理系统")
        self.root.geometry("1500x850")
        self.root.config(bg=THEME['bg_main'])
        
        # 设置最小窗口大小
        self.root.minsize(1000, 600)
        
        # 初始化数据库
        self.db = DatabaseOperations()
        
        # 当前显示的模块
        self.current_module = None
        self.current_frame = None
        
        # 创建主布局
        self.create_layout()
    
    def create_layout(self):
        """创建主布局"""
        # 创建容器框架
        container = tk.Frame(self.root, bg=THEME['bg_main'])
        container.pack(fill=tk.BOTH, expand=True)
        
        # 创建导航栏
        self.nav_bar = ModernNavigationBar(container, self.on_menu_select)
        
        # 创建主内容区域
        self.content_frame = tk.Frame(
            container,
            bg=THEME['bg_secondary'],
            relief=tk.RAISED,
            bd=1
        )
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 添加背景装饰
        bg_frame = tk.Frame(self.content_frame, bg=THEME['primary_light'], height=2)
        bg_frame.pack(fill=tk.X, padx=0, pady=0)
        bg_frame.pack_propagate(False)

        # 显示默认欢迎页面
        self.show_welcome()
    
    def on_menu_select(self, key):
        """菜单项选择回调"""
        self.show_module(key)
    
    def show_module(self, module_key):
        """显示指定的功能模块"""
        # 销毁旧模块
        if self.current_frame:
            self.current_frame.destroy()
        
        self.current_module = module_key
        
        # 根据键值显示对应模块
        module_map = {
            'book_info': ('图书信息', BookManagementFrame),
            'book_category': ('图书类别', CategoryManagementFrame),
            'book_publisher': ('出版社管理', PublisherManagementFrame),
            'reader_management': ('读者管理', ReaderManagementFrame),
            'borrow_book': ('借阅管理', BorrowManagementFrame),
            'return_book': ('归还管理', ReturnManagementFrame),
            'renew_book': ('续借管理', RenewManagementFrame),
            'fine_management': ('罚款管理', FineManagementFrame),
            'query_book': ('图书查询', BookQueryFrame),
            'query_borrow': ('借阅查询', BorrowQueryFrame),
            'reader_history': ('读者历史', ReaderHistoryFrame),
            'ai_query': ('AI智能查询', lambda parent, db: AIQueryFrame(parent, db, THEME)),
            'about': ('关于系统', self.AboutFrame),
        }
        
        if module_key in module_map:
            title, frame_class = module_map[module_key]
            self.current_frame = frame_class(self.content_frame, self.db)
        else:
            self.show_welcome()
    
    def show_welcome(self):
        """显示欢迎页面"""
        welcome_frame = tk.Frame(self.content_frame, bg=THEME['bg_secondary'])
        welcome_frame.pack(fill=tk.BOTH, expand=True)
        
        # 实际内容容器
        inner_frame = tk.Frame(welcome_frame, bg=THEME['bg_main'])
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 欢迎标题
        title = tk.Label(
            inner_frame,
            text='📚 欢迎使用',
            font=('Arial', 56, 'bold'),
            bg=THEME['bg_main'],
            fg=THEME['primary']
        )
        title.pack(pady=(40, 20))
        
        # 副标题
        subtitle = tk.Label(
            inner_frame,
            text='学校图书借阅管理系统',
            font=('Arial', 28),
            bg=THEME['bg_main'],
            fg=THEME['primary_light']
        )
        subtitle.pack(pady=10)
        
        # 版本信息
        version = tk.Label(
            inner_frame,
            text='智能图书管理解决方案',
            font=('Arial', 12),
            bg=THEME['bg_main'],
            fg=THEME['accent']
        )
        version.pack(pady=5)
        
        # 分割线
        separator = tk.Frame(inner_frame, bg=THEME['primary_light'], height=2)
        separator.pack(fill=tk.X, pady=30)
        
        # 提示文本
        hint = tk.Label(
            inner_frame,
            text='👈 请从左侧菜单选择功能开始\n\n🎯 快速导航：\n   • 📖 图书 - 管理图书及分类信息\n   • 👥 读者 - 管理读者卡信息\n   • 📚 借阅 - 处理借书、还书、续借等\n   • 💰 罚款 - 查看和管理罚款记录\n   • 🔍 查询 - 查询各类信息\n   • ⚙️  设置 - 系统设置和帮助',
            font=('Arial', 13),
            bg=THEME['bg_main'],
            fg=THEME['primary'],
            justify=tk.LEFT,
            wraplength=500
        )
        hint.pack(pady=30)
        
        self.current_frame = welcome_frame
    
    class AboutFrame(ttk.Frame):
        """关于窗口"""
        def __init__(self, parent, db):
            super().__init__(parent)
            self.pack(fill=tk.BOTH, expand=True)
            
            # 内部框架
            inner = tk.Frame(self, bg=THEME['bg_main'])
            inner.pack(fill=tk.BOTH, expand=True, padx=40, pady=60)
            
            # 标题
            title = tk.Label(
                inner,
                text='📚 关于系统',
                font=('Arial', 32, 'bold'),
                bg=THEME['bg_main'],
                fg=THEME['primary']
            )
            title.pack(pady=(0, 30))
            
            # 系统信息
            info_text = """
学校图书借阅管理系统 v1.0

项目简介：
这是一个完整的学校图书馆管理系统，
提供便捷高效的图书借阅和管理功能。

系统功能：
• 图书信息和分类管理
• 读者卡信息管理
• 借阅、归还、续借管理
• 罚款记录管理
• 多种查询报告

技术特点：
• 左侧导航设计
• 可折叠菜单结构
• 交互式用户界面
• 深蓝主题色系

数据库：MySQL 8.0
应用框架：Python + Tkinter

作者：宁文博 邱壑羽
            """
            
            info = tk.Label(
                inner,
                text=info_text.strip(),
                font=('Arial', 12),
                bg=THEME['bg_main'],
                fg=THEME['primary_light'],
                justify=tk.LEFT,
                wraplength=600
            )
            info.pack(pady=20)


def main():
    """主程序入口"""
    root = tk.Tk()
    app = ModernLibrarySystem(root)
    root.mainloop()


if __name__ == '__main__':
    import sys
    import os

    # 确保能找到所有模块
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

    try:
        print("""
╔═══════════════════════════════════════════════╗
║                                               ║
║    📚 学校图书借阅管理系统                     ║
║       School Library Management System        ║
║                                               ║
╚═══════════════════════════════════════════════╝
        """)
        print("正在启动应用程序...\n")
        main()
    except KeyboardInterrupt:
        print("\n\n程序已退出。")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        input("\n按 Enter 键关闭...")
