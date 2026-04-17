#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 助手核心模块 - 调用本地 Ollama qwen3:8b 模型进行自然语言转SQL
"""

import os
import sys
import json
import re
import requests
import time
from db_ops import DatabaseOperations

# 在 Windows 上处理 UTF-8 输出（安全处理）
if sys.platform == 'win32':
    import io
    try:
        # 只在 stdout 还没有被包装时进行包装
        if not isinstance(sys.stdout, io.TextIOWrapper) or sys.stdout.encoding.lower() != 'utf-8':
            if hasattr(sys.stdout, 'buffer') and sys.stdout.buffer and not sys.stdout.buffer.closed:
                sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    except (AttributeError, ValueError, TypeError):
        # 如果出现任何问题，就跳过这个步骤
        pass

class OllamaQwenChat:
    """本地 Ollama Qwen3:8B 模型集成"""
    
    def __init__(self, model_name="qwen3:8b", ollama_url="http://localhost:11434"):
        """
        初始化 Ollama 客户端
        
        Args:
            model_name: Ollama 中的模型名称，默认 qwen3:8b
            ollama_url: Ollama 服务地址，默认本地 11434 端口
        """
        self.model_name = model_name
        self.ollama_url = ollama_url
        self.api_endpoint = f"{ollama_url}/api/generate"
        self.model_loaded = False
        
    def check_connection(self):
        """检查 Ollama 服务连接"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m['name'].split(':')[0] for m in models]
                
                if 'qwen3' in model_names or self.model_name in [m['name'] for m in models]:
                    print(f"✅ Ollama 连接成功")
                    print(f"   可用模型: {', '.join([m['name'] for m in models])}")
                    self.model_loaded = True
                    return True
                else:
                    print(f"⚠️  Ollama 中未找到 {self.model_name} 模型")
                    print(f"   可用模型: {', '.join([m['name'] for m in models])}")
                    return False
            return False
        except requests.exceptions.ConnectionError:
            print(f"❌ 无法连接到 Ollama 服务: {self.ollama_url}")
            print("   请确保 Ollama 已启动: ollama serve")
            return False
        except Exception as e:
            print(f"❌ 检查 Ollama 连接失败: {e}")
            return False
    
    def chat(self, user_text, max_new_tokens=512, temperature=0.3):
        """
        通过 Ollama API 调用模型
        
        Args:
            user_text: 提示词文本
            max_new_tokens: 最大生成 token 数
            temperature: 温度参数（0-1，越小越确定）
        
        Returns:
            (response_text, error_message)
        """
        if not self.model_loaded:
            return None, f"❌ 模型未加载，请先调用 check_connection()"
        
        try:
            payload = {
                "model": self.model_name,
                "prompt": user_text,
                "stream": False,
                "temperature": temperature,
                "num_predict": max_new_tokens,
            }
            
            print(f"🔄 向 Ollama 发送请求...")
            response = requests.post(
                self.api_endpoint,
                json=payload,
                timeout=120  # 允许较长的超时时间
            )
            
            if response.status_code != 200:
                return None, f"❌ Ollama API 返回错误: {response.status_code}"
            
            result = response.json()
            generated_text = result.get('response', '').strip()
            
            if not generated_text:
                return None, "❌ 模型返回空结果"
            
            return generated_text, None
            
        except requests.exceptions.Timeout:
            return None, "⏱️  请求超时（模型生成耗时过长）"
        except requests.exceptions.ConnectionError:
            return None, f"❌ 无法连接到 Ollama: {self.ollama_url}"
        except Exception as e:
            return None, f"❌ 调用失败: {e}"


class AIDatabaseAssistant:
    """AI 数据库查询助手 - 使用 Ollama Qwen3:8B"""
    
    def __init__(self, ollama_url="http://localhost:11434"):
        self.db = DatabaseOperations()
        self.chat = OllamaQwenChat(model_name="qwen3:8b", ollama_url=ollama_url)
        self.schema_prompt = self._build_schema_prompt()
        self.system_prompt = self._build_system_prompt()
        
    def _build_schema_prompt(self):
        """构建数据库模式提示"""
        schema = """
# 图书管理系统 - 数据库表结构

## 核心表定义

### books 表（图书表）
| 列名 | 说明 | 类型 |
|------|------|------|
| 索书号 | 书的唯一编号 | VARCHAR, PRIMARY KEY |
| 书名 | 图书名称 | VARCHAR |
| 作者 | 作者名 | VARCHAR |
| 出版社 | 出版社编号，外键指向publishers表 | INT |
| 类别id | 类别编号，外键指向categories表 | INT |
| 总数 | 图书总数量 | INT |
| 在库数量 | 当前库存数量 | INT |

### readers 表（读者表）
| 列名 | 说明 | 类型 |
|------|------|------|
| 读者卡号 | 读者的卡号 | VARCHAR, PRIMARY KEY |
| 姓名 | 读者名称 | VARCHAR |
| 证件号 | 身份证号 | VARCHAR |
| 总借书次数 | 总共借过多少次书 | INT |
| 当前借出数 | 目前借出的书的数量 | INT |
| 总超期次数 | 超期的次数 | INT |
| 上次借书时间 | 最后一次的借书时间 | DATETIME |

### borrow_records 表（借阅记录表）
| 列名 | 说明 | 类型 |
|------|------|------|
| 借阅记录编号 | 唯一编号 | INT, PRIMARY KEY, AUTO_INCREMENT |
| 读者卡号 | 外键，指向readers表 | VARCHAR |
| 索书号 | 外键，指向books表 | VARCHAR |
| 借阅日期 | 借书的日期 | DATE |
| 应还日期 | 预期的还书日期 | DATE |
| 归还日期 | 实际还书日期（null表示未还） | DATE |
| 状态 | 借出中 / 已归还 / 已逾期 | VARCHAR |

### fines 表（罚款记录表）
| 列名 | 说明 | 类型 |
|------|------|------|
| 罚款记录号 | 唯一编号 | INT, PRIMARY KEY, AUTO_INCREMENT |
| 借阅记录编号 | 外键，指向borrow_records表 | INT |
| 罚款金额 | 罚款金额，单位元 | DECIMAL |

### publishers 表（出版社表）
| 列名 | 说明 | 类型 |
|------|------|------|
| 出版社号 | 唯一编号 | INT, PRIMARY KEY, AUTO_INCREMENT |
| 名称 | 出版社名称 | VARCHAR |
| 地址 | 地址 | VARCHAR |
| 联系电话 | 电话 | VARCHAR |

### categories 表（类别表）
| 列名 | 说明 | 类型 |
|------|------|------|
| 类别id | 唯一编号 | INT, PRIMARY KEY, AUTO_INCREMENT |
| 类别名称 | 类别名称 | VARCHAR |

### renew_records 表（续借记录表）
| 列名 | 说明 | 类型 |
|------|------|------|
| 续借记录号 | 唯一编号 | INT, PRIMARY KEY, AUTO_INCREMENT |
| 借阅记录编号 | 外键，指向borrow_records表 | INT |
| 续借次数 | 续借次数 | INT |
| 原应还日期 | 原始应还日期 | DATE |
| 新应还日期 | 新的应还日期 | DATE |
| 续借时间 | 续借的时间 | DATETIME |

## 关键业务规则
- 借出中：status = '借出中' AND 归还日期 IS NULL
- 已逾期：status = '已逾期' AND 应还日期 < 当前日期 AND 归还日期 IS NULL
- 已归还：status = '已归还' AND 归还日期 IS NOT NULL
"""
        return schema
    
    def _build_system_prompt(self):
        """构建系统提示词 - 专为 Qwen 3:8B 优化"""
        return """你是一个专业的图书管理系统数据库查询专家。

# 核心任务
根据用户的自然语言查询需求，立刻转换为 MySQL SELECT 语句。

# 输出格式要求
**必须严格按照以下格式输出：**
```sql
SELECT ... FROM ...
```

只需输出SQL语句，不要任何解释或额外文本。

# 关键技术规范
1. ✓ 仅生成 SELECT 查询语句（不进行修改/删除操作）
2. ✓ 中文列名必须用反引号包裹，例如：`书名`、`索书号`
3. ✓ 表名不需要反引号
4. ✓ 使用 LEFT JOIN 进行表连接，避免遗漏数据
5. ✓ 日期格式统一为 YYYY-MM-DD
6. ✓ 状态判断值严格为：'借出中'、'已归还'、'已逾期'
7. ✓ 模糊查询使用 LIKE '%keyword%'
8. ✓ 在库数量判断：> 0 表示有货
9. ✓ 多表JOIN时使用表别名简化：br、b、r 等

# 表关系快速查询表
→ books: 索书号, 书名, 作者, 出版社, 类别id, 总数, 在库数量
→ readers: 读者卡号, 姓名, 证件号, 总借书次数, 当前借出数, 总超期次数, 上次借书时间
→ borrow_records: 借阅记录编号, 读者卡号, 索书号, 借阅日期, 应还日期, 归还日期, 状态
→ fines: 罚款记录号, 借阅记录编号, 罚款金额
→ publishers: 出版社号, 名称, 地址, 联系电话
→ categories: 类别id, 类别名称

# 常见查询模式示例

【示例1】用户："查询所有可借的图书"
```sql
SELECT `索书号`, `书名`, `作者`, `在库数量` FROM books WHERE `在库数量` > 0
```

【示例2】用户："查询王明借出的书"
```sql
SELECT br.`借阅记录编号`, b.`书名`, br.`借阅日期`, br.`应还日期` FROM borrow_records br LEFT JOIN books b ON br.`索书号` = b.`索书号` LEFT JOIN readers r ON br.`读者卡号` = r.`读者卡号` WHERE r.`姓名` = '王明' AND br.`状态` = '借出中'
```

【示例3】用户："查询超期的借阅记录"
```sql
SELECT br.`借阅记录编号`, r.`姓名`, b.`书名`, br.`应还日期` FROM borrow_records br LEFT JOIN readers r ON br.`读者卡号` = r.`读者卡号` LEFT JOIN books b ON br.`索书号` = b.`索书号` WHERE br.`状态` = '已逾期'
```

【示例4】用户："查询有罚款的借阅记录"
```sql
SELECT bf.`罚款记录号`, bf.`罚款金额`, r.`姓名`, b.`书名` FROM fines bf LEFT JOIN borrow_records br ON bf.`借阅记录编号` = br.`借阅记录编号` LEFT JOIN readers r ON br.`读者卡号` = r.`读者卡号` LEFT JOIN books b ON br.`索书号` = b.`索书号`
```

【示例5】用户："查询科幻类的所有图书"
```sql
SELECT `索书号`, `书名`, `在库数量` FROM books LEFT JOIN categories ON books.`类别id` = categories.`类别id` WHERE categories.`类别名称` = '科幻'
```

# 反复检查清单
✓ SQL 语句是否从 SELECT 开始？
✓ 中文列名是否都有反引号？
✓ JOIN 逻辑和外键关系是否正确？
✓ 是否已去掉任何解释文本？

现在你已准备好处理用户的查询。准备接收用户的自然语言需求。"""
    
    def natural_lang_to_sql(self, user_query):
        """
        将自然语言转换为 SQL
        
        Args:
            user_query: 用户的自然语言查询
            
        Returns:
            (sql_statement, error_message)
        """
        try:
            # 检查 Ollama 连接
            if not self.chat.model_loaded:
                if not self.chat.check_connection():
                    return None, "❌ Ollama 服务未就绪"
            
            # 构建提示词
            full_prompt = f"{self.system_prompt}"
            full_prompt += f"\n用户查询: {user_query}\n\n立即输出 SQL 语句（以```sql开始，以```结束）："
            
            print(f"📝 用户输入: {user_query}")
            print(f"🔄 正在向 Ollama 发送请求...")
            
            # 调用 Ollama API
            response, error = self.chat.chat(
                full_prompt,
                max_new_tokens=256,
                temperature=0.2  # 低温度确保确定性输出
            )
            
            if error:
                return None, error
            
            print(f"📤 Ollama 返回响应")
            
            # 提取 SQL 语句
            sql = self._extract_sql(response)
            
            if not sql:
                print(f"⚠️  响应内容: {response[:200]}")
                if response and response.strip().upper().startswith('SELECT'):
                    sql = response.strip()
                else:
                    return None, f"⚠️  无法从响应中提取有效的 SQL 语句"
            
            print(f"✅ 提取的 SQL: {sql[:100]}...")
            return sql, None
            
        except Exception as e:
            return None, f"❌ 转换失败: {e}"
    
    def _extract_sql(self, text):
        """从文本中提取 SQL 语句"""
        if not text:
            return None
        
        text = text.strip()
        
        # 方案1：查找 ```sql ... ``` 块
        match = re.search(r'```sql\s*(.*?)\s*```', text, re.DOTALL | re.IGNORECASE)
        if match:
            sql = match.group(1).strip()
            if sql and sql.upper().startswith('SELECT'):
                return sql
        
        # 方案2：查找 ``` ... ``` 块（不一定有sql标记）
        match = re.search(r'```\s*(SELECT.*?)\s*```', text, re.DOTALL | re.IGNORECASE)
        if match:
            sql = match.group(1).strip()
            if sql:
                return sql
        
        # 方案3：直接查找 SELECT 语句到结尾或分号
        match = re.search(r'(SELECT\s+.*?)(?:;|$)', text, re.IGNORECASE | re.DOTALL)
        if match:
            sql = match.group(1).strip().rstrip(';')
            if sql:
                return sql
        
        return None
    
    def execute_query(self, sql_query):
        """
        执行 SQL 查询
        
        Args:
            sql_query: SQL 查询语句
            
        Returns:
            (result_rows, error_message)
        """
        try:
            # 验证是否为 SELECT 查询
            if not sql_query.strip().upper().startswith('SELECT'):
                return None, "❌ 只支持 SELECT 查询"
            
            print(f"⚙️  执行 SQL: {sql_query[:100]}...")
            
            # 执行查询
            result = self.db.db.execute_query(sql_query)
            
            if result is None:
                return None, "❌ 查询执行失败"
            
            if not result:
                print(f"⚠️  查询返回 0 条结果")
                return [], "⚠️  查询结果为空"
            
            print(f"✅ 查询成功，返回 {len(result)} 条结果")
            return result, None
            
        except Exception as e:
            return None, f"❌ 执行失败: {e}"
    
    def query(self, user_query):
        """
        完整的查询流程：自然语言 → SQL 生成 → 执行 → 返回结果
        
        Args:
            user_query: 用户的自然语言查询
            
        Returns:
            (result_rows, sql_statement, error_message)
        """
        print(f"\n{'='*60}")
        print(f"🔍 处理查询: {user_query}")
        print(f"{'='*60}")
        
        # Step 1: 转换自然语言为 SQL
        sql, error = self.natural_lang_to_sql(user_query)
        if error:
            return None, None, error
        
        # Step 2: 执行 SQL
        result, error = self.execute_query(sql)
        if error:
            return None, sql, error
        
        return result, sql, None


# 全局 AI 助手实例
_ai_assistant = None

def get_ai_assistant(ollama_url="http://localhost:11434"):
    """
    获取全局 AI 助手实例
    
    Args:
        ollama_url: Ollama 服务地址
        
    Returns:
        AIDatabaseAssistant 实例
    """
    global _ai_assistant
    if _ai_assistant is None:
        _ai_assistant = AIDatabaseAssistant(ollama_url=ollama_url)
    return _ai_assistant

def init_ai_assistant(ollama_url="http://localhost:11434"):
    """
    初始化 AI 助手 - 检查 Ollama 连接
    
    Args:
        ollama_url: Ollama 服务地址
        
    Returns:
        True 如果初始化成功，False 否则
    """
    try:
        print("🚀 初始化 AI 助手...")
        assistant = get_ai_assistant(ollama_url)
        
        if not assistant.chat.check_connection():
            print("❌ 无法连接到 Ollama 服务")
            return False
        
        print("✅ AI 助手初始化完成")
        return True
    except Exception as e:
        print(f"❌ 初始化 AI 助手失败: {e}")
        return False

# 测试函数
if __name__ == "__main__":
    print("🧪 测试 AI 助手...")
    
    if not init_ai_assistant():
        print("❌ 初始化失败")
        sys.exit(1)
    
    assistant = get_ai_assistant()
    
    # 测试查询
    test_queries = [
        "查询所有在库的图书",
        "王明借出的书",
        "查询超期的借阅记录"
    ]
    
    for query in test_queries:
        result, sql, error = assistant.query(query)
        if error:
            print(f"❌ {error}")
        else:
            print(f"✅ 结果: {len(result)} 条记录")
