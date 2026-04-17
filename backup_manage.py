#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
备份管理和验证工具
支持查看备份状态、验证备份完整性等
"""

import os
import datetime
import subprocess

BACKUP_DIR = "backup"

def get_backup_stats():
    """获取备份统计信息"""
    
    stats = {
        "full": {"count": 0, "size": 0, "files": []},
        "diff": {"count": 0, "size": 0, "files": []}
    }
    
    # 统计全量备份
    full_dir = os.path.join(BACKUP_DIR, "full")
    if os.path.exists(full_dir):
        for filename in sorted(os.listdir(full_dir)):
            file_path = os.path.join(full_dir, filename)
            if os.path.isfile(file_path):
                size = os.path.getsize(file_path)
                mtime = datetime.datetime.fromtimestamp(os.path.getmtime(file_path))
                stats["full"]["count"] += 1
                stats["full"]["size"] += size
                stats["full"]["files"].append({
                    "name": filename,
                    "size": size,
                    "time": mtime.strftime("%Y-%m-%d %H:%M:%S")
                })
    
    # 统计差异备份
    diff_dir = os.path.join(BACKUP_DIR, "diff")
    if os.path.exists(diff_dir):
        for filename in sorted(os.listdir(diff_dir)):
            file_path = os.path.join(diff_dir, filename)
            if os.path.isfile(file_path):
                size = os.path.getsize(file_path)
                mtime = datetime.datetime.fromtimestamp(os.path.getmtime(file_path))
                stats["diff"]["count"] += 1
                stats["diff"]["size"] += size
                stats["diff"]["files"].append({
                    "name": filename,
                    "size": size,
                    "time": mtime.strftime("%Y-%m-%d %H:%M:%S")
                })
    
    return stats

def display_backup_status():
    """显示备份状态"""
    
    print("\n╔═══════════════════════════════════════════════════════════════════════╗")
    print("║                       📚 数据库备份状态查询                           ║")
    print("╚═══════════════════════════════════════════════════════════════════════╝\n")
    
    stats = get_backup_stats()
    
    # 显示全量备份
    print("📦 全量备份:")
    print(f"   总数: {stats['full']['count']} 个")
    print(f"   总大小: {stats['full']['size'] / (1024*1024):.2f} MB")
    
    if stats['full']['files']:
        print("   文件列表:")
        for backup in stats['full']['files']:
            print(f"      • {backup['name']}")
            print(f"        大小: {backup['size'] / (1024*1024):.2f} MB | 时间: {backup['time']}")
    else:
        print("   (无)")
    
    # 显示差异备份
    print("\n📋 差异备份:")
    print(f"   总数: {stats['diff']['count']} 个")
    print(f"   总大小: {stats['diff']['size'] / (1024*1024):.2f} MB")
    
    if stats['diff']['files']:
        print("   文件列表:")
        for backup in stats['diff']['files']:
            print(f"      • {backup['name']}")
            print(f"        大小: {backup['size'] / (1024*1024):.2f} MB | 时间: {backup['time']}")
    else:
        print("   (无)")
    
    # 显示总计
    total_size = (stats['full']['size'] + stats['diff']['size']) / (1024*1024)
    print(f"\n📊 统计总计:")
    print(f"   备份总数: {stats['full']['count'] + stats['diff']['count']} 个")
    print(f"   总占用空间: {total_size:.2f} MB")
    
    # 显示备份策略
    print(f"\n📅 备份策略:")
    print(f"   • 全量备份: 每周保留 4 周")
    print(f"   • 差异备份: 每天保留 7 天")
    print(f"   • 最近全量备份: {stats['full']['files'][-1]['time'] if stats['full']['files'] else '无'}")
    print(f"   • 最新差异备份: {stats['diff']['files'][-1]['time'] if stats['diff']['files'] else '无'}")

def display_backup_guide():
    """显示备份使用指南"""
    
    print("\n╔═══════════════════════════════════════════════════════════════════════╗")
    print("║                       📚 数据库备份使用指南                           ║")
    print("╚═══════════════════════════════════════════════════════════════════════╝\n")
    
    guide = """
🔹 备份策略：全量备份 + 差异备份

📦 全量备份 (backup_full.py)
   用途: 存储完整的数据库快照
   频率: 每周一次 (建议周日 23:00)
   保留: 4 周
   执行: python backup_full.py

📋 差异备份 (backup_diff.py)
   用途: 备份自上次全量备份后的变化
   频率: 每天一次 (建议每天 22:00)
   保留: 7 天
   执行: python backup_diff.py

🔄 恢复数据库 (backup_restore.py)
   恢复最新数据: python backup_restore.py
        选择最新的全量备份 + 最新的差异备份
   
   恢复到特定时间点: 
        1. 选择该时间点之前最近的全量备份
        2. 选择该时间点的差异备份

📊 查看备份状态
   执行: python backup_manage.py
   查看所有备份的详细信息

⚙️  自动化方案 (Linux/macOS)
   编辑 crontab: crontab -e
   
   # 每周日 23:00 执行全量备份
   0 23 * * 0 cd /path/to/project && python backup_full.py
   
   # 每天 22:00 执行差异备份
   0 22 * * * cd /path/to/project && python backup_diff.py

💡 建议做法
   1. 立即执行一次全量备份: python backup_full.py
   2. 配置自动化命令
   3. 每月测试一次恢复流程
   4. 保存这份指南供紧急恢复时参考

🆘 紧急恢复步骤
   1. 停止 Web 服务
   2. 执行恢复脚本: python backup_restore.py
   3. 选择合适的备份点
   4. 确认恢复成功
   5. 重启 Web 服务
   6. 验证数据完整性
"""
    
    print(guide)

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "guide":
        display_backup_guide()
    else:
        display_backup_status()
        print("\n💡 提示: 查看完整指南请执行: python backup_manage.py guide\n")
