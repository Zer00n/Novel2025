# 通用txt小说导入脚本（SQLite版本）
import os
import re
import sys
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app_mysql import app, db, Novel, Chapter, Category

def add_new_category(category_name, description=""):
    """添加新的小说分类"""
    with app.app_context():
        existing = Category.query.filter_by(name=category_name).first()
        if existing:
            print(f"✅ 分类 '{category_name}' 已存在，ID: {existing.id}")
            return existing.id

        category = Category(name=category_name, description=description)
        db.session.add(category)
        db.session.commit()
        print(f"✅ 成功添加分类 '{category_name}'，ID: {category.id}")
        return category.id

def clean_filename(filename):
    """清理文件名，提取小说标题"""
    title = os.path.splitext(filename)[0]

    patterns_to_remove = [
        r'\[.*?\]',
        r'（.*?）',
        r'\(.*?\)',
        r'-soushu.*',
        r'\.txt$',
        r'第.*?章.*',
        r'\d+-\d+',
        r'完结?本?',
        r'作者[:：].*',
    ]

    for pattern in patterns_to_remove:
        title = re.sub(pattern, '', title)

    title = re.sub(r'\s+', ' ', title).strip()
    title = re.sub(r'^[《【\'"]*|[》】\'"]*$', '', title)

    return title if title else filename

def extract_chapters_simple(content):
    """简单的章节提取（按段落分割）"""
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]

    if not paragraphs:
        return [{"title": "正文", "content": content}]

    if len(content) < 3000:
        return [{"title": "正文", "content": content}]

    chapter_patterns = [
        r'^第[一二三四五六七八九十百千万\d]+章.*',
        r'^第[一二三四五六七八九十百千万\d]+节.*',
        r'^Chapter\s*\d+.*',
        r'^\d+[\.\-\s]*.*',
        r'^[一二三四五六七八九十]+[\.\-、\s]*.*'
    ]

    chapters = []
    current_chapter = {"title": "第一章", "content": ""}

    for paragraph in paragraphs:
        is_chapter_title = False

        for pattern in chapter_patterns:
            if re.match(pattern, paragraph) and len(paragraph) < 100:
                if current_chapter["content"].strip():
                    chapters.append(current_chapter)

                current_chapter = {
                    "title": paragraph,
                    "content": ""
                }
                is_chapter_title = True
                break

        if not is_chapter_title:
            current_chapter["content"] += paragraph + "\n\n"

    if current_chapter["content"].strip():
        chapters.append(current_chapter)

    if len(chapters) <= 1:
        return split_by_length(content)

    return chapters

def split_by_length(content, max_length=5000):
    """按长度分割内容"""
    if len(content) <= max_length:
        return [{"title": "正文", "content": content}]

    chapters = []
    sentences = content.split('。')
    current_chapter = ""
    chapter_num = 1

    for sentence in sentences:
        if len(current_chapter) + len(sentence) > max_length:
            if current_chapter:
                chapters.append({
                    "title": f"第{chapter_num}章",
                    "content": current_chapter.strip() + "。"
                })
                chapter_num += 1
                current_chapter = sentence
            else:
                current_chapter += sentence
        else:
            current_chapter += sentence + "。"

    if current_chapter:
        chapters.append({
            "title": f"第{chapter_num}章",
            "content": current_chapter.strip()
        })

    return chapters

def import_single_txt(file_path, category_id, default_author="未知作者"):
    """导入单个txt文件"""
    filename = os.path.basename(file_path)
    title = clean_filename(filename)

    print(f"📖 正在导入: {filename}")
    print(f"   提取标题: {title}")

    if any(keyword in title.lower() for keyword in ['成人', '情色', '性', '淫']):
        print(f"⚠️  跳过不适宜内容: {title}")
        return False

    try:
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16']
        content = None

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                print(f"   使用编码: {encoding}")
                break
            except UnicodeDecodeError:
                continue

        if not content:
            print(f"❌ 无法读取文件编码: {filename}")
            return False

        if len(content) < 100:
            print(f"⚠️  内容过短，跳过: {title}")
            return False

        with app.app_context():
            existing = Novel.query.filter_by(title=title).first()
            if existing:
                print(f"⚠️  小说已存在，跳过: {title}")
                return False

            chapters_data = extract_chapters_simple(content)

            novel = Novel(
                title=title,
                author=default_author,
                description=f"从txt文件导入的小说：{filename}",
                category_id=category_id,
                total_chapters=len(chapters_data),
                word_count=len(content),
                status='completed'
            )
            db.session.add(novel)
            db.session.flush()

            for i, chapter_data in enumerate(chapters_data, 1):
                chapter = Chapter(
                    novel_id=novel.id,
                    chapter_number=i,
                    title=chapter_data["title"],
                    content=chapter_data["content"],
                    word_count=len(chapter_data["content"])
                )
                db.session.add(chapter)

            db.session.commit()
            print(f"✅ 成功导入: {title} ({len(chapters_data)}章, {len(content)}字)")
            return True

    except Exception as e:
        print(f"❌ 导入失败 {title}: {e}")
        with app.app_context():
            db.session.rollback()
        return False

def import_directory(directory_path, category_name, category_description="", max_files=None):
    """批量导入目录下的txt文件"""
    if not os.path.exists(directory_path):
        print(f"❌ 目录不存在: {directory_path}")
        return

    category_id = add_new_category(category_name, category_description)
    if not category_id:
        print("❌ 无法创建分类，导入中止")
        return

    txt_files = []
    for file in os.listdir(directory_path):
        if file.lower().endswith('.txt'):
            txt_files.append(os.path.join(directory_path, file))

    if max_files:
        txt_files = txt_files[:max_files]

    print(f"📚 找到 {len(txt_files)} 个txt文件")
    print(f"📂 目标分类: {category_name} (ID: {category_id})")
    print("-" * 60)

    success_count = 0
    failed_count = 0
    skipped_count = 0

    for file_path in txt_files:
        result = import_single_txt(file_path, category_id)
        if result is True:
            success_count += 1
        elif result is False:
            failed_count += 1
        else:
            skipped_count += 1
        print()

    print("=" * 60)
    print(f"📊 导入完成统计:")
    print(f"   ✅ 成功: {success_count}")
    print(f"   ❌ 失败: {failed_count}")
    print(f"   ⚠️  跳过: {skipped_count}")
    print(f"   📖 总计: {len(txt_files)}")

if __name__ == "__main__":
    print("=" * 60)
    print("        通用txt小说导入工具 (SQLite版本)")
    print("=" * 60)
    print()
    print("🔧 使用方法:")
    print("   1. 修改下方的目录路径和分类信息")
    print("   2. 运行脚本进行导入")
    print()
    print("⚠️  注意: 该工具会自动过滤不适宜内容")
    print()

    """
    import_directory(
        directory_path="/path/to/your/novels",
        category_name="现代文学",
        category_description="现代文学作品",
        max_files=10
    )
    """

    print("💡 请编辑脚本，取消注释并修改上述示例代码来使用")