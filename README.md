# 📚 学校图书借阅管理系统

**基于 Python + SQLite + AI 的完整图书馆借阅管理系统**

支持现代化图形界面、完整的备份恢复机制、AI 智能查询等功能。

---

## 🚀 快速开始（3 步启动）

```bash
pip install -r requirements.txt    # 1. 安装依赖
python init.py                     # 2. 初始化数据库
python main.py                     # 3. 启动系统
```

---

## 💾 数据备份（最重要！）

### 备份原理
```
每周日 23:00  →  全量备份 (FULL_BACKUP)    - 完整数据库快照
每天 22:00    →  差异备份 (DIFF_BACKUP)    - 仅新增/修改部分

恢复时 = 全量备份 + 对应差异备份
```

### 快速操作

**查看备份状态**:
```bash
python backup_manage.py
```

**立即备份**:
```bash
python backup_full.py     # 全量备份
python backup_diff.py     # 差异备份
```

**恢复数据**:
```bash
python backup_restore.py  # 按提示选择备份点恢复
```

**自动化配置** (仅需一次):
```powershell
# PowerShell (管理员) 运行
.\setup_backup_tasks.ps1
# 之后每周日23:00、每天22:00自动备份
```

### 备份文件位置
```
./backups/
  ├─ backup_full_20260413_162615.sql
  ├─ backup_diff_20260413_162621.sql
  └─ ...
```

### 时间点恢复示例
运行 `python backup_manage.py` 查看：
```
📦 全量: backup_full_20260413_162756.sql (2026-04-13 16:27)
📋 差异: backup_diff_20260413_162801.sql (2026-04-13 16:28)
```
要恢复到 16:27 状态：选择这两个文件，`python backup_restore.py` 完成。

**详细文档**:
- [DATABASE_BACKUP_STRATEGY.md](DATABASE_BACKUP_STRATEGY.md) - 完整技术文档
- [BACKUP_QUICK_START.md](BACKUP_QUICK_START.md) - 快速参考

---

## 🚀 快速开始（详细版）

### 前置条件

- **Python** 3.8+
- **SQLite3** (已内置在 Python 中)
- **Ollama** (可选，用于 AI 功能)

### 配置数据库

数据库已配置为 SQLite (自动），无需额外配置。

### 安装依赖

```bash
pip install -r requirements.txt
```

### 初始化系统

```bash
python init.py   # 初始化数据库
```

### 启动

```bash
python main.py
```

---

## 📂 项目结构

```
school_library_management/
├── README.md                    # 项目说明（本文件）
├── LICENSE                      # MIT 许可证
├── requirements.txt             # 依赖包列表
│
├── 🔧 备份系统
├── backup_full.py              # 全量备份脚本
├── backup_diff.py              # 差异备份脚本
├── backup_restore.py           # 数据恢复脚本
├── backup_manage.py            # 备份管理工具
├── setup_backup_tasks.ps1      # 自动化配置脚本
├── backups/                    # 备份文件存储目录
│
├── 核心程序
├── main.py                     # 主程序入口（现代化 GUI）
├── init.py                     # 数据库初始化脚本
│
├── 数据库模块
├── database.py                 # 数据库连接管理（SQLite）
├── db_ops.py                   # 数据库通用操作
├── create.sql                  # SQLite 创建脚本
│
├── 业务功能模块
├── books.py                    # 图书管理
├── readers.py                  # 读者管理
├── borrows.py                  # 借阅管理
├── fines.py                    # 罚款管理
├── queries.py                  # 多维度查询
├── generate_report.py          # 报告生成
│
├── AI 功能模块
├── ai_assistant.py             # AI 助手（可选）
├── ai_query_frame.py           # AI 查询界面（可选）
│
├── 工具模块
├── utils.py                    # UI 工具函数
│
├── 资源目录
├── images/                     # 项目资源文件
│
└── 其他
  └── __pycache__/             # Python 缓存
```

---

## ✨ 核心功能

### 📖 图书管理
- ✅ 新增、查询、修改、删除图书
- ✅ 图书分类体系管理
- ✅ 出版社信息管理
- ✅ 库存实时更新
- ✅ 删除历史记录恢复

### 👥 读者管理
- ✅ 读者卡信息管理
- ✅ 借阅证管理
- ✅ 统计信息（借书次数、超期次数等）
- ✅ 删除历史恢复

### 🔄 借阅流程
- ✅ 借书管理（库存自动扣减）
- ✅ 还书管理（库存自动恢复）
- ✅ 续借处理（自动延期）
- ✅ 超期追踪

### 💰 罚款管理
- ✅ 超期罚款自动计算
- ✅ 罚款记录查询
- ✅ 收款处理

### 🤖 AI 智能查询（可选）
- ✅ 自然语言查询转 SQL
- ✅ 查询结果实时显示
- ✅ 快速模板查询

---

## � 核心功能一览

| 功能 | 说明 |
|------|------|
| 📖 图书管理 | 新增、查询、修改、删除、库存管理 |
| 👥 读者管理 | 读者卡、借阅证、统计信息 |
| 🔄 借阅管理 | 借书、还书、续借、超期追踪 |
| 💰 罚款管理 | 超期罚款自动计算、收款处理 |
| 🤖 AI 智能查询 | 自然语言查询、快速查询 |
| 💾 数据备份 | 全量+差异备份、自动化、时间点恢复 |

---

## ⚙️ 可选配置

### AI 功能（Ollama）

系统支持本地 Ollama 进行 AI 推理。

**安装 Ollama**:
- 访问 [https://ollama.ai](https://ollama.ai)
- Windows/Mac/Linux 均有安装程序
- 安装后自动启动服务

**常用模型**:
```bash
ollama pull qwen:7b              # 中文模型（推荐）
```

**禁用 Ollama**:
不安装 Ollama 时，系统仍可正常使用数据库功能，仅 AI 查询失效。

---

## 📞 快速参考

| 任务 | 命令 |
|------|------|
| 查看备份 | `python backup_manage.py` |
| 立即备份 | `python backup_full.py` |
| 恢复数据 | `python backup_restore.py` |
| 启动系统 | `python main.py` |

---

## 📝 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

# 或手动下载对应版本
# https://github.com/ollama/ollama/releases
```

### 🚀 启动 Ollama

启动 Ollama 服务（新开一个终端）：

```bash
ollama serve
```

**Windows**: Ollama 通常在后台自动运行，可以在 Windows 任务栏找到

**验证连接**：在浏览器打开 `http://localhost:11434` 或运行：
```bash
curl http://localhost:11434/api/tags
```

### 📦 下载必需模型

最少需要 **2 个模型**：

#### 1️⃣ AI 推理模型（二选一）

**推荐：Qwen3:8B**（中文优化，8GB VRAM）
```bash
ollama pull qwen3:8b
```

**备选：Qwen3:32B**（更强能力，需要 24GB+ VRAM）
```bash
ollama pull qwen3:32b
```

**其他选项**：
```bash
ollama pull llama2        # 通用模型
ollama pull neural-chat   # 轻量级
```

### 💾 模型下载时间

| 模型 | 大小 | 下载时间 | 内存需求 |
|------|------|---------|---------|
| qwen3:8b | ~5GB | 5-15 分钟 | 8GB VRAM |



### ⚙️ 系统配置

#### Mac/Linux 调整内存

如果 Ollama 占用内存过高，可修改：

```bash
# macOS: ~/Library/Application\ Support/Ollama/ollama.env
# Linux: ~/.ollama/ollamarc

OLLAMA_NUM_PARALLEL=1
OLLAMA_MAX_LOADED_MODELS=1
```

#### Windows GPU 支持

- **NVIDIA GPU**：自动支持 CUDA
- **AMD GPU**：需要 ROCm（详见[官方文档](https://github.com/ollama/ollama/blob/main/docs/faq.md)）

### 🧪 验证安装

```bash
# 测试 AI 模型
ollama run qwen3:8b "你好"
```

---

## 🔍 Ollama 配置（在系统中的使用）

系统默认使用本地 Ollama 进行 AI 推理。

### 启动 Ollama

```bash
ollama serve
```

### 必需模型

- **Qwen3:8B** - AI 模型（可选其他 LLM）

### 拉取模型

```bash
# 拉取 Qwen3:8B
ollama pull qwen3:8b
```

---

## 📊 数据库设计

系统采用 **SQLite 规范化设计**（满足 3NF），包含 8 张核心表：

| 表名 | 说明 |
|------|------|
| `books` | 图书信息 |
| `readers` | 读者信息 |
| `borrow_records` | 借阅记录 |
| `fines` | 罚款记录 |
| `renew_records` | 续借记录 |
| `publishers` | 出版社 |
| `categories` | 图书分类 |
| `deleted_books` | 删除记录（审计） |

初始化脚本自动创建所有表和触发器。



## 🐛 故障排除

### 问题 1：数据库连接失败

**检查**：
- SQLite 数据库文件是否存在
- `database.py` 中的连接信息是否正确
- 数据库文件是否有写入权限

### 问题 2：Ollama 连接超时（可选）

**解决**：
```bash
ollama serve  # 启动 Ollama（可选，仅用于 AI 功能）
```

如未安装 Ollama，系统仍可正常使用数据库功能。

### 问题 3：程序启动出错

**解决**：
- 检查 Python 版本是否为 3.8+
- 运行 `pip install -r requirements.txt` 重新安装依赖
- 运行 `python init.py` 重新初始化数据库

### 问题 4：中文乱码

**对于 Windows**：确保采用 UTF-8 编码，或运行 Python 时指定：
```bash
chcp 65001  # 切换到 UTF-8
python main.py
```

---

## 📦 依赖清单

主要依赖包：

| 包名 | 用途 |
|------|------|
| `sqlite3` | SQLite 数据库连接（内置） |
| `requests` | HTTP 请求 |
| `python-docx` | 报告生成 |

详见 `requirements.txt`。

---

## 📝 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

---

## 🎓 项目简介

本系统是一个完整的高校图书馆管理解决方案，实现了：

- ✅ 规范化数据库设计
- ✅ 现代化图形用户界面
- ✅ 自动业务流程处理
- ✅ 完整的数据备份和恢复机制
- ✅ AI 驱动的智能查询（可选）

适用于学校、图书馆、档案馆等场景的图书资料管理。

---

## 🚀 下一步

- 查看 [DATABASE_BACKUP_STRATEGY.md](DATABASE_BACKUP_STRATEGY.md) 了解详细的备份策略
- 尝试在 **AI 智能查询** 界面输入自然语言查询
- 测试各类查询模板功能
- 根据需要扩展业务功能

**开始使用**：`python main.py` 🎉


### 📚 借阅管理
- ✅ 借书功能（自动检查库存，更新数据）
- ✅ 还书功能（自动计算超期天数和罚款）
- ✅ 续借功能（延长借阅期限）
- ✅ 借阅记录查询
- ✅ 删除历史记录

### 💰 罚款管理
- ✅ 自动超期罚款计算（每天1元）
- ✅ 罚款记录查询
- ✅ 收款（标记罚款已处理）
- ✅ 罚款金额统计

### 🔍 查询功能
- ✅ 图书查询（按书名、作者、索书号）
- ✅ 借阅查询（按读者、按图书）
- ✅ 读者历史查询（借阅统计、超期记录）
- ✅ 多条件组合查询

### ⚙️ 系统功能
- ✅ 删除保护机制（所有删除都有记录和恢复功能）
- ✅ 数据完整性约束（外键、CHECK约束等）
- ✅ 自动化业务处理（触发器自动更新库存）

---

## 🗄️ 数据库设计

### 数据库表结构（7张表）

#### 1. **publishers** - 出版社表
```sql
CREATE TABLE publishers (
    出版社号 INT PRIMARY KEY AUTO_INCREMENT,
    名称 VARCHAR(100) NOT NULL UNIQUE,
    地址 VARCHAR(255),
    联系电话 VARCHAR(20)
);
```
存储所有出版社的信息。

#### 2. **categories** - 图书类别表
```sql
CREATE TABLE categories (
    类别id INT PRIMARY KEY AUTO_INCREMENT,
    类别名称 VARCHAR(50) NOT NULL UNIQUE
);
```
定义图书的分类体系。

#### 3. **books** - 图书表
```sql
CREATE TABLE books (
    索书号 VARCHAR(20) PRIMARY KEY,
    书名 VARCHAR(200) NOT NULL,
    作者 VARCHAR(100) NOT NULL,
    出版社 INT NOT NULL,
    类别id INT NOT NULL,
    总数 INT NOT NULL CHECK (总数 > 0),
    在库数量 INT NOT NULL CHECK (在库数量 >= 0),
    FOREIGN KEY (出版社) REFERENCES publishers(出版社号),
    FOREIGN KEY (类别id) REFERENCES categories(类别id),
    CHECK (在库数量 <= 总数)
);
```
核心表，存储所有图书内容和库存信息。完整性约束：
- 总数必须 > 0
- 在库数量必须 >= 0
- 在库数量 <= 总数

#### 4. **readers** - 读者表
```sql
CREATE TABLE readers (
    读者卡号 VARCHAR(20) PRIMARY KEY,
    姓名 VARCHAR(50) NOT NULL,
    证件号 VARCHAR(18) NOT NULL UNIQUE,
    总借书次数 INT DEFAULT 0,
    当前借出数 INT DEFAULT 0,
    总超期次数 INT DEFAULT 0,
    上次借书时间 DATETIME
);
```
存储读者信息和统计数据，由触发器自动维护。

#### 5. **borrow_records** - 借阅记录表
```sql
CREATE TABLE borrow_records (
    借阅记录编号 INT PRIMARY KEY AUTO_INCREMENT,
    读者卡号 VARCHAR(20) NOT NULL,
    索书号 VARCHAR(20) NOT NULL,
    借阅日期 DATE NOT NULL,
    应还日期 DATE NOT NULL,
    归还日期 DATE,
    状态 ENUM('借出中', '已归还', '已逾期') DEFAULT '借出中',
    FOREIGN KEY (读者卡号) REFERENCES readers(读者卡号),
    FOREIGN KEY (索书号) REFERENCES books(索书号)
);
```
核心事务表，记录每一笔借阅活动。

#### 6. **fines** - 罚款记录表
```sql
CREATE TABLE fines (
    罚款记录号 INT PRIMARY KEY AUTO_INCREMENT,
    借阅记录编号 INT NOT NULL UNIQUE,
    罚款金额 DECIMAL(10,2) NOT NULL CHECK (罚款金额 >= 0),
    FOREIGN KEY (借阅记录编号) REFERENCES borrow_records(借阅记录编号)
);
```
记录超期罚款信息。由触发器自动生成。

#### 7. **renew_records** - 续借记录表
```sql
CREATE TABLE renew_records (
    续借记录号 INT PRIMARY KEY AUTO_INCREMENT,
    借阅记录编号 INT NOT NULL,
    续借次数 INT DEFAULT 1,
    原应还日期 DATE NOT NULL,
    新应还日期 DATE NOT NULL,
    续借时间 DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (借阅记录编号) REFERENCES borrow_records(借阅记录编号)
);
```
追踪每本书的续借历史。

#### 8. **delete_history** - 删除历史表
```sql
CREATE TABLE delete_history (
    删除记录号 INT PRIMARY KEY AUTO_INCREMENT,
    表名 VARCHAR(50) NOT NULL,
    记录ID VARCHAR(100) NOT NULL,
    原始数据 JSON NOT NULL,
    删除人 VARCHAR(50),
    删除时间 DATETIME DEFAULT CURRENT_TIMESTAMP,
    删除原因 VARCHAR(255),
    是否已恢复 BOOLEAN DEFAULT FALSE,
    恢复时间 DATETIME
);
```
维护所有删除操作的审计日志，支持数据恢复。

### 完整性约束（5种）

| 约束类型 | 说明 | 位置 |
|---------|------|------|
| **主键约束** | 表的唯一标识 | 所有表 |
| **外键约束** | 表间数据关联 | books、borrow_records、fines、renew_records |
| **UNIQUE约束** | 字段值唯一 | publishers(名称)、categories(类别名称)、readers(证件号)、fines(借阅记录编号) |
| **CHECK约束** | 字段值范围限制 | books(总数>0, 在库数量>=0, 在库数量<=总数) |
| **NOT NULL约束** | 非空字段 | 关键字段如书名、作者、姓名等 |

### ER图设计

已满足 **3NF规范化**，消除数据冗余和异常依赖。

---

## 🔧 数据库对象

### 触发器（5个）

#### 1. **after_borrow_insert** - 借书后自动更新
```sql
功能：借书时自动
  - 减少图书在库数量
  - 增加读者借书次数
  - 增加读者当前借出数
  - 更新读者上次借书时间
时机：INSERT borrow_records之后
```

#### 2. **after_return_update** - 还书后更新库存
```sql
功能：还书时自动
  - 增加图书在库数量
  - 减少读者当前借出数
  - 检查是否超期，更新超期次数
时机：UPDATE borrow_records之后
```

#### 3. **after_return_fine** - 还书后计算罚款
```sql
功能：如果超期自动
  - 计算超期天数
  - 生成罚款记录
时机：UPDATE borrow_records之后（超期时）
```

#### 4. **before_borrow_delete** - 删除借阅记录前恢复库存
```sql
功能：删除未归还记录时
  - 恢复图书在库数量
时机：DELETE borrow_records之前
```

#### 5. **after_borrow_delete** - 删除借阅记录后更新统计
```sql
功能：删除借阅记录后
  - 恢复读者当前借出数
  - 恢复读者超期次数
时机：DELETE borrow_records之后
```

### 视图（2个）

#### 1. **book_info_view** - 图书全息信息视图
```sql
SELECT 索书号, 书名, 作者, 出版社名称, 类别名称, 总数, 在库数量
```
用途：快速查看图书的完整信息，包括出版社和类别的中文名称。

#### 2. **borrow_info_view** - 借阅信息视图
```sql
SELECT 借阅记录、读者信息、图书信息、借阅状态、预计罚款
```
用途：全面展示借阅交易信息，包含自动计算的罚款金额。

### 存储过程（3个）

#### 1. **get_reader_borrow_history()** - 查询读者借阅历史
```sql
用途：查询指定读者的所有借阅记录
参数：IN reader_id VARCHAR(20)
返回：借阅历史、超期信息、罚款金额
```

#### 2. **borrow_book()** - 借书事务处理
```sql
用途：原子化处理借书操作
参数：IN p_reader_id, IN p_book_id
      OUT p_success, OUT p_message
处理：
  1. 检查图书库存
  2. 插入借阅记录
  3. 返回操作结果
```

#### 3. **return_book()** - 还书事务处理
```sql
用途：原子化处理还书操作
参数：IN p_borrow_id
      OUT p_success, OUT p_message, OUT p_fine
处理：
  1. 检查借阅记录有效性
  2. 更新借阅状态
  3. 计算罚款金额
  4. 返回结果
```

---

## 💡 系统架构

### UI架构

```
ModernLibrarySystem (主程序)
│
├── ModernNavigationBar (左侧导航栏)
│   ├── 📖 图书菜单
│   │   ├── BookManagementFrame (图书信息)
│   │   ├── CategoryManagementFrame (图书类别)
│   │   └── PublisherManagementFrame (出版社)
│   │
│   ├── 👥 读者菜单
│   │   └── ReaderManagementFrame (读者管理)
│   │
│   ├── 📚 借阅菜单
│   │   ├── BorrowManagementFrame (借书)
│   │   ├── ReturnManagementFrame (还书)
│   │   └── RenewManagementFrame (续借)
│   │
│   ├── 💰 罚款菜单
│   │   └── FineManagementFrame (罚款管理)
│   │
│   ├── 🔍 查询菜单
│   │   ├── BookQueryFrame (图书查询)
│   │   ├── BorrowQueryFrame (借阅查询)
│   │   └── ReaderHistoryFrame (读者历史)
│   │
│   └── ⚙️ 设置菜单
│       └── AboutFrame (关于系统)
│
└── 内容区域 (动态加载功能模块)
```

### 数据流

```
用户界面 (Tkinter GUI)
    ├─ 输入验证
    ├─ 用户操作
    │
    └──→ DatabaseOperations (业务逻辑层)
         ├─ 数据组织
         ├─ 调用存储过程/执行SQL
         │
         └──→ DatabaseConnection (数据库连接层)
              ├─ 连接管理
              ├─ 事务控制
              ├─ 错误处理
              │
              └──→ MySQL 数据库
                   ├─ 触发器自动处理
                   ├─ 视图动态生成
                   ├─ 约束检验
                   │
                   └──→ 数据持久化存储
```

---

## 🔐 数据安全与备份

### 备份策略

#### 1. 定期备份
```bash
# 完整数据库备份
mysqldump -u root -p school_library > backup_$(date +%Y%m%d).sql

# 恢复备份
mysql -u root -p school_library < backup_20240101.sql
```

#### 2. 删除历史表
每次删除操作都自动记录到 `delete_history` 表，支持随时恢复。

#### 3. 审计日志
- 记录删除时间、删除人、原始数据
- JSON格式存储原始记录，便于恢复

### 安全机制

#### 1. 参照完整性
所有外键关系都受保护，防止数据不一致。

#### 2. 检查约束
数据有效性在数据库层面验证，确保业务规则执行。

#### 3. 事务处理
关键操作（借书、还书）使用存储过程确保原子性。

---

## 📊 测试数据

系统初始化时自动插入测试数据：

- **出版社**: 6条
- **图书类别**: 6条  
- **图书**: 6条
- **读者**: 6条
- **借阅记录**: 6条
- **罚款记录**: 6条

可在 `create.sql` 中修改。

---

## 🎨 UI特点

### 现代化设计
- **深蓝主题** (#1e3a5f) - 专业、稳重
- **响应式布局** - 自适应窗口大小
- **可折叠菜单** - 节省屏幕空间
- **图标标签** - 增强视觉识别

### 交互特性
- **即时搜索** - 实时数据过滤
- **表格显示** - 清晰的数据组织
- **弹窗确认** - 防止误操作
- **错误提示** - 详细的操作反馈

### 色彩体系
| 颜色 | 代码 | 用途 |
|-----|------|------|
| 深蓝 | #1e3a5f | 主背景 |
| 亮蓝 | #7dd3fc | 高亮/选中 |
| 危险红 | #dc2626 | 删除/警告 |
| 成功绿 | #10b981 | 确认/成功 |

---

## 🧪 常见操作

### 查询一个读者的借阅历史
```python
from db_ops import DatabaseOperations

db = DatabaseOperations()
# 调用存储过程
result = db.execute_query(
    "CALL get_reader_borrow_history(%s)", 
    ('R2023001',)
)
```

### 借书
```python
db.borrow_book('R2023001', 'TP311.13/001')
```

### 还书（自动计算罚款）
```python
db.return_book(1)  # 借阅记录编号为1
```

### 查看未归还的图书
```python
result = db.execute_query("""
    SELECT r.读者卡号, r.姓名, b.书名, br.应还日期
    FROM borrow_records br
    JOIN readers r ON br.读者卡号 = r.读者卡号
    JOIN books b ON br.索书号 = b.索书号
    WHERE br.归还日期 IS NULL
    ORDER BY br.应还日期
""")
```

---

## 🐛 故障排查

| 问题 | 原因 | 解决方案 |
|------|------|--------|
| MySQL连接失败 | 服务未启动/凭证错误 | 检查MySQL状态，修改 `database.py` 配置 |
| 模块导入错误 | 依赖未安装 | 运行 `pip install -r requirements.txt` |
| 初始化失败 | 权限不足/数据库不存在 | 检查MySQL用户权限，手动创建数据库 |
| 图形界面无显示 | tkinter未安装 | Windows通常内置；Linux: `sudo apt-get install python3-tk` |
| 数据不持久化 | 自动提交未启用 | 已在 `database.py` 中启用 autocommit |

---

## 📝 使用示例

### Python调用示例

```python
from db_ops import DatabaseOperations

# 初始化数据库操作
db = DatabaseOperations()

# 添加图书
db.add_book({
    '索书号': 'CS001',
    '书名': 'Python高级编程',
    '作者': '某某',
    '出版社': 1,
    '类别id': 1,
    '总数': 10,
    '在库数量': 10
})

# 查询所有图书
books = db.get_all_books()

# 添加读者
db.add_reader({
    '读者卡号': 'R2024001',
    '姓名': '张三',
    '证件号': '110101199001011234'
})

# 借书
db.borrow_book('R2024001', 'CS001')

# 查询读者借阅历史
db.execute_query("CALL get_reader_borrow_history(%s)", ('R2024001',))
```

---

## 👥 开发者信息

**作者**: 宁文博, 邱壑羽

**最后更新**: 2026-04-13

**版本**: 2.0 (Modern UI)

---

## 📜 许可证

See LICENSE file

---

## 📞 联系与反馈

如有问题或建议，欢迎提issue或联系开发者。

---

**祝使用愉快！** 📚✨
