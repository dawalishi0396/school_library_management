from database import DatabaseConnection

class DatabaseOperations:
    def __init__(self):
        self.db = DatabaseConnection()
        self.db.connect()

    def __del__(self):
        try:
            if hasattr(self, 'db') and self.db:
                self.db.disconnect()
        except (AttributeError, ReferenceError, Exception):
            # 忽略cleanup期间的任何错误
            pass

    # 图书管理相关操作
    def get_all_books(self):
        query = "SELECT * FROM books"
        return self.db.execute_query(query)

    def get_book_by_id(self, book_id):
        query = "SELECT * FROM books WHERE 索书号 = %s"
        result = self.db.execute_query(query, (str(book_id),))
        return result[0] if result else None

    def add_book(self, book_data):
        query = """
        INSERT INTO books (索书号, 书名, 作者, 出版社, 类别id, 总数, 在库数量)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            book_data['索书号'], book_data['书名'], book_data['作者'],
            book_data['出版社'], book_data['类别id'], book_data['总数'], book_data['在库数量']
        )
        return self.db.execute_query(query, params)

    def update_book(self, book_data):
        query = """
        UPDATE books 
        SET 书名 = %s, 作者 = %s, 出版社 = %s, 类别id = %s, 总数 = %s, 在库数量 = %s
        WHERE 索书号 = %s
        """
        params = (
            book_data['书名'], book_data['作者'], book_data['出版社'],
            book_data['类别id'], book_data['总数'], book_data['在库数量'], book_data['索书号']
        )
        return self.db.execute_query(query, params)

    def delete_book(self, book_id):
        query = "DELETE FROM books WHERE 索书号 = %s"
        return self.db.execute_query(query, (str(book_id),))

    # 读者管理相关操作
    def get_all_readers(self):
        query = "SELECT * FROM readers"
        return self.db.execute_query(query)

    def get_reader_by_id(self, reader_id):
        query = "SELECT * FROM readers WHERE 读者卡号 = %s"
        result = self.db.execute_query(query, (str(reader_id),))
        return result[0] if result else None

    def add_reader(self, reader_data):
        query = """
        INSERT INTO readers (读者卡号, 姓名, 证件号)
        VALUES (%s, %s, %s)
        """
        params = (reader_data['读者卡号'], reader_data['姓名'], reader_data['证件号'])
        return self.db.execute_query(query, params)

    def update_reader(self, reader_data):
        query = """
        UPDATE readers 
        SET 姓名 = %s, 证件号 = %s
        WHERE 读者卡号 = %s
        """
        params = (reader_data['姓名'], reader_data['证件号'], reader_data['读者卡号'])
        return self.db.execute_query(query, params)

    def delete_reader(self, reader_id):
        query = "DELETE FROM readers WHERE 读者卡号 = %s"
        return self.db.execute_query(query, (str(reader_id),))

    # 借阅管理相关操作
    def borrow_book(self, reader_id, book_id):
        # 调用借书存储过程，确保参数被正确处理为字符串类型
        return self.db.execute_procedure('borrow_book', (str(reader_id), str(book_id), '@p_success', '@p_message'))

    def return_book(self, borrow_id):
        # 调用还书存储过程，确保参数被正确处理为字符串类型
        return self.db.execute_procedure('return_book', (str(borrow_id), '@p_success', '@p_message', '@p_fine_amount'))

    def renew_book(self, borrow_id):
        # 调用续借存储过程，确保参数被正确处理为字符串类型
        return self.db.execute_procedure('renew_book', (str(borrow_id), '@p_success', '@p_message', '@p_new_due_date'))

    def get_reader_borrow_history(self, reader_id):
        # 查询读者的借阅历史记录
        query = """
        SELECT
            br.借阅记录编号,
            b.索书号,
            b.书名,
            b.作者,
            p.名称 as 出版社,
            br.借阅日期,
            br.应还日期,
            br.归还日期,
            br.状态,
            CASE
                WHEN br.归还日期 IS NULL AND br.应还日期 < CURDATE()
                THEN DATEDIFF(CURDATE(), br.应还日期)
                WHEN br.应还日期 < br.归还日期
                THEN DATEDIFF(br.归还日期, br.应还日期)
                ELSE 0
            END as 超期天数,
            CASE
                WHEN DATEDIFF(CURDATE(), br.应还日期) > 0 AND br.归还日期 IS NULL
                THEN DATEDIFF(CURDATE(), br.应还日期) * 0.5
                WHEN DATEDIFF(br.归还日期, br.应还日期) > 0
                THEN DATEDIFF(br.归还日期, br.应还日期) * 0.5
                ELSE 0
            END as 罚款金额
        FROM borrow_records br
        JOIN books b ON br.索书号 = b.索书号
        JOIN publishers p ON b.出版社 = p.出版社号
        WHERE br.读者卡号 = %s
        ORDER BY br.借阅日期 DESC
        """
        return self.db.execute_query(query, (str(reader_id),))

    def get_all_borrow_records(self):
        query = "SELECT * FROM borrow_records"
        return self.db.execute_query(query)

    def get_borrow_record_by_id(self, borrow_id):
        query = "SELECT * FROM borrow_records WHERE 借阅记录编号 = %s"
        result = self.db.execute_query(query, (str(borrow_id),))
        return result[0] if result else None

    # 罚款管理相关操作
    def get_all_fines(self):
        query = "SELECT * FROM fines"
        return self.db.execute_query(query)

    def get_fine_by_borrow_id(self, borrow_id):
        query = "SELECT * FROM fines WHERE 借阅记录编号 = %s"
        result = self.db.execute_query(query, (str(borrow_id),))
        return result[0] if result else None

    def add_fine(self, fine_data):
        query = """
        INSERT INTO fines (借阅记录编号, 罚款金额)
        VALUES (%s, %s)
        """
        params = (str(fine_data['借阅记录编号']), fine_data['罚款金额'])
        return self.db.execute_query(query, params)

    # 类别管理相关操作
    def get_all_categories(self):
        query = "SELECT * FROM categories"
        return self.db.execute_query(query)

    def add_category(self, category_name):
        query = "INSERT INTO categories (类别名称) VALUES (%s)"
        return self.db.execute_query(query, (category_name,))

    def delete_category(self, category_id):
        query = "DELETE FROM categories WHERE 类别id = %s"
        return self.db.execute_query(query, (category_id,))

    def delete_category_with_history(self, category_id, reason=''):
        """删除类别并记录历史"""
        # 先获取原始数据
        query = "SELECT * FROM categories WHERE 类别id = %s"
        result = self.db.execute_query(query, (category_id,))
        if not result:
            return False

        category_data = result[0]

        # 记录删除历史
        self.record_delete_history('categories', category_id, category_data, reason)

        # 执行删除
        delete_query = "DELETE FROM categories WHERE 类别id = %s"
        return self.db.execute_query(delete_query, (category_id,)) is not None

    def restore_category(self, delete_history_id):
        """恢复已删除的类别"""
        import json

        # 获取删除历史
        query = "SELECT * FROM delete_history WHERE 删除记录号 = %s"
        history = self.db.execute_query(query, (delete_history_id,))
        if not history:
            return False

        history = history[0]
        if history['表名'] != 'categories':
            return False

        # 解析原始数据
        original_data = json.loads(history['原始数据'])

        # 重新插入数据
        try:
            insert_query = """
            INSERT INTO categories (类别id, 类别名称)
            VALUES (%s, %s)
            """
            self.db.execute_query(insert_query, (original_data['类别id'], original_data['类别名称']))

            # 更新删除历史标记为已恢复
            update_query = "UPDATE delete_history SET 是否已恢复 = TRUE WHERE 删除记录号 = %s"
            self.db.execute_query(update_query, (delete_history_id,))

            return True
        except Exception as e:
            print(f"恢复类别失败: {e}")
            return False

    def get_books_by_category(self, category_id):
        """获取某类别下的书籍数量"""
        query = "SELECT COUNT(*) as count FROM books WHERE 类别id = %s"
        result = self.db.execute_query(query, (category_id,))
        return result[0]['count'] if result else 0

    def get_category_books_detail(self, category_id):
        """获取某类别下的书籍详情"""
        query = "SELECT 索书号, 书名, 作者 FROM books WHERE 类别id = %s ORDER BY 索书号"
        return self.db.execute_query(query, (category_id,)) or []
    def get_all_publishers(self):
        query = "SELECT * FROM publishers"
        return self.db.execute_query(query)

    def add_publisher(self, publisher_data):
        query = """
        INSERT INTO publishers (名称, 地址, 联系电话)
        VALUES (%s, %s, %s)
        """
        params = (publisher_data['名称'], publisher_data['地址'], publisher_data['联系电话'])
        return self.db.execute_query(query, params)

    def delete_publisher(self, publisher_id):
        query = "DELETE FROM publishers WHERE 出版社号 = %s"
        return self.db.execute_query(query, (publisher_id,))

    def delete_publisher_with_history(self, publisher_id, reason=''):
        """删除出版社并记录历史"""
        # 先获取原始数据
        query = "SELECT * FROM publishers WHERE 出版社号 = %s"
        result = self.db.execute_query(query, (publisher_id,))
        if not result:
            return False

        publisher_data = result[0]

        # 记录删除历史
        self.record_delete_history('publishers', publisher_id, publisher_data, reason)

        # 执行删除
        delete_query = "DELETE FROM publishers WHERE 出版社号 = %s"
        return self.db.execute_query(delete_query, (publisher_id,)) is not None

    def restore_publisher(self, delete_history_id):
        """恢复已删除的出版社"""
        import json

        # 获取删除历史
        query = "SELECT * FROM delete_history WHERE 删除记录号 = %s"
        history = self.db.execute_query(query, (delete_history_id,))
        if not history:
            return False

        history = history[0]
        if history['表名'] != 'publishers':
            return False

        # 解析原始数据
        original_data = json.loads(history['原始数据'])

        # 重新插入数据
        try:
            insert_query = """
            INSERT INTO publishers (出版社号, 名称, 地址, 联系电话)
            VALUES (%s, %s, %s, %s)
            """
            self.db.execute_query(insert_query, (
                original_data['出版社号'],
                original_data['名称'],
                original_data['地址'],
                original_data['联系电话']
            ))

            # 更新删除历史标记为已恢复
            update_query = "UPDATE delete_history SET 是否已恢复 = TRUE WHERE 删除记录号 = %s"
            self.db.execute_query(update_query, (delete_history_id,))

            return True
        except Exception as e:
            print(f"恢复出版社失败: {e}")
            return False

    def get_books_by_publisher(self, publisher_id):
        """获取某出版社下的书籍数量"""
        query = "SELECT COUNT(*) as count FROM books WHERE 出版社 = %s"
        result = self.db.execute_query(query, (publisher_id,))
        return result[0]['count'] if result else 0

    def get_publisher_books_detail(self, publisher_id):
        """获取某出版社下的书籍详情"""
        query = "SELECT 索书号, 书名, 作者 FROM books WHERE 出版社 = %s ORDER BY 索书号"
        return self.db.execute_query(query, (publisher_id,)) or []
    def get_book_info_view(self):
        query = "SELECT * FROM book_info_view"
        return self.db.execute_query(query)

    def get_borrow_info_view(self):
        query = "SELECT * FROM borrow_info_view"
        return self.db.execute_query(query)

    # 自定义函数调用
    def calculate_overdue_days(self, borrow_date, due_date, return_date):
        query = "SELECT calculate_overdue_days(%s, %s, %s) AS overdue_days"
        result = self.db.execute_query(query, (borrow_date, due_date, return_date))
        return result[0]['overdue_days'] if result else 0

    def calculate_fine(self, overdue_days):
        query = "SELECT calculate_fine(%s) AS fine_amount"
        result = self.db.execute_query(query, (str(overdue_days),))
        return result[0]['fine_amount'] if result else 0

    # ========== 删除历史管理 ==========

    def record_delete_history(self, table_name, record_id, original_data, reason=''):
        """
        记录删除操作到删除历史表
        """
        import json
        try:
            query = """
            INSERT INTO delete_history (表名, 记录ID, 原始数据, 删除原因)
            VALUES (%s, %s, %s, %s)
            """
            params = (
                table_name,
                str(record_id),
                json.dumps(original_data, ensure_ascii=False, default=str),
                reason
            )
            return self.db.execute_query(query, params)
        except Exception as e:
            print(f"记录删除历史失败: {e}")
            return None

    def get_delete_history(self, limit=100):
        """获取所有删除历史"""
        query = """
        SELECT * FROM delete_history 
        WHERE 是否已恢复 = FALSE
        ORDER BY 删除时间 DESC
        LIMIT %s
        """
        return self.db.execute_query(query, (limit,))

    def get_delete_history_by_table(self, table_name, limit=100):
        """按表名获取删除历史"""
        query = """
        SELECT * FROM delete_history 
        WHERE 表名 = %s AND 是否已恢复 = FALSE
        ORDER BY 删除时间 DESC
        LIMIT %s
        """
        return self.db.execute_query(query, (table_name, limit))

    def get_all_delete_history(self, limit=100):
        """获取所有删除历史，包括已恢复的"""
        query = """
        SELECT * FROM delete_history 
        ORDER BY 删除时间 DESC
        LIMIT %s
        """
        return self.db.execute_query(query, (limit,))

    # ========== 图书删除/恢复 ==========

    def delete_book_with_history(self, book_id, reason=''):
        """删除图书并记录历史"""
        # 先获取原始数据
        book_data = self.get_book_by_id(book_id)
        if not book_data:
            return False
        
        # 记录删除历史
        self.record_delete_history('books', book_id, book_data, reason)
        
        # 执行删除
        query = "DELETE FROM books WHERE 索书号 = %s"
        result = self.db.execute_query(query, (str(book_id),))
        return result is not None

    def restore_book(self, delete_history_id):
        """恢复已删除的图书"""
        import json
        
        # 获取删除历史
        query = "SELECT * FROM delete_history WHERE 删除记录号 = %s"
        history = self.db.execute_query(query, (delete_history_id,))
        if not history:
            return False
        
        history = history[0]
        if history['表名'] != 'books':
            return False
        
        # 恢复数据
        original_data = json.loads(history['原始数据'])
        result = self.add_book({
            '索书号': original_data['索书号'],
            '书名': original_data['书名'],
            '作者': original_data['作者'],
            '出版社': original_data['出版社'],
            '类别id': original_data['类别id'],
            '总数': original_data['总数'],
            '在库数量': original_data['在库数量']
        })
        
        # 标记为已恢复
        if result:
            update_query = """
            UPDATE delete_history 
            SET 是否已恢复 = TRUE, 恢复时间 = NOW()
            WHERE 删除记录号 = %s
            """
            self.db.execute_query(update_query, (delete_history_id,))
        
        return result is not None

    # ========== 读者删除/恢复 ==========

    def delete_reader_with_history(self, reader_id, reason=''):
        """删除读者并记录历史"""
        # 先获取原始数据
        reader_data = self.get_reader_by_id(reader_id)
        if not reader_data:
            return False
        
        # 记录删除历史
        self.record_delete_history('readers', reader_id, reader_data, reason)
        
        # 执行删除
        query = "DELETE FROM readers WHERE 读者卡号 = %s"
        result = self.db.execute_query(query, (str(reader_id),))
        return result is not None

    def restore_reader(self, delete_history_id):
        """恢复已删除的读者"""
        import json
        
        # 获取删除历史
        query = "SELECT * FROM delete_history WHERE 删除记录号 = %s"
        history = self.db.execute_query(query, (delete_history_id,))
        if not history:
            return False
        
        history = history[0]
        if history['表名'] != 'readers':
            return False
        
        # 恢复数据
        original_data = json.loads(history['原始数据'])
        result = self.add_reader({
            '读者卡号': original_data['读者卡号'],
            '姓名': original_data['姓名'],
            '证件号': original_data['证件号']
        })
        
        # 标记为已恢复
        if result:
            update_query = """
            UPDATE delete_history 
            SET 是否已恢复 = TRUE, 恢复时间 = NOW()
            WHERE 删除记录号 = %s
            """
            self.db.execute_query(update_query, (delete_history_id,))
        
        return result is not None

    # ========== 借阅记录删除/恢复 ==========

    def delete_borrow_record_with_history(self, borrow_id, reason=''):
        """删除借阅记录并记录历史（会级联删除相关的罚款记录）"""
        # 先获取原始数据
        borrow_data = self.get_borrow_record_by_id(borrow_id)
        if not borrow_data:
            return False
        
        try:
            # 第一步：检查是否有相关的罚款记录，如果有就删除它们
            fine_data = self.db.execute_query(
                "SELECT * FROM fines WHERE 借阅记录编号 = %s",
                (str(borrow_id),)
            )
            
            if fine_data:
                for fine in fine_data:
                    # 记录罚款删除历史
                    self.record_delete_history('fines', fine['罚款记录号'], fine, 
                                             reason=f'级联删除（关联借阅记录{borrow_id}）')
                    # 删除罚款记录
                    self.db.execute_query(
                        "DELETE FROM fines WHERE 罚款记录号 = %s",
                        (fine['罚款记录号'],)
                    )
            
            # 第二步：记录借阅记录的删除历史
            self.record_delete_history('borrow_records', borrow_id, borrow_data, reason)
            
            # 第三步：删除借阅记录
            query = "DELETE FROM borrow_records WHERE 借阅记录编号 = %s"
            result = self.db.execute_query(query, (str(borrow_id),))
            return result is not None
            
        except Exception as e:
            print(f"删除借阅记录时出错: {e}")
            return False

    def restore_borrow_record(self, delete_history_id):
        """恢复已删除的借阅记录（同时恢复相关的级联删除的罚款记录）"""
        import json
        
        # 获取删除历史
        query = "SELECT * FROM delete_history WHERE 删除记录号 = %s"
        history = self.db.execute_query(query, (delete_history_id,))
        if not history:
            return False
        
        history = history[0]
        if history['表名'] != 'borrow_records':
            return False
        
        # 恢复数据（直接插入）
        original_data = json.loads(history['原始数据'])
        borrow_id = original_data['借阅记录编号']
        
        query = """
        INSERT INTO borrow_records (借阅记录编号, 读者卡号, 索书号, 借阅日期, 应还日期, 归还日期, 状态)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            borrow_id,
            original_data['读者卡号'],
            original_data['索书号'],
            original_data['借阅日期'],
            original_data['应还日期'],
            original_data.get('归还日期'),
            original_data.get('状态', '借出中')
        )
        result = self.db.execute_query(query, params)
        
        # 标记为已恢复
        if result is not None:
            update_query = """
            UPDATE delete_history 
            SET 是否已恢复 = TRUE, 恢复时间 = NOW()
            WHERE 删除记录号 = %s
            """
            self.db.execute_query(update_query, (delete_history_id,))
            
            # 第二步：恢复相关的罚款记录（查找所有因为级联删除而被删除的相关罚款）
            fine_histories = self.db.execute_query(
                """SELECT * FROM delete_history 
                   WHERE 表名 = 'fines' AND 是否已恢复 = FALSE
                   AND 删除原因 LIKE %s""",
                (f'%关联借阅记录{borrow_id}%',)
            )
            
            if fine_histories:
                for fine_history in fine_histories:
                    # 恢复每个相关的罚款
                    fine_data = json.loads(fine_history['原始数据'])
                    fine_query = """
                    INSERT INTO fines (罚款记录号, 借阅记录编号, 罚款金额)
                    VALUES (%s, %s, %s)
                    """
                    fine_params = (
                        fine_data['罚款记录号'],
                        fine_data['借阅记录编号'],
                        fine_data['罚款金额']
                    )
                    fine_result = self.db.execute_query(fine_query, fine_params)
                    
                    # 标记罚款恢复历史为已恢复
                    if fine_result is not None:
                        fine_update_query = """
                        UPDATE delete_history 
                        SET 是否已恢复 = TRUE, 恢复时间 = NOW()
                        WHERE 删除记录号 = %s
                        """
                        self.db.execute_query(fine_update_query, (fine_history['删除记录号'],))
        
        return result is not None

    # ========== 罚款删除/恢复 ==========

    def delete_fine_with_history(self, fine_id, reason=''):
        """删除罚款记录并记录历史"""
        # 先获取原始数据
        query = "SELECT * FROM fines WHERE 罚款记录号 = %s"
        fine_data = self.db.execute_query(query, (str(fine_id),))
        if not fine_data:
            return False
        
        fine_data = fine_data[0]
        # 记录删除历史
        self.record_delete_history('fines', fine_id, fine_data, reason)
        
        # 执行删除
        query = "DELETE FROM fines WHERE 罚款记录号 = %s"
        result = self.db.execute_query(query, (str(fine_id),))
        return result is not None

    def restore_fine(self, delete_history_id):
        """恢复已删除的罚款记录"""
        import json
        
        # 获取删除历史
        query = "SELECT * FROM delete_history WHERE 删除记录号 = %s"
        history = self.db.execute_query(query, (delete_history_id,))
        if not history:
            return False
        
        history = history[0]
        if history['表名'] != 'fines':
            return False
        
        # 恢复数据（直接插入）
        original_data = json.loads(history['原始数据'])
        query = """
        INSERT INTO fines (罚款记录号, 借阅记录编号, 罚款金额)
        VALUES (%s, %s, %s)
        """
        params = (
            original_data['罚款记录号'],
            original_data['借阅记录编号'],
            original_data['罚款金额']
        )
        result = self.db.execute_query(query, params)
        
        # 标记为已恢复
        if result is not None:
            update_query = """
            UPDATE delete_history 
            SET 是否已恢复 = TRUE, 恢复时间 = NOW()
            WHERE 删除记录号 = %s
            """
            self.db.execute_query(update_query, (delete_history_id,))
        
        return result is not None