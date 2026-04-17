# 📚 学校图书借阅管理系统

一个基于 **Python + MySQL + Ollama AI** 的完整图书馆借阅管理系统，提供现代化GUI界面和智能查询功能。

---

## 🚀 快速开始

### 前置条件
- **Python** 3.8+
- **MySQL** 服务启动
- **Ollama**（可选，用于AI查询功能）

### 安装与启动（3步）

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 初始化数据库
python init.py

# 3. 启动系统
python main.py
```

---

## ✨ 核心功能

### 📖 图书管理
- ✅ 新增/编辑/删除图书记录
- ✅ 图书分类体系管理
- ✅ 出版社信息管理
- ✅ 库存实时更新

### 👥 读者管理
- ✅ 读者档案登记与编辑
- ✅ 借阅证权限管理
- ✅ 读者统计信息（借书次数、超期次数）
- ✅ 删除历史恢复

### 📚 借阅管理
- ✅ 借书登记（自动检查库存）
- ✅ 还书处理（自动计算超期和罚款）
- ✅ 续借申请
- ✅ 借阅流水记录

### 💰 罚款管理
- ✅ 自动超期罚款计算（每天1元）
- ✅ 罚款记录查询
- ✅ 收款处理

### 🔍 查询统计
- ✅ 图书查询（按书名/作者/ISBN）
- ✅ 借阅查询（按读者/按图书）
- ✅ 读者历史查询
- ✅ 多条件组合查询

### 🤖 AI智能查询
- ✅ 自然语言输入→自动生成SQL
- ✅ 快速查询模板（7个预设）
- ✅ 查询历史保存
- ✅ 基于Ollama Qwen3:8B模型

### 💾 数据备份
- ✅ 周度全量备份（Sunday 23:00）
- ✅ 日度差异备份（Daily 22:00）
- ✅ 时间点恢复
- ✅ 自动化配置

---

## 💾 数据备份使用

### 查看备份状态
```bash
python backup_manage.py
```

### 立即执行备份
```bash
python backup_full.py     # 全量备份
python backup_diff.py     # 差异备份
```

### 恢复数据
```bash
python backup_restore.py  # 按提示选择时间点恢复
```

### 自动化配置（仅需一次）
```powershell
# Windows PowerShell (管理员运行)
.\setup_backup_tasks.ps1

# 之后自动在每周日23:00、每天22:00执行备份
```

---

## 📂 项目结构

```
school_library_management/
├── README.md                    # 项目说明
├── LICENSE                      # MIT许可证
├── requirements.txt             # 依赖包列表
├── .gitignore                   # Git配置
│
├── 🔧 核心程序
├── main.py                      # 主程序入口（Tkinter GUI）
├── init.py                      # 数据库初始化
│
├── 🗄️ 数据库模块
├── database.py                  # 数据库连接管理
├── db_ops.py                    # 数据库操作
├── create.sql                   # 数据库初始化脚本
│
├── 📚 业务功能模块
├── books.py                     # 图书管理模块
├── readers.py                   # 读者管理模块
├── borrows.py                   # 借阅管理模块
├── fines.py                     # 罚款管理模块
├── queries.py                   # 查询统计模块
├── utils.py                     # 工具函数
│
├── 🤖 AI模块
├── ai_assistant.py              # AI助手（Ollama NL2SQL）
├── ai_query_frame.py            # AI查询界面
│
├── 💾 备份系统
├── backup_full.py               # 全量备份脚本
├── backup_diff.py               # 差异备份脚本
├── backup_restore.py            # 数据恢复脚本
├── backup_manage.py             # 备份管理工具
├── setup_backup_tasks.ps1       # 自动化配置脚本
├── backup/                      # 备份文件存储目录
│
└── 📦 其他
  ├── images/                   # 项目资源文件
  └── __pycache__/             # Python缓存（Git忽略）
```

---

## 🗄️ 数据库设计

### 核心表（7张）

| 表名 | 说明 |
|------|------|
| `publishers` | 出版社信息 |
| `categories` | 图书分类 |
| `books` | 图书信息 |
| `readers` | 读者信息 |
| `borrow_records` | 借阅记录 |
| `fines` | 罚款记录 |
| `renew_records` | 续借记录 |

### 数据库对象（13个）

| 类型 | 数量 | 功能 |
|------|------|------|
| **触发器** | 5个 | 自动维护库存、统计、罚款 |
| **存储过程** | 4个 | 借还审批、罚款计算 |
| **视图** | 2个 | 复杂查询优化 |
| **函数** | 2个 | 逻辑计算 |

---

## ⚙️ 可选配置

### AI功能（Ollama）

系统支持本地Ollama进行自然语言转SQL查询。

#### 安装Ollama
- 访问 [https://ollama.ai](https://ollama.ai)
- 下载并安装（Windows/Mac/Linux均支持）

#### 拉取模型
```bash
# AI推理模型（推荐Qwen3:8B）
ollama pull qwen3:8b

# 或其他模型
ollama pull qwen:7b
ollama pull llama2
```

#### 启动服务
```bash
ollama serve
```
服务默认运行在 `http://localhost:11434`

#### 验证连接
```bash
curl http://localhost:11434/api/tags
```

**注意**：不安装Ollama时，系统仍可正常使用数据库功能，仅AI查询功能失效。

---

## 📊 技术栈

| 层次 | 技术 |
|------|------|
| **前端** | Python Tkinter (深蓝主题) |
| **业务逻辑** | Python 3.8+ |
| **数据库** | MySQL 8.0+ |
| **AI模块** | Ollama + Qwen3:8B |
| **备份** | mysqldump + 差异备份 |

---

## 🐛 故障排查

| 问题 | 解决方案 |
|------|--------|
| MySQL连接失败 | 确保MySQL服务启动，检查 `database.py` 中的连接配置 |
| 数据库初始化失败 | 检查MySQL用户权限，确保数据库 `school_library` 存在 |
| Ollama连接超时 | 运行 `ollama serve` 启动服务 |
| 中文乱码（Windows） | 运行 `chcp 65001` 切换到UTF-8编码 |
| 模块导入错误 | 运行 `pip install -r requirements.txt` 安装依赖 |

---

## 📖 使用示例

### Python调用示例

```python
from db_ops import DatabaseOperations

# 初始化
db = DatabaseOperations()

# 添加图书
db.add_book({
    '索书号': 'TP311.13/001',
    '书名': 'Python高级编程',
    '作者': '李明',
    '出版社': 1,
    '类别id': 1,
    '总数': 10,
    '在库数量': 10
})

# 添加读者
db.add_reader({
    '读者卡号': 'R2024001',
    '姓名': '张三',
    '证件号': '110101199001011234'
})

# 借书
db.borrow_book('R2024001', 'TP311.13/001')

# 查询借阅历史
db.execute_query(
    "CALL get_reader_borrow_history(%s)", 
    ('R2024001',)
)
```

---

## 🎨 UI特点

- **深蓝主题** - 专业、稳重的设计
- **可折叠菜单** - 节省屏幕空间
- **即时搜索** - 实时数据过滤
- **表格显示** - 清晰的数据组织
- **弹窗确认** - 防止误操作
- **详细提示** - 友好的错误反馈

---

## 📝 许可证

本项目采用 **MIT** 许可证。详见 [LICENSE](LICENSE) 文件。

---

## 🎓 项目特色

✅ **规范化设计** - 满足3NF的MySQL数据库设计  
✅ **智能自动化** - 触发器自动维护业务逻辑  
✅ **AI驱动查询** - 自然语言转SQL查询  
✅ **数据安全** - 自动备份+恢复机制  
✅ **完整删除保护** - 所有删除操作都可恢复  
✅ **现代化UI** - Tkinter深蓝主题界面  

---

## 🚀 快速操作

| 任务 | 命令 |
|------|------|
| 启动系统 | `python main.py` |
| 初始化数据库 | `python init.py` |
| 查看备份 | `python backup_manage.py` |
| 立即备份 | `python backup_full.py` |
| 恢复数据 | `python backup_restore.py` |

---

**祝使用愉快！** 📚✨
