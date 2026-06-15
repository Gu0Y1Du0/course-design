# tests/ — 测试集

每个功能模块完成后必须编写对应测试，所有测试通过后才可标记任务完成。

## 目录结构

```
tests/
├── AGENTS.md               # 本文件
├── __init__.py
├── test_log_generator/     # 日志生成测试
│   ├── __init__.py
│   ├── test_fields.py      # 字段生成正确性
│   └── test_generator.py   # 批量生成 + 文件写入
├── test_pipeline/          # PyFlink 流处理测试
│   ├── __init__.py
│   ├── test_visit_count.py
│   ├── test_sale_volume.py
│   ├── test_store_sale.py
│   ├── test_goods_ranking.py
│   └── test_extensions.py
├── test_backend/           # FastAPI 后端测试
│   ├── __init__.py
│   ├── test_metrics.py     # REST API 端点测试
│   └── test_realtime.py    # SSE 端点测试
└── test_frontend/          # 前端测试（规划中）
    └── (vitest / jest + testing-library)
```

## 目标规则

### 模块目标
确保每个功能模块经过充分测试，代码覆盖率达到评优标准。

### 量化验收标准
| 维度 | 标准 | 验证方式 |
|------|------|---------|
| 覆盖率 | 每个模块 ≥ 80% 行覆盖率 | `pytest --cov=<module> --cov-report=term-missing` |
| 用例类型 | 每个函数至少：正常输入 + 边界 + 错误处理 | 检查测试文件，三类用例缺一不可 |
| Python 测试 | `uv run pytest tests/ -v` 全部通过 | 终端输出 PASSED |
| 前端测试 | `cd frontend && pnpm test` 全部通过 | 终端输出 PASSED |
| 测试先行 | 实现功能前先写测试（TDD 可选，但完成时必须有测试） | 测试文件和源文件同时提交 |

### 各模块测试要求

| 模块 | 测试目录 | 最少测试内容 |
|------|---------|-------------|
| log_generator | `tests/test_log_generator/` | rowkey 唯一性(10000条)、字段格式(11字段)、文件写入完整性 |
| pipeline | `tests/test_pipeline/` | 解析+过滤逻辑、聚合正确性、Top10 排序、除零保护 |
| backend | `tests/test_backend/` | 所有端点 200 响应、SSE 推送、错误响应格式、参数校验 |
| frontend | `tests/test_frontend/` | 组件渲染、数据展示、SSE 连接、loading/error 状态 |

### 禁止事项
- ❌ 只写 happy path 测试（必须有边界和错误用例）
- ❌ 跳过异步/SSE 测试
- ❌ 测试中使用硬编码路径或真实数据库连接（用 mock/fixture）
- ❌ 测试未通过时标记功能完成

## 测试规则（‼️ 强制）

### 1. 完成功能 → 写测试 → 通过 → 下一步

任何 todo.md 中的任务完成后，必须：
1. 编写对应的测试用例
2. 运行测试套件确保全部通过
3. 在 `docs/log.md` 中记录测试结果（通过N项/失败N项）
4. 只有全部测试通过，才能标记该任务为完成并开始下一任务

### 2. 测试框架

| 模块 | 框架 | 运行命令 |
|------|------|---------|
| Python (log_generator/pipeline/backend) | pytest | `uv run pytest tests/ -v` |
| 前端 (frontend) | vitest | `pnpm test` |

### 3. 测试覆盖范围

每个模块至少覆盖：
- **正常输入**：验证正确输出
- **边界情况**：空输入、字段缺失、极端值
- **错误处理**：异常输入的兜底行为

### 4. 测试文件命名

```
test_<module_name>.py  或  test_<module_name>.ts(x)
```

## 关键代码模板

### Python 测试
```python
import pytest
from log_generator.fields import generate_rowkey, generate_log_line

def test_generate_rowkey_uniqueness():
    """生成10000个rowkey应全部唯一"""
    keys = [generate_rowkey() for _ in range(10000)]
    assert len(keys) == len(set(keys))

def test_generate_log_line_format():
    """生成的日志行应有11个字段"""
    line = generate_log_line()
    fields = line.split(",")
    assert len(fields) == 11
```

### 前端测试
```typescript
import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MetricsCard } from "@/components/MetricsCard";

describe("MetricsCard", () => {
  it("displays title and value", () => {
    render(<MetricsCard title="访问量" value={12345} />);
    expect(screen.getByText("访问量")).toBeDefined();
    expect(screen.getByText("12345")).toBeDefined();
  });
});
```

## 依赖管理铁律

**可自由引入：**
- pytest, pytest-cov (Python 测试)
- vitest, @testing-library/react (前端测试)
- httpx (后端 API 测试)

**需要确认：**
- 其他测试框架 (unittest, jest, mocha)
- mock 库 (unittest.mock 标准库除外)

## 运行命令

```bash
# Python 测试（使用 uv）
uv run pytest tests/ -v

# 带覆盖率报告
uv run pytest tests/ -v --cov=. --cov-report=term-missing

# 前端测试（使用 pnpm）
cd frontend && pnpm test
```
