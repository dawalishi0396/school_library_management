#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 助手查询界面 - Tkinter GUI
支持自然语言查询（AI 驱动）+ 快速模板查询
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
from datetime import datetime
from utils import TableFrame, show_error, show_info, show_warning, create_colored_button
from ai_assistant import get_ai_assistant

class AIQueryFrame(ttk.Frame):
    """智能查询助手 - AI 驱动 + 模板备选"""
    
    # 快速查询模板（右下角）
    QUICK_TEMPLATES = {
        '所有图书': 'SELECT * FROM books',
        '在库图书': 'SELECT * FROM books WHERE `在库数量` > 0',
        '所有读者': 'SELECT * FROM readers',
        '借出中': 'SELECT br.*, b.`书名`, r.`姓名` FROM borrow_records br LEFT JOIN books b ON br.`索书号`=b.`索书号` LEFT JOIN readers r ON br.`读者卡号`=r.`读者卡号` WHERE br.`状态`="借出中"',
        '超期记录': 'SELECT br.*, b.`书名`, r.`姓名` FROM borrow_records br LEFT JOIN books b ON br.`索书号`=b.`索书号` LEFT JOIN readers r ON br.`读者卡号`=r.`读者卡号` WHERE br.`状态`="已逾期"',
        '罚款记录': 'SELECT br.`借阅记录编号`, r.`姓名`, b.`书名`, f.`罚款金额` FROM borrow_records br LEFT JOIN fines f ON br.`借阅记录编号`=f.`借阅记录编号` LEFT JOIN readers r ON br.`读者卡号`=r.`读者卡号` LEFT JOIN books b ON br.`索书号`=b.`索书号` WHERE f.`罚款金额` IS NOT NULL',
        '借阅历史': 'SELECT * FROM borrow_records ORDER BY `借阅日期` DESC',
    }
    
    def __init__(self, parent, db, theme):
        super().__init__(parent)
        self.db = db
        self.theme = theme
        self.ai_assistant = None
        self.query_history = []
        self.current_query_sql = None
        
        self.pack(fill=tk.BOTH, expand=True)
        
        # 尝试初始化 AI 助手
        self._init_ai_assistant()
        
        # 创建 UI
        self._create_ui()
    
    def _init_ai_assistant(self):
        """初始化 AI 助手"""
        try:
            self.ai_assistant = get_ai_assistant()
            self.ai_status = "ready"
        except Exception as e:
            self.ai_assistant = None
            self.ai_status = "error"
            print(f"❌ 初始化 AI 助手失败: {e}")
    
    def _update_ai_status_label(self):
        """更新 AI 状态标签"""
        if self.ai_assistant and hasattr(self.ai_assistant.chat, 'model_loaded'):
            if self.ai_assistant.chat.model_loaded:
                self.ai_status_label.config(text="✅ Ollama 已连接", foreground="#10b981")
            else:
                self.ai_status_label.config(text="⏳ 连接中...", foreground="#f59e0b")
        else:
            self.ai_status_label.config(text="❌ Ollama 未就绪", foreground="#dc2626")
    
    def _create_ui(self):
        """创建用户界面"""
        # ===== 顶部状态栏 =====
        status_frame = ttk.Frame(self)
        status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        status_label = ttk.Label(status_frame, text="🤖 Ollama Qwen3 智能查询", 
                                font=("Arial", 14, "bold"))
        status_label.pack(side=tk.LEFT)
        
        self.ai_status_label = ttk.Label(status_frame, text="", 
                                        font=("Arial", 10))
        self.ai_status_label.pack(side=tk.RIGHT, padx=5)
        self._update_ai_status_label()
        
        separator = ttk.Separator(self, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, padx=10)
        
        # ===== 主容器 =====
        main_container = ttk.Frame(self)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ===== 左侧：自然语言查询输入 =====
        left_frame = ttk.Frame(main_container)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        input_title = ttk.Label(left_frame, text="📝 自然语言查询", 
                               font=("Arial", 11, "bold"))
        input_title.pack(pady=(0, 5))
        
        input_label = ttk.Label(left_frame, text="用自然语言描述查询需求（由 AI 转换为 SQL）：")
        input_label.pack(anchor=tk.W, pady=(5, 2))
        
        self.query_input = scrolledtext.ScrolledText(
            left_frame,
            height=8,
            width=40,
            wrap=tk.WORD,
            font=("微软雅黑", 10)
        )
        self.query_input.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        
        # 查询按钮
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=8)
        
        self.search_button = create_colored_button(
            button_frame,
            "🔍 AI 查询",
            self._on_search,
            'success'
        )
        self.search_button.pack(side=tk.LEFT, padx=3)
        
        clear_button = create_colored_button(
            button_frame,
            "清空",
            lambda: self.query_input.delete('1.0', tk.END),
            'danger'
        )
        clear_button.pack(side=tk.LEFT, padx=3)
        
        # ===== 右侧容器 =====
        right_frame = ttk.Frame(main_container, width=240)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        right_frame.pack_propagate(False)
        
        # 右侧上部：查询历史
        history_label = ttk.Label(right_frame, text="📋 查询历史",
                                 font=("Arial", 11, "bold"))
        history_label.pack(pady=(0, 5))
        
        self.history_listbox = tk.Listbox(
            right_frame,
            height=6,
            font=("Arial", 9),
            relief=tk.SUNKEN,
            bd=1
        )
        self.history_listbox.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        self.history_listbox.bind('<<ListboxSelect>>', self._on_history_select)
        
        history_clear = tk.Button(
            right_frame,
            text="清空历史",
            font=("Arial", 9),
            bg="#dc2626",
            fg="white",
            relief=tk.FLAT,
            padx=8,
            pady=4,
            command=self._clear_history
        )
        history_clear.pack(fill=tk.X, pady=(0, 10))
        
        # 右侧下部：快速查询模板
        template_label = ttk.Label(right_frame, text="⚡ 快速查询",
                                  font=("Arial", 10, "bold"))
        template_label.pack(pady=(5, 8))
        
        # 创建模板按钮网格容器（固定高度）
        template_grid_frame = tk.Frame(right_frame, height=120)
        template_grid_frame.pack(fill=tk.X, pady=(0, 10))
        template_grid_frame.pack_propagate(False)
        
        # 使用网格布局排列按钮（3列）
        templates_list = list(self.QUICK_TEMPLATES.keys())
        for idx, template_name in enumerate(templates_list):
            row = idx // 3
            col = idx % 3
            
            btn = tk.Button(
                template_grid_frame,
                text=template_name,
                font=("Arial", 8),
                bg="#6366f1",
                fg="white",
                relief=tk.FLAT,
                padx=4,
                pady=3,
                command=lambda name=template_name: self._execute_template(name)
            )
            btn.grid(row=row, column=col, sticky=tk.EW, padx=2, pady=2)
        
        # 配置列的权重以使按钮均匀分布
        for col in range(3):
            template_grid_frame.columnconfigure(col, weight=1)
        
        # ===== 查询过程信息 =====
        process_title = ttk.Label(self, text="🔄 查询过程",
                                 font=("Arial", 11, "bold"))
        process_title.pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        self.process_text = scrolledtext.ScrolledText(
            self,
            height=3,
            wrap=tk.WORD,
            font=("Courier", 9),
            bg="#f8fafc",
            relief=tk.SUNKEN,
            bd=1
        )
        self.process_text.pack(fill=tk.X, padx=10, pady=(0, 10))
        self.process_text.config(state=tk.DISABLED)
        
        # ===== 结果表格 =====
        result_title = ttk.Label(self, text="📊 查询结果",
                                font=("Arial", 11, "bold"))
        result_title.pack(anchor=tk.W, padx=10, pady=(0, 5))
        
        self.result_table = None
        self.result_frame = ttk.Frame(self)
        self.result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
    
    def _log_process(self, message):
        """记录查询过程信息"""
        self.process_text.config(state=tk.NORMAL)
        self.process_text.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] {message}\n")
        self.process_text.see(tk.END)
        self.process_text.config(state=tk.DISABLED)
    
    def _on_search(self):
        """执行 AI 查询"""
        query = self.query_input.get('1.0', tk.END).strip()
        
        if not query:
            show_warning("请输入查询内容")
            return
        
        if not self.ai_assistant:
            show_error("❌ AI 助手未初始化")
            return
        
        # 禁用按钮
        self.search_button.config(state=tk.DISABLED)
        
        # 清空之前的结果
        self.process_text.config(state=tk.NORMAL)
        self.process_text.delete('1.0', tk.END)
        self.process_text.config(state=tk.DISABLED)
        
        if self.result_table:
            self.result_table.destroy()
            self.result_table = None
        
        # 在后台线程中执行查询
        thread = threading.Thread(target=self._ai_query_thread, args=(query,), daemon=True)
        thread.start()
    
    def _ai_query_thread(self, query):
        """在后台线程中执行 AI 查询"""
        try:
            self._log_process("🔍 开始解析查询...")
            
            if not self.ai_assistant.chat.model_loaded:
                self._log_process("📦 检查 Ollama 连接...")
                if not self.ai_assistant.chat.check_connection():
                    self._log_process("❌ Ollama 连接失败")
                    self.search_button.config(state=tk.NORMAL)
                    return
            
            self._log_process("🤖 正在通过 AI 转换查询...")
            self._update_ai_status_label()
            
            # 自然语言转 SQL
            sql, error = self.ai_assistant.natural_lang_to_sql(query)
            
            if error:
                self._log_process(f"❌ {error}")
                # 尝试模板备选
                self._log_process("💡 尝试使用快速查询模板...")
                self._try_template_fallback(query)
                self.search_button.config(state=tk.NORMAL)
                return
            
            self._log_process(f"✅ SQL 生成成功")
            self._log_process(f"📄 SQL: {sql[:60]}...")
            self.current_query_sql = sql
            
            # 执行 SQL
            self._log_process("🔄 执行数据库查询...")
            result, error = self.ai_assistant.execute_query(sql)
            
            if error:
                self._log_process(f"❌ {error}")
                self.search_button.config(state=tk.NORMAL)
                return
            
            self._log_process(f"✅ 查询成功，获得 {len(result)} 行数据")
            
            # 显示结果
            self._display_results(result)
            
            # 添加到历史
            self._add_to_history(query)
            
        except Exception as e:
            self._log_process(f"❌ 错误: {e}")
        finally:
            self.search_button.config(state=tk.NORMAL)
    
    def _try_template_fallback(self, query):
        """尝试使用快速查询模板作为备选"""
        query_lower = query.lower()
        
        # 简单的关键字匹配
        keywords_map = {
            '所有图书': '所有图书',
            '在库': '在库图书',
            '读者': '所有读者',
            '借出': '借出中',
            '超期': '超期记录',
            '罚款': '罚款记录',
            '历史': '借阅历史',
        }
        
        matched_template = None
        for keyword, template_name in keywords_map.items():
            if keyword in query_lower:
                matched_template = template_name
                break
        
        if matched_template:
            self._log_process(f"✨ 匹配到模板: {matched_template}")
            self._execute_template(matched_template)
        else:
            self._log_process("⚠️  无法匹配合适的查询模板")
    
    def _execute_template(self, template_name):
        """执行快速查询模板"""
        sql = self.QUICK_TEMPLATES.get(template_name)
        if not sql:
            show_error(f"模板不存在: {template_name}")
            return
        
        # 清空输出
        self.process_text.config(state=tk.NORMAL)
        self.process_text.delete('1.0', tk.END)
        self.process_text.config(state=tk.DISABLED)
        
        if self.result_table:
            self.result_table.destroy()
            self.result_table = None
        
        # 在后台线程执行
        thread = threading.Thread(target=self._template_query_thread, args=(template_name, sql), daemon=True)
        thread.start()
    
    def _template_query_thread(self, template_name, sql):
        """后台快速查询线程"""
        try:
            self._log_process(f"⚡ 快速查询: {template_name}")
            self._log_process(f"🔄 SQL: {sql[:60]}...")
            
            # 执行查询
            result = self.db.db.execute_query(sql)
            
            if result is None:
                self._log_process("❌ 查询失败")
                return
            
            if not result:
                self._log_process("⚠️  查询结果为空")
                return
            
            self._log_process(f"✅ 查询成功，获得 {len(result)} 行数据")
            
            # 显示结果
            self._display_results(result)
            
            # 添加到历史
            self._add_to_history(template_name, is_template=True)
            
        except Exception as e:
            self._log_process(f"❌ 错误: {e}")
    
    def _display_results(self, results):
        """显示查询结果"""
        if not results:
            return
        
        # 销毁旧表格
        if self.result_table:
            self.result_table.destroy()
            self.result_table = None
        
        # 获取列名
        if isinstance(results[0], dict):
            columns = tuple(results[0].keys())
        else:
            columns = tuple(f"列{i+1}" for i in range(len(results[0])))
        
        # 创建新表格
        self.result_table = TableFrame(
            self.result_frame,
            columns=columns,
            headings=columns
        )
        self.result_table.pack(fill=tk.BOTH, expand=True)
        
        # 添加数据
        for row in results:
            if isinstance(row, dict):
                values = tuple(row.values())
            else:
                values = tuple(row)
            
            # 格式化值
            formatted_values = []
            for v in values:
                if v is None:
                    formatted_values.append("-")
                elif isinstance(v, (int, float)):
                    formatted_values.append(str(v))
                else:
                    formatted_values.append(str(v)[:100])
            
            self.result_table.add_row(tuple(formatted_values))
    
    def _add_to_history(self, query_text, is_template=False):
        """添加查询到历史"""
        self.query_history.append({
            'query': query_text,
            'time': datetime.now().strftime('%H:%M:%S'),
            'sql': self.current_query_sql,
            'is_template': is_template
        })
        
        # 更新历史列表框
        prefix = "[T]" if is_template else "[AI]"
        display_text = query_text[:20] + "..." if len(query_text) > 20 else query_text
        self.history_listbox.insert(0, f"{prefix} {display_text}")
    
    def _on_history_select(self, event):
        """选择历史查询"""
        selection = self.history_listbox.curselection()
        if not selection:
            return
        
        # 反向索引
        index = len(self.query_history) - selection[0] - 1
        if 0 <= index < len(self.query_history):
            history_item = self.query_history[index]
            if history_item.get('is_template', False):
                # 这是一个模板查询
                self._execute_template(history_item['query'])
            else:
                # 这是一个 AI 查询
                self.query_input.delete('1.0', tk.END)
                self.query_input.insert(tk.END, history_item['query'])
    
    def _clear_history(self):
        """清空历史"""
        self.query_history.clear()
        self.history_listbox.delete(0, tk.END)
        show_info("历史已清空")
