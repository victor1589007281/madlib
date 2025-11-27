#!/usr/bin/env python3
"""
修复 Mermaid 图表的语法和样式问题
"""
import re
from pathlib import Path

def fix_mermaid_code(code, diagram_type):
    """修复单个mermaid代码块"""
    fixed = code
    
    # 1. 移除节点中的加粗标记 ** （这会导致语法错误）
    # 在节点定义中，将 [**文字**] 改为 ["<b>文字</b>"]
    fixed = re.sub(r'\[\*\*([^*\]]+)\*\*\]', r'["<b>\1</b>"]', fixed)
    
    # 2. 修复样式定义 - 使用更深的背景色，确保在黑色背景下可见
    # 修改填充色为更深的颜色
    color_map = {
        'fill:#e1f5ff': 'fill:#1565c0,color:#fff',  # 蓝色系 - 深蓝背景+白字
        'fill:#e3f2fd': 'fill:#1976d2,color:#fff',  # 蓝色系
        'fill:#f3e5f5': 'fill:#7b1fa2,color:#fff',  # 紫色系 - 深紫背景+白字
        'fill:#fff3e0': 'fill:#e65100,color:#fff',  # 橙色系 - 深橙背景+白字
        'fill:#e8f5e9': 'fill:#388e3c,color:#fff',  # 绿色系 - 深绿背景+白字
        'fill:#fce4ec': 'fill:#c2185b,color:#fff',  # 粉色系 - 深粉背景+白字
        'fill:#f1f8e9': 'fill:#689f38,color:#fff',  # 浅绿系
        'fill:#ffebee': 'fill:#c62828,color:#fff',  # 红色系 - 深红背景+白字
        'fill:#ffcdd2': 'fill:#d32f2f,color:#fff',  # 浅红系
        'fill:#fff9c4': 'fill:#f57f17,color:#fff',  # 黄色系 - 深黄背景+白字
        'fill:#c8e6c9': 'fill:#4caf50,color:#fff',  # 绿色系
        'fill:#e0f2f1': 'fill:#00796b,color:#fff',  # 青色系
        'fill:#a5d6a7': 'fill:#43a047,color:#fff',  # 绿色系
    }
    
    for old_style, new_style in color_map.items():
        fixed = fixed.replace(old_style, new_style)
    
    # 3. 修复特定图表类型的问题
    
    # 修复 graph/flowchart 中的文本格式
    if diagram_type in ['graph', 'flowchart']:
        # 将 A[**文字**] 改为 A["<b>文字</b>"]
        # 但保留简单的标签
        pass
    
    # 4. 确保 style 语句中包含 color 属性
    # 查找所有 style 语句，如果只有 fill 没有 color，添加 color:#fff
    style_pattern = r'(style \w+ fill:[^,\n]+)(,stroke:[^,\n]+)(,stroke-width:[^\n]+)'
    def add_color(match):
        if 'color:' not in match.group(0):
            return match.group(1) + ',color:#fff' + match.group(2) + match.group(3)
        return match.group(0)
    
    fixed = re.sub(style_pattern, add_color, fixed)
    
    # 5. 修复 <br/> 标签（某些渲染器不支持）
    # 将 <br/> 改为 <br>
    fixed = fixed.replace('<br/>', '<br>')
    
    # 6. 移除或修复可能有问题的 HTML 标签
    # 如果节点文本中有未闭合的标签，修复它们
    
    return fixed

def get_diagram_type(code):
    """获取图表类型"""
    first_line = code.strip().split('\n')[0].strip()
    for dtype in ['graph', 'flowchart', 'sequenceDiagram', 'classDiagram',
                  'stateDiagram', 'erDiagram', 'gantt', 'pie', 'journey',
                  'gitGraph', 'mindmap', 'timeline', 'quadrantChart']:
        if first_line.startswith(dtype):
            return dtype
    return 'unknown'

def fix_file(filepath):
    """修复单个文件中的所有 mermaid 代码块"""
    print(f"\n修复文件: {filepath.name}")
    print("=" * 60)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取所有 mermaid 代码块
    pattern = r'(```mermaid\n)(.*?)(```)'
    
    def replace_mermaid(match):
        prefix = match.group(1)
        code = match.group(2)
        suffix = match.group(3)
        
        diagram_type = get_diagram_type(code)
        fixed_code = fix_mermaid_code(code, diagram_type)
        
        return prefix + fixed_code + suffix
    
    fixed_content = re.sub(pattern, replace_mermaid, content, flags=re.DOTALL)
    
    # 统计修改数量
    changes = len(re.findall(r'\*\*', content)) - len(re.findall(r'\*\*', fixed_content))
    
    if fixed_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(fixed_content)
        print(f"  ✅ 已修复，改动: {changes} 处")
        return True
    else:
        print(f"  ℹ️  无需修复")
        return False

def main():
    """主函数"""
    vdocs_dir = Path(__file__).parent
    md_files = sorted(vdocs_dir.glob("*.md"))
    
    # 排除总结文件
    md_files = [f for f in md_files if '总结' not in f.name and 'README' not in f.name]
    
    print("=" * 60)
    print("Mermaid 图表修复工具")
    print("=" * 60)
    
    fixed_count = 0
    for md_file in md_files:
        if fix_file(md_file):
            fixed_count += 1
    
    print("\n" + "=" * 60)
    print(f"修复完成: {fixed_count}/{len(md_files)} 个文件被修改")
    print("=" * 60)

if __name__ == "__main__":
    main()


