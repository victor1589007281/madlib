#!/usr/bin/env python3
"""
高级 Mermaid 修复脚本 - 处理所有图表类型
"""
import re
from pathlib import Path

def fix_sequence_diagram(code):
    """修复序列图中的加粗标记"""
    # participant 声明中的加粗标记
    # participant X as **文字** -> participant X as 文字
    code = re.sub(r'participant\s+(\w+)\s+as\s+\*\*([^*\n]+)\*\*', r'participant \1 as \2', code)
    
    # 同时处理带 <br> 的情况
    # participant X as **文字<br>文字** -> participant X as 文字<br>文字
    code = re.sub(r'participant\s+(\w+)\s+as\s+\*\*([^*]+)\*\*', r'participant \1 as \2', code)
    
    # Note 中的加粗标记保持不变，因为 Note 内容支持 Markdown
    
    # 修复样式定义
    code = fix_styles(code)
    
    return code

def fix_mindmap(code):
    """修复思维导图"""
    # mindmap 中的加粗是允许的，但我们需要确保格式正确
    # root((**文字**)) 格式正确
    # **文字** 作为子节点也正确
    
    # 只修复样式
    code = fix_styles(code)
    
    return code

def fix_graph_flowchart(code):
    """修复流程图中的问题"""
    # 已经在主脚本中处理了 [**文字**] -> ["<b>文字</b>"]
    # 这里只需要确保样式
    code = fix_styles(code)
    
    return code

def fix_styles(code):
    """统一修复样式定义"""
    # 如果 style 行中只有 fill 但没有 color，添加 color:#fff
    lines = code.split('\n')
    fixed_lines = []
    
    for line in lines:
        if line.strip().startswith('style ') and 'fill:' in line:
            if 'color:' not in line:
                # 在 stroke 之前插入 color:#fff
                line = line.replace(',stroke:', ',color:#fff,stroke:')
        fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)

def fix_erdiagram(code):
    """修复实体关系图"""
    # erDiagram 中花括号是语法的一部分，不需要修复
    code = fix_styles(code)
    return code

def fix_quadrant_chart(code):
    """修复象限图"""
    # quadrantChart 中的加粗标记通常在标题中
    # 移除标题中的加粗
    code = re.sub(r'quadrant-\d+\s+\*\*([^*\n]+)\*\*', r'quadrant-\1', code)
    code = fix_styles(code)
    return code

def fix_timeline(code):
    """修复时间线"""
    # timeline 中的 title 和 section 支持加粗
    # 但某些渲染器可能有问题，所以移除
    code = re.sub(r'title\s+\*\*([^*\n]+)\*\*', r'title \1', code)
    code = re.sub(r'section\s+\*\*([^*\n]+)\*\*', r'section \1', code)
    code = fix_styles(code)
    return code

def fix_mermaid_code_advanced(code):
    """高级修复函数"""
    lines = code.strip().split('\n')
    if not lines:
        return code
    
    first_line = lines[0].strip()
    
    # 根据图表类型应用不同的修复策略
    if first_line.startswith('sequenceDiagram'):
        return fix_sequence_diagram(code)
    elif first_line.startswith('mindmap'):
        return fix_mindmap(code)
    elif first_line.startswith('graph') or first_line.startswith('flowchart'):
        return fix_graph_flowchart(code)
    elif first_line.startswith('erDiagram'):
        return fix_erdiagram(code)
    elif first_line.startswith('quadrantChart'):
        return fix_quadrant_chart(code)
    elif first_line.startswith('timeline'):
        return fix_timeline(code)
    else:
        # 其他图表类型，只修复样式
        return fix_styles(code)

def fix_file_advanced(filepath):
    """高级修复文件"""
    print(f"\n高级修复: {filepath.name}")
    print("=" * 60)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # 提取并修复所有 mermaid 代码块
    pattern = r'(```mermaid\n)(.*?)(```)'
    
    def replace_mermaid(match):
        prefix = match.group(1)
        code = match.group(2)
        suffix = match.group(3)
        
        fixed_code = fix_mermaid_code_advanced(code)
        return prefix + fixed_code + suffix
    
    fixed_content = re.sub(pattern, replace_mermaid, content, flags=re.DOTALL)
    
    if fixed_content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(fixed_content)
        
        # 统计改动
        changes = len([i for i in range(len(original_content)) 
                      if i < len(fixed_content) and 
                      original_content[i:i+1] != fixed_content[i:i+1]])
        
        print(f"  ✅ 已修复 ({changes} 字符改动)")
        return True
    else:
        print(f"  ℹ️  无需修复")
        return False

def main():
    """主函数"""
    vdocs_dir = Path(__file__).parent
    md_files = sorted(vdocs_dir.glob("*.md"))
    
    # 排除某些文件
    md_files = [f for f in md_files if '总结' not in f.name and 'README' not in f.name]
    
    print("=" * 60)
    print("Mermaid 高级修复工具")
    print("=" * 60)
    
    fixed_count = 0
    for md_file in md_files:
        if fix_file_advanced(md_file):
            fixed_count += 1
    
    print("\n" + "=" * 60)
    print(f"高级修复完成: {fixed_count}/{len(md_files)} 个文件被修改")
    print("=" * 60)
    print("\n提示: 运行 python3 check_mermaid.py 验证修复结果")

if __name__ == "__main__":
    main()


