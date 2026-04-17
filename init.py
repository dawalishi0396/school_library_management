#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学校图书管理系统 - 数据库初始化脚本
支持触发器、存储过程、函数等高级特性
"""

import mysql.connector
from mysql.connector import Error
import sys
import re
import io
import codecs
import os

# 在 Windows 上处理 UTF-8 输出
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def parse_sql_file(filename):
    """
    解析 SQL 文件，处理 DELIMITER
    返回语句列表
    """
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    statements = []
    current_stmt = ""
    delimiter = ";"
    i = 0
    
    while i < len(content):
        # 检查 DELIMITER 声明
        if content[i:i+9] == 'DELIMITER':
            # 跳过空格
            j = i + 9
            while j < len(content) and content[j] in ' \t':
                j += 1
            
            # 读取新的 delimiter
            line_end = content.find('\n', j)
            if line_end == -1:
                line_end = len(content)
            
            new_delimiter = content[j:line_end].strip()
            delimiter = new_delimiter
            i = line_end + 1
            current_stmt = ""
            continue
        
        # 检查语句结束
        if content[i:i+len(delimiter)] == delimiter:
            # 检查是否以 DELIMITER 开头的行（DELIMITER 本身）
            if not current_stmt.strip().startswith('DELIMITER'):
                if current_stmt.strip():
                    statements.append(current_stmt.strip())
                current_stmt = ""
            i += len(delimiter)
            continue
        
        current_stmt += content[i]
        i += 1
    
    # 添加最后的语句
    if current_stmt.strip() and not current_stmt.strip().startswith('DELIMITER'):
        statements.append(current_stmt.strip())
    
    return statements

def clean_statement(stmt):
    """清理 SQL 语句"""
    # 移除行注释
    lines = []
    for line in stmt.split('\n'):
        # 移除 -- 之后的内容
        if '--' in line:
            line = line[:line.index('--')]
        lines.append(line.rstrip())
    
    stmt = '\n'.join(lines)
    # 移除多余的空白
    stmt = ' '.join(stmt.split())
    return stmt

def init_database():
    """初始化数据库"""
    
    config = {
        'host': 'localhost',
        'user': 'root',
        'password': '123456',
    }
    
    print("=" * 70)
    print("  学校图书借阅管理系统 - 数据库初始化")
    print("=" * 70)
    
    try:
        # Step 1: 连接
        print("\n[1/4] 连接到 MySQL 服务器...")
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        print("✓ 连接成功")
        
        # Step 2: 删除旧数据库
        print("\n[2/4] 准备数据库...")
        cursor.execute("DROP DATABASE IF EXISTS school_library")
        conn.commit()
        print("✓ 已删除旧数据库（如存在）")
        
        # Step 3: 解析 SQL 文件
        print("\n[3/4] 解析 SQL 脚本...")
        statements = parse_sql_file('create.sql')
        print(f"✓ 已解析 {len(statements)} 条语句")
        
        # Step 4: 执行语句
        print("\n[4/4] 执行 SQL 脚本...\n")
        
        success_count = 0
        error_count = 0
        
        for i, stmt in enumerate(statements, 1):
            stmt = clean_statement(stmt)
            
            if not stmt or stmt.startswith('--'):
                continue
            
            try:
                cursor.execute(stmt)
                
                # 只对 SELECT/WITH 查询清空结果，这样可以避免缓冲区未读
                if stmt.upper().startswith(('SELECT', 'WITH')):
                    try:
                        cursor.fetchall()
                    except:
                        pass
                else:
                    conn.commit()
                
                success_count += 1
                
                # 显示进度
                stmt_type = stmt.split()[0].upper()
                if stmt_type in ['CREATE', 'INSERT', 'DROP']:
                    print(f"  ✓ [{i:2d}] {stmt_type:10} → 成功")
                
            except Error as e:
                error_count += 1
                error_msg = str(e)
                stmt_preview = stmt[:50] + "..." if len(stmt) > 50 else stmt
                
                print(f"  ✗ [{i:2d}] 错误: {error_msg[:60]}")
                print(f"          语句: {stmt_preview}")
        
        print(f"\n执行统计:")
        print(f"  ✓ 成功: {success_count} 条")
        print(f"  ✗ 失败: {error_count} 条")
        
        # 清空任何未读结果
        try:
            while cursor.fetchone() is not None:
                pass
        except:
            pass
        
        cursor.close()
        conn.close()
        
        # 验证
        print("\n验证数据库...")
        verify_config = config.copy()
        verify_config['database'] = 'school_library'
        
        verify_conn = mysql.connector.connect(**verify_config)
        verify_cursor = verify_conn.cursor()
        
        # 检查表
        verify_cursor.execute("""
            SELECT TABLE_NAME FROM information_schema.TABLES 
            WHERE TABLE_SCHEMA = 'school_library'
        """)
        tables = verify_cursor.fetchall()
        
        # 检查视图
        verify_cursor.execute("""
            SELECT TABLE_NAME FROM information_schema.TABLES 
            WHERE TABLE_SCHEMA = 'school_library' AND TABLE_TYPE = 'VIEW'
        """)
        views = verify_cursor.fetchall()
        
        # 检查存储过程
        verify_cursor.execute("""
            SELECT ROUTINE_NAME FROM information_schema.ROUTINES 
            WHERE ROUTINE_SCHEMA = 'school_library' AND ROUTINE_TYPE = 'PROCEDURE'
        """)
        procedures = verify_cursor.fetchall()
        
        # 检查函数
        verify_cursor.execute("""
            SELECT ROUTINE_NAME FROM information_schema.ROUTINES 
            WHERE ROUTINE_SCHEMA = 'school_library' AND ROUTINE_TYPE = 'FUNCTION'
        """)
        functions = verify_cursor.fetchall()
        
        # 检查触发器
        verify_cursor.execute("""
            SELECT TRIGGER_NAME FROM information_schema.TRIGGERS 
            WHERE TRIGGER_SCHEMA = 'school_library'
        """)
        triggers = verify_cursor.fetchall()
        
        print("\n数据库对象统计:")
        print(f"  • 表: {len(tables)} 张")
        print(f"  • 视图: {len(views)} 个")
        print(f"  • 存储过程: {len(procedures)} 个")
        print(f"  • 函数: {len(functions)} 个")
        print(f"  • 触发器: {len(triggers)} 个")
        
        # 显示表详情
        print(f"\n表详情:")
        total_records = 0
        for table in tables:
            table_name = table[0]
            verify_cursor.execute(f'SELECT COUNT(*) FROM `{table_name}`')
            count = verify_cursor.fetchone()[0]
            total_records += count
            print(f"   • {table_name:20} : {count:5} 条记录")
        
        print(f"\n✓ 总计: {total_records} 条测试数据")
        
        # 列出视图
        if views:
            print(f"\n视图列表:")
            for view in views:
                print(f"   • {view[0]}")
        
        # 列出存储过程
        if procedures:
            print(f"\n存储过程列表:")
            for proc in procedures:
                print(f"   • {proc[0]}")
        
        # 列出函数
        if functions:
            print(f"\n函数列表:")
            for func in functions:
                print(f"   • {func[0]}")
        
        # 列出触发器
        if triggers:
            print(f"\n触发器列表:")
            for trigger in triggers:
                print(f"   • {trigger[0]}")
        
        verify_cursor.close()
        verify_conn.close()
        
        print("\n" + "=" * 70)
        print("✓ 数据库初始化完成！系统已准备就绪")
        print("=" * 70)
        print("\n后续步骤:")
        print("  运行: python main.py")
        print()
        
        return True
        
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def download_ai_model():
    """下载 AI 模型"""
    print("\n" + "=" * 70)
    print("  AI 模型下载")
    print("=" * 70)
    
    try:
        import subprocess
        
        # 使用 subprocess 启动 download_model.py（避免 stdout 冲突）
        result = subprocess.run(
            [sys.executable, 'download_model.py'],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            capture_output=False  # 直接输出到控制台
        )
        
        return result.returncode == 0
        
    except FileNotFoundError:
        print("⚠️  无法找到 download_model.py 文件")
        print("   跳过模型下载，可稍后手动运行: python download_model.py")
        return True
    except Exception as e:
        print(f"⚠️  模型下载出错: {e}")
        print("   您可以稍后手动运行: python download_model.py")
        return True  # 不失败，因为模型可以后续下载

if __name__ == "__main__":
    # Step 1: 初始化数据库
    print("\n【第一步】初始化数据库...\n")
    db_success = init_database()
    
    if not db_success:
        print("\n❌ 数据库初始化失败！")
        sys.exit(1)
    
    # Step 2: 下载 AI 模型
    print("\n【第二步】准备 AI 模型...\n")
    model_success = download_ai_model()
    
    # 最终提示
    print("\n" + "=" * 70)
    if db_success and model_success:
        print("✅ 所有初始化完成！")
        print()
        print("后续步骤:")
        print("  运行: python main.py")
    else:
        print("⚠️  部分初始化未完成")
        if not model_success:
            print("  模型下载失败，可以稍后运行: python download_model.py")
    print("=" * 70)
    print()
    
    sys.exit(0 if db_success else 1)
