import streamlit as st
import time

# 页面配置
st.set_page_config(
    page_title="编程学习助手 | C++ & Python",
    page_icon="📚",
    layout="wide"
)

# 自定义CSS - 淡蓝色渐变背景
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #e3f2fd 0%, #bbdef5 50%, #90caf9 100%);
    }
    
    .main-header {
        background: linear-gradient(120deg, #1976d2 0%, #0b5e9e 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.15);
    }
    
    .main-header h1 {
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
    }
    
    .main-header p {
        font-size: 1.2rem;
        opacity: 0.95;
    }
    
    .card {
        background: white;
        border-radius: 20px;
        padding: 1.8rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
        border: 1px solid #e0e4e8;
    }
    
    .card h3 {
        font-size: 1.6rem;
        color: #1a2c3e;
        margin-bottom: 1rem;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: rgba(25, 118, 210, 0.1);
        border-radius: 12px;
        padding: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.7rem 1.8rem;
        font-weight: 600;
        font-size: 1rem;
        color: #1a2c3e !important;
        background: rgba(25, 118, 210, 0.15);
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(25, 118, 210, 0.3);
        transform: scale(1.02);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(120deg, #1976d2 0%, #0b5e9e 100%);
        color: white !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        transform: scale(1.05);
    }
    
    .stButton > button {
        background: linear-gradient(120deg, #1976d2 0%, #0b5e9e 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.7rem 1.8rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 5px 15px rgba(25,118,210,0.3);
    }
    
    .footer {
        text-align: center;
        padding: 2rem;
        color: #1a2c3e;
        border-top: 1px solid #e2e8f0;
        margin-top: 2rem;
    }
    
    p, li, .stMarkdown {
        font-size: 1rem;
        line-height: 1.6;
        color: #1a2c3e;
    }
    
    h1 {
        font-size: 2.5rem !important;
        color: #1a2c3e !important;
    }
    
    h2 {
        font-size: 2rem !important;
        color: #1a2c3e !important;
    }
    
    h3 {
        font-size: 1.6rem !important;
        color: #1a2c3e !important;
    }
    
    .streamlit-expanderHeader {
        font-size: 1.1rem;
        font-weight: 600;
        color: #1976d2;
    }
</style>
""", unsafe_allow_html=True)

# ==================== 增强版代码分析函数 ====================
def analyze_code(code, lang, requirement):
    """真正有用的代码分析函数"""
    if not code:
        return "请输入代码"
    
    lines = code.split('\n')
    line_count = len(lines)
    char_count = len(code)
    
    issues = []
    suggestions = []
    fixed_code = []
    
    if lang == "python":
        # Python 检查
        in_function = False
        has_return = False
        
        for i, line in enumerate(lines, 1):
            # 检查 print 语法
            if "print " in line and "print(" not in line:
                issues.append(f"第{i}行：使用了Python 2的print语法")
                suggestions.append(f"改为 print({line.split('print')[1].strip()})")
                fixed_line = line.replace("print ", "print(") + ")"
                fixed_code.append(fixed_line)
            # 检查裸 except
            elif "except:" in line and "except Exception" not in line:
                issues.append(f"第{i}行：裸except会捕获所有异常，可能隐藏错误")
                suggestions.append("改为 except Exception as e:")
                fixed_code.append(line.replace("except:", "except Exception as e:"))
            # 检查 main 函数
            elif "def main" in line:
                in_function = True
            elif "return" in line and in_function:
                has_return = True
            else:
                fixed_code.append(line)
        
        # 检查 main 函数
        if "if __name__" not in code and "def main" not in code:
            suggestions.append("建议添加程序入口：if __name__ == '__main__':")
        
        # 检查缩进
        for i, line in enumerate(lines, 1):
            if line and line[0] == ' ' and len(line) - len(line.lstrip()) > 0:
                indent = len(line) - len(line.lstrip())
                if indent % 4 != 0:
                    issues.append(f"第{i}行：缩进不是4的倍数（当前{indent}空格）")
                    suggestions.append("Python 推荐使用4空格缩进")
                    break
        
        # 检查是否有 return
        if in_function and not has_return and "return" not in code:
            suggestions.append("函数没有返回值，如果需要返回值请添加 return")
            
    elif lang == "c++":
        # C++ 检查
        has_main = False
        has_return = False
        has_include = False
        using_std = False
        
        for i, line in enumerate(lines, 1):
            # 检查 main 函数
            if "int main" in line or "void main" in line:
                has_main = True
            # 检查 return 0
            if "return 0" in line:
                has_return = True
            # 检查头文件
            if "#include" in line:
                has_include = True
            # 检查 using namespace std
            if "using namespace std" in line:
                using_std = True
            # 检查 cout/cin 用法
            if ("cout" in line or "cin" in line) and not using_std and "std::" not in line:
                issues.append(f"第{i}行：使用了 cout/cin 但没有 std:: 或 using namespace std")
                suggestions.append("添加 using namespace std; 或使用 std::cout")
            # 检查内存泄漏
            if "new " in line and "delete" not in "".join(lines[i:]):
                issues.append(f"第{i}行：使用了 new 但未找到对应的 delete")
                suggestions.append("使用智能指针或在析构函数中释放内存")
            # 检查数组越界风险
            if "[" in line and "]" in line and "vector" not in line:
                suggestions.append("考虑使用 std::vector 代替原生数组，更安全")
        
        if not has_main:
            issues.append("❌ 缺少 main 函数！C++程序必须有一个 main 函数")
            suggestions.append("添加：\nint main() {\n    // 你的代码\n    return 0;\n}")
        elif not has_return:
            suggestions.append("建议在 main 函数末尾添加 return 0;")
        
        if not has_include:
            suggestions.append("缺少头文件，根据需要添加 #include <iostream> 等")
    
    # 生成分析结果
    result = f"""## 📊 分析结果

### 📈 代码统计
- **代码行数**: {line_count} 行
- **字符数**: {char_count} 个
- **语言**: {'Python' if lang == 'python' else 'C++'}

"""
    
    if issues:
        result += "### ❌ 发现的问题\n\n"
        for issue in issues:
            result += f"- {issue}\n"
        result += "\n"
    
    if suggestions:
        result += "### 💡 优化建议\n\n"
        for sugg in suggestions:
            result += f"- {sugg}\n"
        result += "\n"
    
    if not issues and not suggestions:
        result += "### ✅ 代码看起来不错！\n\n"
        result += "没有发现明显的问题。\n\n"
    
    # 提供改进后的代码示例
    if fixed_code and lang == "python":
        result += "### 📝 改进后的代码\n\n"
        result += "```python\n"
        result += "\n".join(fixed_code)
        result += "\n```\n"
    
    elif lang == "c++" and not has_main:
        result += "### 📝 改进示例\n\n"
        result += "```cpp\n"
        result += "#include <iostream>\n\n"
        result += "int main() {\n"
        for line in lines:
            result += f"    {line}\n"
        result += "    return 0;\n"
        result += "}\n"
        result += "```\n"
    
    return result

# ==================== 知识库数据 ====================
KNOWLEDGE_BASE = {
    "STL容器": {
        "vector": {
            "name": "vector - 动态数组",
            "description": "vector 是 C++ 中最常用的容器，类似于 Python 的 list。在内存中连续存储，支持随机访问。",
            "complexity": {"随机访问": "O(1)", "尾部插入": "O(1)", "中间插入": "O(n)"},
            "use_cases": ["频繁随机访问", "尾部添加元素", "动态大小"],
            "cpp_code": "vector<int> v = {1,2,3};\nv.push_back(4);\ncout << v[0];",
            "python_code": "v = [1,2,3]\nv.append(4)\nprint(v[0])"
        },
        "map": {
            "name": "map - 有序字典",
            "description": "map 存储键值对，键唯一且自动排序。",
            "complexity": {"插入": "O(log n)", "查找": "O(log n)"},
            "use_cases": ["键值对存储", "统计频率", "字典查找"],
            "cpp_code": "map<string,int> m;\nm[\"key\"] = 100;\nauto it = m.find(\"key\");",
            "python_code": "m = {}\nm['key'] = 100\nvalue = m.get('key')"
        },
        "stack": {
            "name": "stack - 栈",
            "description": "后进先出（LIFO）的数据结构。",
            "complexity": {"push": "O(1)", "pop": "O(1)", "top": "O(1)"},
            "use_cases": ["函数调用", "括号匹配", "撤销操作"],
            "cpp_code": "stack<int> s;\ns.push(1);\ns.pop();\nint top = s.top();",
            "python_code": "s = []\ns.append(1)\ns.pop()\ntop = s[-1]"
        },
        "queue": {
            "name": "queue - 队列",
            "description": "先进先出（FIFO）的数据结构。",
            "complexity": {"push": "O(1)", "pop": "O(1)", "front": "O(1)"},
            "use_cases": ["任务调度", "BFS搜索", "消息队列"],
            "cpp_code": "queue<int> q;\nq.push(1);\nq.pop();\nint front = q.front();",
            "python_code": "from collections import deque\nq = deque()\nq.append(1)\nq.popleft()"
        },
        "set": {
            "name": "set - 集合",
            "description": "存储唯一元素，自动排序。",
            "complexity": {"插入": "O(log n)", "查找": "O(log n)"},
            "use_cases": ["去重", "集合运算", "快速查找"],
            "cpp_code": "set<int> s = {1,2,3};\ns.insert(4);\nif(s.find(2)!=s.end())",
            "python_code": "s = {1,2,3}\ns.add(4)\nif 2 in s"
        }
    },
    "数据结构": {
        "数组": {
            "name": "数组 (Array)",
            "description": "连续内存存储，通过索引访问。",
            "complexity": {"访问": "O(1)", "插入/删除": "O(n)"},
            "use_cases": ["固定大小数据", "矩阵运算"],
            "cpp_code": "int arr[5] = {1,2,3,4,5};\ncout << arr[0];",
            "python_code": "arr = [1,2,3,4,5]\nprint(arr[0])"
        },
        "链表": {
            "name": "链表 (Linked List)",
            "description": "节点通过指针连接，内存不连续。",
            "complexity": {"头部插入": "O(1)", "查找": "O(n)"},
            "use_cases": ["频繁插入删除", "实现栈和队列"],
            "cpp_code": "struct Node{int val; Node* next;};",
            "python_code": "class Node:\n    def __init__(self,val):\n        self.val=val\n        self.next=None"
        },
        "二叉树": {
            "name": "二叉树 (Binary Tree)",
            "description": "每个节点最多有两个子节点。",
            "complexity": {"查找": "O(log n)平衡", "遍历": "O(n)"},
            "use_cases": ["二叉搜索树", "堆", "表达式树"],
            "cpp_code": "struct TreeNode{int val; TreeNode *left,*right;};",
            "python_code": "class TreeNode:\n    def __init__(self,val=0):\n        self.val=val\n        self.left=None\n        self.right=None"
        }
    }
}

# ==================== 主界面 ====================
st.markdown("""
<div class="main-header">
    <h1>📚 编程学习助手</h1>
    <p>C++ & Python | 代码分析 | 知识学习</p>
    <p>输入代码，自动检测问题并给出优化建议</p>
</div>
""", unsafe_allow_html=True)

# 侧边栏
with st.sidebar:
    st.markdown("### 📖 使用说明")
    st.markdown("""
    **代码解析**
    1. 粘贴代码或上传文件
    2. 选择编程语言
    3. 点击分析按钮
    
    **知识学习**
    1. 选择STL容器或数据结构
    2. 查看说明和代码示例
    """)
    st.markdown("---")
    st.markdown("### 🎯 支持的功能")
    st.markdown("""
    - ✅ 语法错误检测
    - ✅ 内存泄漏检查
    - ✅ 代码风格建议
    - ✅ STL容器详解
    - ✅ 数据结构图解
    """)

# 主内容
tab1, tab2 = st.tabs(["💻 代码解析助手", "📖 知识学习中心"])

# 代码解析板块
with tab1:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### 📝 代码输入区")
        
        code_content = st.text_area(
            "",
            height=400,
            placeholder="""粘贴你的代码...

例如 C++:
#include <iostream>
using namespace std;
int main() {
    cout << "Hello" << endl;
    return 0;
}

或 Python:
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
print(fibonacci(10))"""
        )
        
        language = st.selectbox(
            "🔧 编程语言",
            ["python", "c++"],
            format_func=lambda x: "🐍 Python" if x == "python" else "⚙️ C++"
        )
        
        requirement = st.text_input(
            "💬 你的具体要求（可选）",
            placeholder="例如：优化性能、检查错误、改进代码风格..."
        )
        
        analyze_btn = st.button("🔍 开始分析", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### 📊 分析结果")
        
        if analyze_btn and code_content:
            with st.spinner("🔍 正在分析代码..."):
                time.sleep(0.5)
                result = analyze_code(code_content, language, requirement)
                st.markdown(result)
        elif analyze_btn and not code_content:
            st.warning("⚠️ 请先输入代码")
        else:
            st.info("👈 在左侧输入代码，点击「开始分析」")
        st.markdown('</div>', unsafe_allow_html=True)

# 知识学习板块
with tab2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("### 📚 知识库")
    
    search = st.text_input("🔍 搜索知识点", placeholder="输入 vector、栈、map...")
    
    col1, col2 = st.columns(2)
    
    with col1:
        topic_type = st.selectbox("选择类型", ["STL容器", "数据结构"])
    
    if topic_type == "STL容器":
        topics = list(KNOWLEDGE_BASE["STL容器"].keys())
    else:
        topics = list(KNOWLEDGE_BASE["数据结构"].keys())
    
    if search:
        topics = [t for t in topics if search.lower() in t.lower()]
    
    for topic in topics:
        data = KNOWLEDGE_BASE[topic_type][topic]
        with st.expander(f"📖 {data['name']}", expanded=False):
            st.markdown(f"**描述**: {data['description']}")
            
            if "complexity" in data:
                st.markdown("**时间复杂度**")
                cols = st.columns(len(data["complexity"]))
                for i, (op, comp) in enumerate(data["complexity"].items()):
                    with cols[i]:
                        st.markdown(f"- {op}: `{comp}`")
            
            if "use_cases" in data:
                st.markdown("**使用场景**")
                for case in data["use_cases"]:
                    st.markdown(f"- {case}")
            
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**C++ 示例**")
                st.code(data["cpp_code"], language="cpp")
            with c2:
                st.markdown("**Python 示例**")
                st.code(data["python_code"], language="python")
    
    st.markdown('</div>', unsafe_allow_html=True)

# 页脚
st.markdown("""
<div class="footer">
    <p>🎓 编程学习助手 | 支持C++和Python</p>
</div>
""", unsafe_allow_html=True)