#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库备份恢复脚本
支持从全量备份或全量+差异备份恢复
"""

import os
import subprocess
import datetime
from pathlib import Path

# 配置
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "123456"
DB_NAME = "school_library"
BACKUP_DIR = "backup"
LOG_FILE = "backup/backup.log"

def log_message(message):
    """记录日志"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {message}"
    print(log_entry)
    
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_entry + "\n")

def list_full_backups():
    """列出所有全量备份"""
    full_dir = os.path.join(BACKUP_DIR, "full")
    backups = []
    
    if os.path.exists(full_dir):
        for filename in sorted(os.listdir(full_dir)):
            if filename.endswith(".sql"):
                backups.append(filename)
    
    return backups

def list_diff_backups():
    """列出所有差异备份"""
    diff_dir = os.path.join(BACKUP_DIR, "diff")
    backups = []
    
    if os.path.exists(diff_dir):
        for filename in sorted(os.listdir(diff_dir)):
            if filename.endswith(".sql"):
                backups.append(filename)
    
    return backups

def restore_from_backup(full_backup_file, diff_backup_file=None):
    """
    从备份文件恢复数据库
    
    Args:
        full_backup_file: 全量备份文件路径
        diff_backup_file: 差异备份文件路径（可选）
    """
    
    log_message("=" * 70)
    log_message("🔄 开始数据库恢复")
    log_message("=" * 70)
    
    try:
        # 恢复全量备份
        log_message(f"📥 恢复全量备份: {full_backup_file}")
        
        with open(full_backup_file, "r", encoding="utf-8") as f:
            cmd = [
                "mysql",
                "-h", DB_HOST,
                "-u", DB_USER,
                f"-p{DB_PASSWORD}",
                DB_NAME
            ]
            
            result = subprocess.run(cmd, stdin=f, stderr=subprocess.PIPE, text=True)
            
            if result.returncode != 0:
                log_message(f"❌ 恢复失败: {result.stderr}")
                return False
        
        log_message(f"✅ 全量备份恢复成功")
        
        # 如果提供了差异备份，也恢复
        if diff_backup_file and os.path.exists(diff_backup_file):
            log_message(f"📥 恢复差异备份: {diff_backup_file}")
            
            with open(diff_backup_file, "r", encoding="utf-8") as f:
                cmd = [
                    "mysql",
                    "-h", DB_HOST,
                    "-u", DB_USER,
                    f"-p{DB_PASSWORD}",
                    DB_NAME
                ]
                
                result = subprocess.run(cmd, stdin=f, stderr=subprocess.PIPE, text=True)
                
                if result.returncode != 0:
                    log_message(f"❌ 差异备份恢复失败: {result.stderr}")
                    return False
            
            log_message(f"✅ 差异备份恢复成功")
        
        log_message("✅ 数据库恢复完成")
        log_message("=" * 70)
        return True
        
    except FileNotFoundError:
        log_message("❌ 错误: mysql 未找到，请确保 MySQL 已安装")
        return False
    except Exception as e:
        log_message(f"❌ 恢复错误: {e}")
        return False

def interactive_restore():
    """交互式恢复"""
    
    print("\n╔═══════════════════════════════════════════════════════════════════════╗")
    print("║                       📚 数据库备份恢复工具                           ║")
    print("╚═══════════════════════════════════════════════════════════════════════╝\n")
    
    # 列出全量备份
    full_backups = list_full_backups()
    if not full_backups:
        print("❌ 未找到全量备份文件！")
        return False
    
    print("📋 可用的全量备份:\n")
    for idx, backup in enumerate(full_backups, 1):
        print(f"   {idx}. {backup}")
    
    # 选择全量备份
    while True:
        try:
            choice = int(input("\n🔍 选择要恢复的全量备份 (输入序号): "))
            if 1 <= choice <= len(full_backups):
                selected_full = full_backups[choice - 1]
                break
            else:
                print("❌ 无效选择，请重试")
        except ValueError:
            print("❌ 请输入数字")
    
    full_backup_path = os.path.join(BACKUP_DIR, "full", selected_full)
    
    # 列出差异备份
    diff_backups = list_diff_backups()
    selected_diff = None
    
    if diff_backups:
        print("\n📋 可用的差异备份:\n")
        print("   0. (不恢复差异备份)")
        for idx, backup in enumerate(diff_backups, 1):
            print(f"   {idx}. {backup}")
        
        while True:
            try:
                choice = int(input("\n🔍 选择差异备份 (输入序号，0表示跳过): "))
                if choice == 0:
                    break
                elif 1 <= choice <= len(diff_backups):
                    selected_diff = diff_backups[choice - 1]
                    break
                else:
                    print("❌ 无效选择，请重试")
            except ValueError:
                print("❌ 请输入数字")
    
    diff_backup_path = os.path.join(BACKUP_DIR, "diff", selected_diff) if selected_diff else None
    
    # 确认
    print("\n" + "=" * 70)
    print("📝 恢复配置:")
    print(f"   全量备份: {selected_full}")
    if selected_diff:
        print(f"   差异备份: {selected_diff}")
    else:
        print(f"   差异备份: (无)")
    print("=" * 70)
    
    confirm = input("\n⚠️  确认要恢复吗？这将覆盖所有现有数据 (yes/no): ").lower()
    
    if confirm == "yes":
        success = restore_from_backup(full_backup_path, diff_backup_path)
        if success:
            print("\n✅ 恢复成功！")
        else:
            print("\n❌ 恢复失败！")
        return success
    else:
        print("\n取消恢复")
        return False

if __name__ == '__main__':
    interactive_restore()
