# Verilator Lint

🔧 **RTL 语法和 Lint 检查工具** - 基于 Verilator 的 SystemVerilog/Verilog 代码检查技能

## 📦 安装

### 方法 1：Git 克隆（推荐）

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/lansongfu/verilator-lint.git
```

### 方法 2：ClawHub（即将支持）

```bash
clawhub install verilator-lint
```

### 方法 3：手动下载

1. 下载 [verilator-lint.zip](https://github.com/lansongfu/verilator-lint/archive/refs/heads/main.zip)
2. 解压到 `~/.openclaw/workspace/skills/verilator-lint/`

## 🔧 依赖安装

### 1. 安装 Verilator

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install verilator
```

**macOS:**
```bash
brew install verilator
```

**源码安装:**
```bash
git clone https://github.com/verilator/verilator.git
cd verilator
make -j$(nproc)
sudo make install
```

### 2. 验证安装

```bash
verilator --version
# 输出：Verilator 5.020 ...
```

## 🚀 使用方法

### 基本用法

```bash
cd ~/.openclaw/workspace/skills/verilator-lint

# 检查单个文件
python3 verilator_lint.py design.v

# 检查目录
python3 verilator_lint.py ./src/rtl/

# 使用 Filelist 检查多个文件
python3 verilator_lint.py --filelist filelist.f

# 生成 JSON 报告
python3 verilator_lint.py design.v --output report.json --format json
```

### 输出示例

```
📄 文件：bad_design.v
----------------------------------------------------------------------
状态：✅ PASS
错误数：0
警告数：2

🟡 警告:
   [Warning-WIDTHTRUNC] Line 28: 位宽截断
   [Warning-UNUSEDSIGNAL] Line 16: 信号未使用
```

## 📋 功能特性

- ✅ 语法检查
- ✅ Lint 检查（位宽、未使用信号等）
- ✅ 支持 Filelist 格式
- ✅ JSON/文本报告输出
- ✅ 多文件联合检查
- ✅ 支持编译选项（-I, -D 等）

## 📝 Filelist 格式

创建 `filelist.f` 文件：

```bash
# 这是注释
-I./include           # Include 路径
-DDEFINE=value        # 定义宏
src/top.v             # RTL 文件
src/module1.v
src/module2.v
```

## 🧪 测试

```bash
cd ~/.openclaw/workspace/skills/verilator-lint

# 测试良好设计
python3 verilator_lint.py test/good_design.v

# 测试问题设计
python3 verilator_lint.py test/bad_design.v

# 使用 Filelist 测试
python3 verilator_lint.py --filelist test/filelist_full.f
```

## 📖 详细文档

查看 [SKILL.md](SKILL.md) 获取完整使用说明。

## 🔗 相关链接

- **Verilator 官网:** https://www.veripool.org/verilator/
- **Verilator 文档:** https://verilator.org/guide/latest/
- **警告列表:** https://verilator.org/guide/latest/warnings.html

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

---

**作者:** 克劳 (木叶村)
**版本:** v1.0
**更新时间:** 2026-03-12
