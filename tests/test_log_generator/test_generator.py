"""test_generator.py — 批量生成和文件写入测试

测试 log_generator/generator.py 的批量生成和文件写入功能。
覆盖: 正常输入、边界情况、错误处理。
"""

import os
import tempfile

from log_generator.generator import generate_batch, write_batch


# === generate_batch 测试 ===

def test_generate_batch_default_size():
    """默认批次大小应为 1000"""
    batch = generate_batch()
    assert len(batch) == 1000


def test_generate_batch_custom_size():
    """自定义批次大小"""
    sizes = [1, 10, 100, 5000]
    for size in sizes:
        batch = generate_batch(batch_size=size)
        assert len(batch) == size


def test_generate_batch_zero():
    """batch_size=0 应返回空列表"""
    batch = generate_batch(batch_size=0)
    assert batch == []


def test_generate_batch_content_format():
    """批量生成的每条日志应有 11 个字段"""
    batch = generate_batch(batch_size=100)
    for line in batch:
        fields = line.split(",")
        assert len(fields) == 11, f"字段数应为 11: {len(fields)}"


def test_generate_batch_all_lines_valid():
    """批量生成的所有行应非空且非空字符串"""
    batch = generate_batch(batch_size=100)
    for line in batch:
        assert isinstance(line, str)
        assert len(line) > 0


# === write_batch 测试 ===

def test_write_batch_creates_file():
    """write_batch 应创建文件并返回路径"""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = write_batch(tmpdir, batch_size=50)
        assert os.path.isfile(filepath)
        assert filepath.endswith(".log")
        assert filepath.startswith(tmpdir)


def test_write_batch_correct_line_count():
    """写入文件的行数应与 batch_size 一致"""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = write_batch(tmpdir, batch_size=50)
        with open(filepath, "r", encoding="utf-8") as f:
            lines = [l for l in f.read().splitlines() if l]
        assert len(lines) == 50


def test_write_batch_content_readable():
    """写入的文件内容应可读且格式正确"""
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = write_batch(tmpdir, batch_size=10)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        # 应该有内容，且每行逗号分隔
        lines = content.strip().split("\n")
        assert len(lines) == 10
        for line in lines:
            assert "," in line


def test_output_dir_auto_create():
    """不存在的输出目录应自动创建"""
    with tempfile.TemporaryDirectory() as tmpdir:
        nested_dir = os.path.join(tmpdir, "deeply", "nested", "logs")
        assert not os.path.exists(nested_dir)

        filepath = write_batch(nested_dir, batch_size=5)
        assert os.path.isdir(nested_dir)
        assert os.path.isfile(filepath)


def test_write_batch_multiple_files():
    """多次调用应生成不同文件"""
    with tempfile.TemporaryDirectory() as tmpdir:
        files = []
        for _ in range(3):
            filepath = write_batch(tmpdir, batch_size=10)
            files.append(filepath)

        assert len(set(files)) == 3  # 无重复路径
        for fp in files:
            assert os.path.isfile(fp)


def test_write_batch_rowkey_unique_across_files():
    """跨文件 rowkey 唯一（因为基于时间戳+随机数）"""
    with tempfile.TemporaryDirectory() as tmpdir:
        rowkeys = []
        for _ in range(3):
            filepath = write_batch(tmpdir, batch_size=100)
            with open(filepath, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        rowkeys.append(line.split(",")[0])

        assert len(rowkeys) == len(set(rowkeys)), (
            f"跨文件 {len(rowkeys)} 条中有重复 rowkey"
        )
