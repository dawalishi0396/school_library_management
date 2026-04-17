#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全量数据库备份脚本
每周执行一次（建议周日晚23:00）
"""

import os
import subprocess
import datetime
import json

# 配置
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "123456"
DB_NAME = "school_library"
BACKUP_DIR = "backup/full"
LOG_FILE = "backup/backup.log"

def ensure_backup_dir():
    """确保备份目录存在"""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    os.makedirs("backup", exist_ok=True)

def log_message(message):
    """记录日志"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {message}"
    print(log_entry)
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_entry + "\n")

def backup_database():
    """执行全量数据库备份"""
    ensure_backup_dir()
    
    # 生成备份文件名（标注为全量备份）
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(BACKUP_DIR, f"backup_full_{timestamp}.sql")
    
    log_message("=" * 70)
    log_message("📅 开始全量数据库备份")
    log_message("=" * 70)
    log_message(f"备份文件: {backup_file}")
    
    try:
        # 构建 mysqldump 命令
        cmd = [
            "mysqldump",
            "-h", DB_HOST,
            "-u", DB_USER,
            f"-p{DB_PASSWORD}",
            "--single-transaction",  # 一致性备份
            "--lock-tables=false",    # 不锁表
            DB_NAME
        ]
        
        # 执行备份
        with open(backup_file, "w", encoding="utf-8") as f:
            result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
        
        if result.returncode != 0:
            log_message(f"❌ 备份失败: {result.stderr}")
            return False
        
        # 获取文件大小
        file_size = os.path.getsize(backup_file)
        size_mb = file_size / (1024 * 1024)
        
        log_message(f"✅ 全量备份成功")
        log_message(f"文件大小: {size_mb:.2f} MB")
        log_message(f"备份时间: {datetime.datetime.now()}")
        log_message("")
        
        return True
        
    except FileNotFoundError:
        log_message("❌ 错误: mysqldump 未找到，请确保 MySQL 已安装")
        return False
    except Exception as e:
        log_message(f"❌ 备份错误: {e}")
        return False

def cleanup_old_backups(keep_days=28):
    """清理超过指定天数的备份"""
    log_message(f"🧹 清理 {keep_days} 天前的备份...")
    
    cutoff_time = datetime.datetime.now() - datetime.timedelta(days=keep_days)
    deleted_count = 0
    
    for filename in os.listdir(BACKUP_DIR):
        file_path = os.path.join(BACKUP_DIR, filename)
        
        if os.path.isfile(file_path):
            file_time = datetime.datetime.fromtimestamp(os.path.getmtime(file_path))
            
            if file_time < cutoff_time:
                try:
                    os.remove(file_path)
                    log_message(f"   ✓ 已删除: {filename}")
                    deleted_count += 1
                except Exception as e:
                    log_message(f"   ✗ 删除失败: {filename} - {e}")
    
    if deleted_count > 0:
        log_message(f"✅ 已删除 {deleted_count} 个过期备份\n")
    else:
        log_message(f"ℹ️  没有需要删除的备份\n")

def list_backups():
    """列出所有备份"""
    ensure_backup_dir()
    
    backups = []
    for filename in sorted(os.listdir(BACKUP_DIR)):
        file_path = os.path.join(BACKUP_DIR, filename)
        
        if os.path.isfile(file_path):
            file_size = os.path.getsize(file_path)
            file_time = datetime.datetime.fromtimestamp(os.path.getmtime(file_path))
            
            backups.append({
                "filename": filename,
                "size_mb": file_size / (1024 * 1024),
                "time": file_time.strftime("%Y-%m-%d %H:%M:%S")
            })
    
    return backups

if __name__ == '__main__':
    success = backup_database()
    cleanup_old_backups(keep_days=28)  # 保留4周
    
    # 显示备份列表
    backups = list_backups()
    if backups:
        log_message("📋 全量备份列表:")
        log_message("-" * 70)
        for backup in backups[-5:]:  # 显示最后5个
            log_message(f"  • {backup['filename']}")
            log_message(f"    大小: {backup['size_mb']:.2f} MB | 时间: {backup['time']}")
    
    log_message("=" * 70)
