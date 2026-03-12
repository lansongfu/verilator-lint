#!/usr/bin/env python3
"""
Verilator Lint - RTL 代码语法和 Lint 检查工具

基于 Verilator 开源工具对 SystemVerilog/Verilog 代码进行：
- 语法检查
- Lint 检查
- 警告/错误报告生成

Usage:
    python3 verilator_lint.py <file.v> [--output report.json]
    python3 verilator_lint.py <directory> [--output report.json]
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime


class VerilatorLint:
    """Verilator Lint 分析器"""
    
    def __init__(self, verilator_path: str = "verilator"):
        self.verilator_path = verilator_path
        self.version = self._get_version()
        
    def _get_version(self) -> Optional[str]:
        """获取 Verilator 版本"""
        try:
            result = subprocess.run(
                [self.verilator_path, "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                # 第一行通常是版本号
                first_line = result.stdout.strip().split('\n')[0]
                return first_line
        except Exception as e:
            print(f"⚠️  无法获取 Verilator 版本：{e}")
        return None
    
    def check_file(self, filepath: str, extra_args: List[str] = None) -> Dict[str, Any]:
        """
        检查单个文件
        
        Returns:
            包含检查结果的字典
        """
        result = {
            "file": filepath,
            "timestamp": datetime.now().isoformat(),
            "verilator_version": self.version,
            "success": False,
            "error_count": 0,
            "warning_count": 0,
            "lint_warnings": [],
            "syntax_errors": [],
            "summary": {},
            "raw_output": ""
        }
        
        if not os.path.exists(filepath):
            result["error"] = f"文件不存在：{filepath}"
            return result
        
        # 构建 Verilator 命令
        cmd = [
            self.verilator_path,
            "--lint-only",  # 只进行 Lint 检查，不生成代码
            "-Wall",        # 启用所有警告
            "-Wno-fatal",   # 错误后继续检查（不立即退出）
            "--timing",     # 启用时序检查
        ]
        
        # 添加额外参数
        if extra_args:
            cmd.extend(extra_args)
        
        # 使用绝对路径
        abs_filepath = os.path.abspath(filepath)
        cmd.append(abs_filepath)
        
        # 确定工作目录（文件所在目录，以便 include 文件能被找到）
        workdir = os.path.dirname(abs_filepath) or "."
        
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
                cwd=workdir
            )
            
            result["raw_output"] = proc.stdout + proc.stderr
            result["return_code"] = proc.returncode
            
            # 解析输出
            self._parse_output(result, proc.stdout + proc.stderr)
            
            result["success"] = (result["error_count"] == 0)
            
        except subprocess.TimeoutExpired:
            result["error"] = "Verilator 检查超时 (>120 秒)"
        except FileNotFoundError:
            result["error"] = f"未找到 Verilator: {self.verilator_path}"
        except Exception as e:
            result["error"] = f"检查失败：{type(e).__name__}: {str(e)}"
        
        return result
    
    def check_filelist(self, filelist_path: str, extra_args: List[str] = None) -> Dict[str, Any]:
        """
        使用 Filelist 检查多个文件
        
        Filelist 格式:
        - 每行一个文件路径
        - 以 # 开头的行为注释
        - 可以包含 -I<dir> 等编译选项
        
        Returns:
            包含检查结果的字典
        """
        result = {
            "filelist": filelist_path,
            "timestamp": datetime.now().isoformat(),
            "verilator_version": self.version,
            "success": False,
            "error_count": 0,
            "warning_count": 0,
            "lint_warnings": [],
            "syntax_errors": [],
            "files_checked": [],
            "summary": {},
            "raw_output": ""
        }
        
        if not os.path.exists(filelist_path):
            result["error"] = f"Filelist 文件不存在：{filelist_path}"
            return result
        
        # 读取 filelist
        try:
            with open(filelist_path, 'r', encoding='utf-8') as f:
                files = []
                for line in f:
                    line = line.strip()
                    # 跳过空行和注释
                    if not line or line.startswith('#'):
                        continue
                    # 提取文件路径（跳过 -I 等选项）
                    if not line.startswith('-'):
                        files.append(line)
                
                result["files_checked"] = files
        except Exception as e:
            result["error"] = f"读取 Filelist 失败：{type(e).__name__}: {str(e)}"
            return result
        
        # 构建 Verilator 命令
        cmd = [
            self.verilator_path,
            "--lint-only",
            "-Wall",
            "-Wno-fatal",
            "--timing",
            "-f", filelist_path  # 使用 filelist
        ]
        
        # 添加额外参数
        if extra_args:
            cmd.extend(extra_args)
        
        # 确定工作目录
        workdir = os.path.dirname(os.path.abspath(filelist_path)) or "."
        
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # filelist 可能检查多个文件，给更多时间
                cwd=workdir
            )
            
            result["raw_output"] = proc.stdout + proc.stderr
            result["return_code"] = proc.returncode
            
            # 解析输出
            self._parse_output(result, proc.stdout + proc.stderr)
            
            result["success"] = (result["error_count"] == 0)
            
        except subprocess.TimeoutExpired:
            result["error"] = "Verilator 检查超时 (>300 秒)"
        except FileNotFoundError:
            result["error"] = f"未找到 Verilator: {self.verilator_path}"
        except Exception as e:
            result["error"] = f"检查失败：{type(e).__name__}: {str(e)}"
        
        return result
    
    def _parse_output(self, result: Dict, output: str):
        """解析 Verilator 输出"""
        lines = output.split('\n')
        
        # Verilator 输出格式：
        # %Error: file.v:10:1: error message
        # %Warning: file.v:20:1: warning message
        # %Warning-WIDTHTRUNC: file.v:30:1: warning message
        
        error_pattern = re.compile(r'^%Error:\s*(.+?):(\d+):(\d+):\s*(.*)$')
        warning_pattern = re.compile(r'^%(Warning(?:-[A-Z]+)?):\s*(.+?):(\d+):(\d+):\s*(.*)$')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 检查错误
            match = error_pattern.match(line)
            if match:
                result["syntax_errors"].append({
                    "type": "error",
                    "file": match.group(1),
                    "line": int(match.group(2)),
                    "column": int(match.group(3)),
                    "message": match.group(4),
                    "severity": "error"
                })
                result["error_count"] += 1
                continue
            
            # 检查警告
            match = warning_pattern.match(line)
            if match:
                warning_type = match.group(1)
                result["lint_warnings"].append({
                    "type": warning_type,
                    "file": match.group(2),
                    "line": int(match.group(3)),
                    "column": int(match.group(4)),
                    "message": match.group(5),
                    "severity": "warning"
                })
                result["warning_count"] += 1
        
        # 生成摘要
        result["summary"] = {
            "total_issues": result["error_count"] + result["warning_count"],
            "errors": result["error_count"],
            "warnings": result["warning_count"],
            "status": "PASS" if result["error_count"] == 0 else "FAIL"
        }
    
    def check_directory(self, dirpath: str, extra_args: List[str] = None) -> List[Dict]:
        """检查目录中的所有 RTL 文件"""
        results = []
        rtl_extensions = {'.v', '.sv', '.vh', '.svh'}
        
        for root, dirs, files in os.walk(dirpath):
            # 跳过隐藏目录
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for file in sorted(files):
                if Path(file).suffix.lower() in rtl_extensions:
                    filepath = os.path.join(root, file)
                    print(f"🔍 检查：{filepath}")
                    result = self.check_file(filepath, extra_args)
                    results.append(result)
        
        return results


def format_report(results: List[Dict], output_format: str = "text") -> str:
    """格式化报告输出"""
    if output_format == "json":
        return json.dumps(results, indent=2, ensure_ascii=False)
    
    # 文本格式
    output_lines = []
    output_lines.append("=" * 70)
    output_lines.append("Verilator Lint 检查报告")
    output_lines.append("=" * 70)
    output_lines.append("")
    
    total_errors = 0
    total_warnings = 0
    
    for result in results:
        # 支持 filelist 模式
        if "filelist" in result:
            filelist = result.get("filelist", "unknown")
            files = result.get("files_checked", [])
            output_lines.append(f"📋 Filelist: {filelist}")
            output_lines.append(f"📄 检查文件：{len(files)} 个")
            for f in files:
                output_lines.append(f"   - {f}")
            output_lines.append("-" * 70)
        else:
            filepath = result.get("file", "unknown")
            output_lines.append(f"📄 文件：{filepath}")
            output_lines.append("-" * 70)
        
        if "error" in result:
            output_lines.append(f"❌ {result['error']}")
            output_lines.append("")
            continue
        
        summary = result.get("summary", {})
        status = summary.get("status", "UNKNOWN")
        status_icon = "✅" if status == "PASS" else "❌"
        
        output_lines.append(f"状态：{status_icon} {status}")
        output_lines.append(f"错误数：{result.get('error_count', 0)}")
        output_lines.append(f"警告数：{result.get('warning_count', 0)}")
        output_lines.append("")
        
        # 显示错误
        if result.get("syntax_errors"):
            output_lines.append("🔴 错误:")
            for err in result["syntax_errors"]:
                output_lines.append(f"   Line {err['line']}: {err['message']}")
            output_lines.append("")
        
        # 显示警告
        if result.get("lint_warnings"):
            output_lines.append("🟡 警告:")
            for warn in result["lint_warnings"]:
                output_lines.append(f"   [{warn['type']}] Line {warn['line']}: {warn['message']}")
            output_lines.append("")
        
        total_errors += result.get("error_count", 0)
        total_warnings += result.get("warning_count", 0)
    
    # 总计
    output_lines.append("=" * 70)
    output_lines.append("📊 总计")
    output_lines.append("=" * 70)
    output_lines.append(f"检查文件数：{len(results)}")
    output_lines.append(f"总错误数：{total_errors}")
    output_lines.append(f"总警告数：{total_warnings}")
    output_lines.append("")
    
    if total_errors == 0:
        output_lines.append("✅ 所有文件检查通过！")
    else:
        output_lines.append(f"❌ 发现 {total_errors} 个错误，需要修复")
    
    output_lines.append("")
    
    return "\n".join(output_lines)


def main():
    parser = argparse.ArgumentParser(
        description="Verilator Lint - RTL 代码语法和 Lint 检查工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 检查单个文件
  python3 verilator_lint.py design.v
  
  # 检查整个目录
  python3 verilator_lint.py ./src/rtl/ --output report.json
  
  # 使用 Filelist 检查多个文件
  python3 verilator_lint.py --filelist filelist.f --output report.json
  
  # 添加 Include 路径
  python3 verilator_lint.py top.v --extra-args "-I./include"
  
  # Filelist 格式 (filelist.f):
  #   # 这是注释
  #   -I./include
  #   src/top.v
  #   src/module1.v
  #   src/module2.v
        """
    )
    
    parser.add_argument(
        "input",
        nargs="?",
        default=None,
        help="输入文件或目录路径（如使用 --filelist 则可选）"
    )
    parser.add_argument(
        "--output", "-o",
        help="输出报告文件路径 (JSON 格式)"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["text", "json"],
        default="text",
        help="输出格式 (默认：text)"
    )
    parser.add_argument(
        "--verilator-path",
        default="verilator",
        help="Verilator 可执行文件路径 (默认：verilator)"
    )
    parser.add_argument(
        "--filelist", "-F",
        help="Filelist 文件路径（包含所有 RTL 文件列表）"
    )
    parser.add_argument(
        "--extra-args",
        nargs=argparse.REMAINDER,
        help="传递给 Verilator 的额外参数"
    )
    
    args = parser.parse_args()
    
    # 创建分析器
    lint = VerilatorLint(args.verilator_path)
    
    if lint.version:
        print(f"🔧 Verilator 版本：{lint.version}")
        print("")
    
    # 检查输入模式
    use_filelist = args.filelist is not None
    
    if use_filelist:
        # Filelist 模式
        if not os.path.exists(args.filelist):
            print(f"❌ 错误：Filelist 文件不存在：{args.filelist}")
            sys.exit(1)
        print(f"🔍 使用 Filelist: {args.filelist}")
        print("-" * 70)
        
        # 使用 filelist 检查
        results = [lint.check_filelist(args.filelist, args.extra_args)]
    else:
        # 普通模式
        if args.input is None:
            print("❌ 错误：需要指定输入文件/目录或使用 --filelist")
            sys.exit(1)
        
        if not os.path.exists(args.input):
            print(f"❌ 错误：路径不存在：{args.input}")
            sys.exit(1)
        
        print(f"🔍 开始检查：{args.input}")
        print("-" * 70)
        
        # 执行检查
        if os.path.isfile(args.input):
            results = [lint.check_file(args.input, args.extra_args)]
        else:
            results = lint.check_directory(args.input, args.extra_args)
    
    # 生成报告
    report_text = format_report(results, args.format)
    
    # 输出
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            if args.format == "json":
                json.dump(results, f, indent=2, ensure_ascii=False)
            else:
                f.write(report_text)
        print(f"✅ 报告已保存到：{args.output}")
        print("")
    
    # 始终在终端显示摘要
    print(report_text)
    
    # 返回状态码
    total_errors = sum(r.get("error_count", 0) for r in results)
    sys.exit(0 if total_errors == 0 else 1)


if __name__ == "__main__":
    main()
