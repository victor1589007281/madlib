#!/usr/bin/env python3
"""
检查 Markdown 文件中的 Mermaid 语法
"""
import re
import sys
from pathlib import Path

def extract_mermaid_blocks(content):
    """提取所有mermaid代码块"""
    pattern = r'```mermaid\n(.*?)```'
    blocks = re.findall(pattern, content, re.DOTALL)
    return blocks

def check_mermaid_syntax(code):
    """基本的mermaid语法检查"""
    errors = []
    lines = code.strip().split('\n')
    
    if not lines:
        errors.append("空的mermaid代码块")
        return errors
    
    first_line = lines[0].strip()
    
    # 检查图表类型
    valid_types = [
        'graph', 'flowchart', 'sequenceDiagram', 'classDiagram',
        'stateDiagram', 'erDiagram', 'gantt', 'pie', 'journey',
        'gitGraph', 'mindmap', 'timeline', 'quadrantChart'
    ]
    
    has_valid_type = False
    diagram_type = None
    for vtype in valid_types:
        if first_line.startswith(vtype):
            has_valid_type = True
            diagram_type = vtype
            break
    
    if not has_valid_type:
        errors.append(f"未知的图表类型: {first_line}")
    
    # 检查括号匹配（erDiagram和classDiagram中花括号用于属性定义，不需要匹配）
    if diagram_type not in ['erDiagram', 'classDiagram']:
        open_brackets = code.count('[') + code.count('(') + code.count('{')
        close_brackets = code.count(']') + code.count(')') + code.count('}')
        
        if open_brackets != close_brackets:
            errors.append(f"括号不匹配: 开括号={open_brackets}, 闭括号={close_brackets}")
    
    # 检查常见语法错误
    if 'subgraph' in code and 'end' not in code:
        if code.count('subgraph') > code.count('end'):
            errors.append("subgraph 缺少对应的 end")
    
    return errors

def check_file(filepath):
    """检查单个文件"""
    print(f"\n检查文件: {filepath.name}")
    print("=" * 60)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    blocks = extract_mermaid_blocks(content)
    print(f"找到 {len(blocks)} 个 mermaid 代码块")
    
    total_errors = 0
    for i, block in enumerate(blocks, 1):
        errors = check_mermaid_syntax(block)
        if errors:
            print(f"\n  代码块 {i} 有问题:")
            for error in errors:
                print(f"    ❌ {error}")
            total_errors += len(errors)
        else:
            print(f"  ✅ 代码块 {i} 语法正确")
    
    return total_errors

def main():
    """主函数"""
    vdocs_dir = Path(__file__).parent
    md_files = sorted(vdocs_dir.glob("*.md"))
    
    print("=" * 60)
    print("Mermaid 语法检查工具")
    print("=" * 60)
    
    total_errors = 0
    total_blocks = 0
    
    for md_file in md_files:
        errors = check_file(md_file)
        total_errors += errors
        
        with open(md_file, 'r', encoding='utf-8') as f:
            blocks = len(extract_mermaid_blocks(f.read()))
        total_blocks += blocks
    
    print("\n" + "=" * 60)
    print("检查总结")
    print("=" * 60)
    print(f"总文件数: {len(md_files)}")
    print(f"总代码块数: {total_blocks}")
    print(f"总错误数: {total_errors}")
    
    if total_errors == 0:
        print("\n✅ 所有 Mermaid 图表语法检查通过！")
        return 0
    else:
        print(f"\n⚠️  发现 {total_errors} 个潜在问题，请检查")
        return 1

if __name__ == "__main__":
    sys.exit(main())

