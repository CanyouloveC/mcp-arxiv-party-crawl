import os
import shutil
from pathlib import Path
from datetime import datetime

# 配置路径
INPUT_DIR = "./output_AlN"
OUTPUT_DIR = "./fetched_AlN"

# 创建输出目录
Path(OUTPUT_DIR).mkdir(exist_ok=True)

def is_valid_paper_file(filepath: Path) -> bool:
    """
    判断一个 .md 文件是否包含真实论文内容
    标准：
    1. 文件大小 > 500 字节（避免空文件或只含元数据）
    2. 包含关键词如 "Title", "Authors", "Abstract", "arXiv:" 等
    3. 不是只有 "---" 分隔的元数据文件
    """
    if not filepath.is_file() or filepath.suffix != ".md":
        return False

    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception:
        return False

    # 过滤条件
    lines = content.strip().splitlines()
    if len(lines) < 11:
        return False

    # 去掉 YAML frontmatter（如有）
    in_frontmatter = False
    cleaned_lines = []
    for line in lines:
        if line.strip() == "---":
            in_frontmatter = not in_frontmatter
            continue
        if not in_frontmatter:
            cleaned_lines.append(line)

    content_body = "\n".join(cleaned_lines).lower()

    # 必须包含以下关键词之一
    required_keywords = ["title:", "authors:", "abstract:", "arxiv:", "http"]
    if not any(kw in content_body for kw in required_keywords):
        return False

    # 至少包含一个标题（非空）
    if not any(line.strip().startswith("# ") or "title:" in line.lower() for line in cleaned_lines):
        return False

    return True


def main():
    input_path = Path(INPUT_DIR)
    if not input_path.exists():
        print(f"错误：目录 {INPUT_DIR} 不存在！")
        return

    md_files = list(input_path.rglob("*.md"))
    print(f"扫描到 {len(md_files)} 个 .md 文件...")

    valid_files = []
    for file in md_files:
        if is_valid_paper_file(file):
            print("发现有效文件：", file)
            valid_files.append(file)

    print(f"发现 {len(valid_files)} 个包含论文内容的有效文件")

    # 复制到 fetched_AlN
    copied = 0
    for i, file in enumerate(valid_files, 1):
        # 构造新文件名：日期_序号.md（如 2024-08-15_01.md）
        date_str = file.stem  # 假设原文件名是日期
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            date_prefix = date_obj.strftime("%Y-%m-%d")
        except:
            date_prefix = date_str

        new_filename = f"{date_prefix}_{i:02d}.md"
        dest = Path(OUTPUT_DIR) / new_filename

        shutil.copy2(file, dest)
        copied += 1

        if copied <= 5 or copied % 10 == 0 or copied == len(valid_files):
            print(f"  复制: {file.name} → {new_filename}")

    print(f"\n完成！共复制 {copied} 篇论文到 {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()