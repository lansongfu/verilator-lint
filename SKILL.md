# Verilator Lint Skill

🔧 **RTL 代码语法和 Lint 检查工具**

基于开源工具 [Verilator](https://www.veripool.org/verilator/) 对 SystemVerilog/Verilog 代码进行：
- ✅ 语法检查
- ✅ Lint 检查
- ✅ 警告/错误报告生成

---

## 📦 依赖

- **Verilator** (v4.0+)
  - Ubuntu/Debian: `apt-get install verilator`
  - macOS: `brew install verilator`
  - 源码安装：https://www.veripool.org/verilator/

---

## 🚀 使用方法

### 1. 检查单个文件

```bash
cd /root/.openclaw/workspace/skills/verilator-lint
python3 verilator_lint.py design.v
```

### 2. 检查整个目录

```bash
python3 verilator_lint.py ./src/rtl/
```

### 3. 生成 JSON 报告

```bash
python3 verilator_lint.py design.v --output report.json
```

### 4. 传递额外参数给 Verilator

```bash
# 添加 include 路径
python3 verilator_lint.py top.v --extra-args -I./include

# 定义宏
python3 verilator_lint.py top.v --extra-args "-DDEFINE=value"

# 多个参数
python3 verilator_lint.py top.v --extra-args -I./include -DDEBUG=1
```

### 5. 查看帮助

```bash
python3 verilator_lint.py --help
```

---

## 📋 输出示例

### 文本格式

```
======================================================================
Verilator Lint 检查报告
======================================================================

📄 文件：counter.v
----------------------------------------------------------------------
状态：✅ PASS
错误数：0
警告数：2

🟡 警告:
   [Warning-WIDTHTRUNC] Line 15: 位宽截断警告
   [Warning-CMPCONST] Line 28: 比较操作数包含常量

======================================================================
📊 总计
======================================================================
检查文件数：1
总错误数：0
总警告数：2

✅ 所有文件检查通过！
```

### JSON 格式

```json
[
  {
    "file": "counter.v",
    "timestamp": "2026-03-12T17:30:00",
    "verilator_version": "Verilator 5.026",
    "success": true,
    "error_count": 0,
    "warning_count": 2,
    "lint_warnings": [
      {
        "type": "Warning-WIDTHTRUNC",
        "file": "counter.v",
        "line": 15,
        "column": 10,
        "message": "位宽截断警告",
        "severity": "warning"
      }
    ],
    "syntax_errors": [],
    "summary": {
      "total_issues": 2,
      "errors": 0,
      "warnings": 2,
      "status": "PASS"
    }
  }
]
```

---

## 🤖 AI Agent 集成

### 触发词

- "Verilator 检查"
- "Lint 检查"
- "语法检查"
- "verilator lint"
- "RTL 检查"

### 调用示例

```python
# 调用技能
cd /root/.openclaw/workspace/skills/verilator-lint
python3 verilator_lint.py <文件路径> --output <报告路径>
```

### 报告解读

| 字段 | 说明 |
|------|------|
| `success` | 是否通过检查（无错误） |
| `error_count` | 语法错误数量 |
| `warning_count` | Lint 警告数量 |
| `status` | PASS/FAIL |
| `syntax_errors` | 语法错误列表 |
| `lint_warnings` | Lint 警告列表 |

### 常见警告类型

| 警告类型 | 说明 | 建议 |
|----------|------|------|
| `Warning-WIDTHTRUNC` | 位宽截断 | 检查赋值两边位宽是否匹配 |
| `Warning-CMPCONST` | 与常量比较 | 可能是死代码 |
| `Warning-UNDRIVEN` | 信号未驱动 | 检查是否遗漏赋值 |
| `Warning-UNUSED` | 信号未使用 | 考虑删除或添加 `/* unused */` |
| `Warning-LITENDIAN` | 字面量端序 | 检查字节序 |
| `Warning-TIMESCALE` | 未定义 timescale | 添加 `` `timescale `` 指令 |

---

## 🔧 配置选项

### 常用 Verilator 参数

| 参数 | 说明 |
|------|------|
| `--lint-only` | 只进行 Lint 检查（默认） |
| `--wall` | 启用所有警告（默认） |
| `-Wno-<type>` | 禁用特定警告 |
| `-I<dir>` | 添加 include 路径 |
| `-D<macro>` | 定义宏 |
| `--timing` | 启用时序检查 |
| `--sv` | 强制使用 SystemVerilog 模式 |

### 禁用特定警告

```bash
# 在代码中添加注释
// synopsys translate_off
// verilator lint_off WIDTHTRUNC
// synopsys translate_on
```

---

## 📁 项目结构

```
verilator-lint/
├── verilator_lint.py    # 主程序
├── SKILL.md             # 技能文档
├── requirements.txt     # Python 依赖（如有）
└── test/                # 测试文件
    ├── good_design.v    # 无错误的示例
    └── bad_design.v     # 有错误的示例
```

---

## ⚠️ 注意事项

1. **Verilator 必须预先安装**
   - 本技能只是调用 Verilator 工具，不包含 Verilator 本身

2. **检查范围**
   - Verilator 主要检查语法和 Lint 问题
   - 不进行功能仿真
   - 不生成测试向量

3. **SystemVerilog 支持**
   - Verilator 支持大部分 SystemVerilog 特性
   - 部分高级特性可能不支持（如 UVM）

4. **性能**
   - 大型设计可能需要较长时间
   - 建议按模块分批检查

---

## 🔗 相关链接

- **Verilator 官网:** https://www.veripool.org/verilator/
- **GitHub:** https://github.com/verilator/verilator
- **文档:** https://verilator.org/guide/latest/
- **警告列表:** https://verilator.org/guide/latest/warnings.html

---

## 📝 版本历史

- **v1.0** (2026-03-12)
  - 初始版本
  - 支持单个文件和目录检查
  - 支持 JSON 和文本格式输出
  - 集成 Verilator Lint 检查

---

_本技能由木叶村克劳开发，服务于火影大人的 RTL 设计检查需求_ 🍃
