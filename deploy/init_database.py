#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小说阅读网站 V1.0 - 数据库初始化脚本（SQLite版本）
功能: 创建数据库表结构和初始数据
用途: 部署时一键初始化数据库
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from config import SQLITE_CONFIG
from app_mysql import app, db, Category, User

def create_tables():
    """创建所有数据表"""
    print("📋 创建数据表...")
    with app.app_context():
        db.create_all()
    print("✅ 所有数据表创建完成")

def insert_default_data():
    """插入默认数据"""
    with app.app_context():
        # 检查是否已有分类数据
        if Category.query.first():
            print("📋 分类数据已存在，跳过初始化")
            return True

        # 插入默认分类
        categories = [
            ('玄幻', '玄幻修真类小说'),
            ('都市', '都市生活类小说'),
            ('历史', '历史军事类小说'),
            ('科幻', '科幻未来类小说'),
            ('游戏', '游戏竞技类小说'),
            ('悬疑', '悬疑推理类小说'),
            ('言情', '言情穿越类小说'),
            ('其他', '其他类型小说')
        ]

        print("📋 插入默认分类数据...")
        for name, desc in categories:
            category = Category(name=name, description=desc, created_at=datetime.utcnow())
            db.session.add(category)
            print(f"   ✓ {name}: {desc}")

        # 创建默认用户
        user = User(
            username='admin',
            email='admin@novol.local',
            password_hash='admin123',
            is_admin=True,
            created_at=datetime.utcnow()
        )
        db.session.add(user)
        print("👤 创建默认管理员用户: admin/admin123")

        db.session.commit()
        print("✅ 默认数据插入完成")
        return True

def show_database_info():
    """显示数据库信息"""
    with app.app_context():
        from app_mysql import Novel, Chapter, Review, Favorite, ReadingProgress

        tables = {
            'users': User,
            'categories': Category,
            'novels': Novel,
            'chapters': Chapter,
            'reviews': Review,
            'favorites': Favorite,
            'reading_progress': ReadingProgress,
        }

        print("\n" + "=" * 60)
        print("📊 数据库初始化完成 - 表结构信息")
        print("=" * 60)

        for table_name, model in tables.items():
            count = model.query.count()
            print(f"📋 {table_name:<20} - {count:>6} 条记录")

        # 显示分类信息
        categories = Category.query.order_by(Category.id).all()
        if categories:
            print(f"\n📚 可用分类 ({len(categories)} 个):")
            print("-" * 50)
            for cat in categories:
                print(f"ID: {cat.id:<2} | {cat.name:<8} | {cat.description}")

        print(f"\n🎉 数据库初始化成功！")
        print(f"   数据库文件: {SQLITE_CONFIG['database']}")
        print("\n下一步操作:")
        print("1. 导入小说: python import_direct.py /path/to/novels/ 1")
        print("2. 启动应用: python app_mysql.py")
        print("3. 访问网站: http://localhost:5000")

def main():
    """主函数"""
    print("=" * 60)
    print("        小说阅读网站 V1.0 - 数据库初始化 (SQLite)")
    print("=" * 60)

    # 1. 创建数据表
    create_tables()

    # 2. 插入默认数据
    insert_default_data()

    # 3. 显示数据库信息
    show_database_info()

if __name__ == "__main__":
    main()