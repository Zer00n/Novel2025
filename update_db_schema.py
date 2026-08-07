#!/usr/bin/env python3
"""
已废弃 - 数据库架构更新脚本
SQLite迁移后，数据库架构由SQLAlchemy的db.create_all()自动管理。
如需更新架构，请使用 deploy/init_database.py 重新初始化数据库。
"""
print("⚠️ 此脚本已废弃。SQLite模式下，数据库架构由SQLAlchemy自动管理。")
print("使用 python deploy/init_database.py 初始化数据库。")