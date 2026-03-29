# -*- coding: utf-8 -*-
import streamlit as st
import time

st.set_page_config(page_title="编程学习助手", page_icon="📚", layout="wide")

# 简化CSS
st.markdown("""
<style>
    .stApp { background: linear-gradient(135deg, #e3f2fd, #bbdef5, #90caf9); }
    .main-header { background: linear-gradient(120deg, #1976d2, #0b5e9e); padding: 2rem; border-radius: 20px; color: white; text-align: center; margin-bottom: 2rem; }
    .card { background: white; border-radius: 20px; padding: 1.8rem; box-shadow: 0 4px 15px rgba(0,0,0,0.1); margin-bottom: 1.5rem; }
    .error-highlight, .warning-highlight, .success-highlight { padding: 0.5rem; margin: 0.5rem 0; font-family: monospace; border-left: 4px solid; }
    .error-highlight { background-color: #fee2e2; border-left-color: #ef4444; }
    .warning-highlight { background-color: #fef3c7; border-left-color: #f59e0b; }
    .success-highlight { background-color: #d1fae5; border-left-color: #10b981; }
    .stButton > button { background: linear-gradient(120deg, #1976d2, #0b5e9e); color: white; border-radius: 12px; font-weight: 600; transition: all 0.3s; }
    .stButton > button:hover { transform: scale(1.02); }
    .footer { text-align: center; padding: 2rem; border-top: 1px solid #e2e8f0; margin-top: 2rem; }
    .code-example { background: #1e293b; color: #e2e8f0; padding: 1rem; border-radius: 12px; font-family: monospace; font-size: 0.85rem; margin: 0.5rem 0; overflow-x: auto; }
</style>
""", unsafe_allow_html=True)

# 中文标点映射（全局复用）
CHINESE_PUNCTUATION = {
    '，': ',', '。': '.', '；': ';', '：': ':', '？': '?', '！': '!',
    '（': '(', '）': ')', '【': '[', '】': ']', '｛': '{', '｝': '}',
    '“': '"', '”': '"', '‘': "'", '’': "'"
}

def check_syntax_errors(code, lang):
    """精简版语法检查"""
    errors, warnings = [], []
    lines = code.split('\n')
    bracket_stack = []
    
    for i, line in enumerate(lines, 1):
        # 1. 中英文符号检查（通用）
        for ch, en in CHINESE_PUNCTUATION.items():
            if ch in line:
                errors.append({'line': i, 'type': '中英文符号混用', 
                              'message': f'第{i}行使用了中文符号"{ch}"，应为"{en}"',
                              'suggestion': f'将"{ch}"替换为"{en}"'})
        
        # 2. 括号匹配检查（通用）
        for char in line:
            if char in '([{':
                bracket_stack.append((char, i))
            elif char in ')]}':
                if bracket_stack:
                    last_char, last_line = bracket_stack.pop()
                    if (char == ')' and last_char != '(') or (char == ']' and last_char != '[') or (char == '}' and last_char != '{'):
                        errors.append({'line': i, 'type': '括号不匹配',
                                      'message': f'第{i}行的"{char}"与第{last_line}行的"{last_char}"不匹配',
                                      'suggestion': '检查括号是否正确配对'})
                else:
                    errors.append({'line': i, 'type': '多余的右括号',
                                  'message': f'第{i}行有多余的右括号"{char}"',
                                  'suggestion': '删除多余的括号'})
        
        # Python 特定检查
        if lang == "python":
            if line and line[0] == ' ':
                indent = len(line) - len(line.lstrip())
                if indent % 4 != 0 and indent > 0:
                    warnings.append({'line': i, 'type': '缩进不规范',
                                    'message': f'第{i}行缩进{indent}个空格，建议使用4的倍数',
                                    'suggestion': '调整为4的倍数个空格'})
            
            keywords = ['if', 'else', 'elif', 'for', 'while', 'def', 'class']
            if any(kw in line for kw in keywords) and not line.rstrip().endswith(':') and '#' not in line and not line.strip().startswith('#'):
                warnings.append({'line': i, 'type': '缺少冒号',
                                'message': f'第{i}行的语句末尾可能缺少冒号":"',
                                'suggestion': '在语句末尾添加":"'})
        
        # C++ 特定检查
        elif lang == "c++":
            line_clean = line.split('//')[0]
            if line_clean.strip() and not line_clean.strip().endswith(';') and \
               not line_clean.strip().endswith(('{', '}', ':', '#')) and not line_clean.strip() == '':
                warnings.append({'line': i, 'type': '缺少分号',
                                'message': f'第{i}行语句末尾可能缺少分号";"',
                                'suggestion': '在语句末尾添加";"'})
    
    return errors, warnings

# 丰富的算法数据（包含代码示例）
ALGORITHMS = {
    "数组与字符串": [
        ("两数之和", "简单", "在数组中找到两个数，使它们的和等于目标值", 
         "使用哈希表存储已遍历的数，时间复杂度O(n)",
         '''def two_sum(nums, target):
    seen = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return [seen[complement], i]
        seen[num] = i
    return []'''),
        
        ("反转字符串", "简单", "反转给定的字符串", 
         "双指针法，交换首尾字符",
         '''def reverse_string(s):
    left, right = 0, len(s) - 1
    while left < right:
        s[left], s[right] = s[right], s[left]
        left += 1
        right -= 1
    return s'''),
        
        ("最长公共前缀", "简单", "查找字符串数组中的最长公共前缀", 
         "纵向扫描，逐列比较字符",
         '''def longest_common_prefix(strs):
    if not strs:
        return ""
    for i in range(len(strs[0])):
        char = strs[0][i]
        for s in strs[1:]:
            if i >= len(s) or s[i] != char:
                return strs[0][:i]
    return strs[0]'''),
        
        ("移动零", "简单", "将数组中的所有0移动到末尾，保持非零元素相对顺序",
         "双指针法，一个指针指向0的位置，一个指针遍历数组",
         '''def move_zeroes(nums):
    j = 0
    for i in range(len(nums)):
        if nums[i] != 0:
            nums[i], nums[j] = nums[j], nums[i]
            j += 1
    return nums'''),
        
        ("盛最多水的容器", "中等", "找出两条线，使得它们与x轴构成的容器盛水最多",
         "双指针法，移动较短的线向中间靠拢",
         '''def max_area(height):
    left, right = 0, len(height) - 1
    max_water = 0
    while left < right:
        width = right - left
        h = min(height[left], height[right])
        max_water = max(max_water, width * h)
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1
    return max_water''')
    ],
    
    "链表": [
        ("反转链表", "简单", "反转一个单链表", 
         "迭代法：使用三个指针prev、curr、next进行反转",
         '''def reverse_list(head):
    prev = None
    curr = head
    while curr:
        next_temp = curr.next
        curr.next = prev
        prev = curr
        curr = next_temp
    return prev'''),
        
        ("合并两个有序链表", "简单", "将两个升序链表合并为一个新链表", 
         "递归或迭代，比较节点值大小",
         '''def merge_two_lists(l1, l2):
    dummy = ListNode(0)
    curr = dummy
    while l1 and l2:
        if l1.val < l2.val:
            curr.next = l1
            l1 = l1.next
        else:
            curr.next = l2
            l2 = l2.next
        curr = curr.next
    curr.next = l1 or l2
    return dummy.next'''),
        
        ("环形链表检测", "简单", "判断链表中是否有环", 
         "快慢指针法，如果快指针追上慢指针则有环",
         '''def has_cycle(head):
    if not head or not head.next:
        return False
    slow = head
    fast = head.next
    while slow != fast:
        if not fast or not fast.next:
            return False
        slow = slow.next
        fast = fast.next.next
    return True'''),
        
        ("删除链表的倒数第N个节点", "中等", "删除链表倒数第N个节点，返回头节点",
         "快慢指针法，快指针先走N步",
         '''def remove_nth_from_end(head, n):
    dummy = ListNode(0)
    dummy.next = head
    fast = slow = dummy
    for _ in range(n + 1):
        fast = fast.next
    while fast:
        slow = slow.next
        fast = fast.next
    slow.next = slow.next.next
    return dummy.next'''),
        
        ("两数相加", "中等", "两个非空链表表示两个非负整数，相加返回新链表",
         "逐位相加，处理进位",
         '''def add_two_numbers(l1, l2):
    dummy = ListNode(0)
    curr = dummy
    carry = 0
    while l1 or l2 or carry:
        val1 = l1.val if l1 else 0
        val2 = l2.val if l2 else 0
        total = val1 + val2 + carry
        carry = total // 10
        curr.next = ListNode(total % 10)
        curr = curr.next
        if l1: l1 = l1.next
        if l2: l2 = l2.next
    return dummy.next''')
    ],
    
    "栈与队列": [
        ("有效的括号", "简单", "判断字符串中的括号是否有效匹配", 
         "使用栈，遇到左括号入栈，右括号则匹配栈顶",
         '''def is_valid(s):
    stack = []
    mapping = {')': '(', ']': '[', '}': '{'}
    for char in s:
        if char in mapping:
            if not stack or stack[-1] != mapping[char]:
                return False
            stack.pop()
        else:
            stack.append(char)
    return not stack'''),
        
        ("用栈实现队列", "简单", "使用栈实现队列的push、pop操作", 
         "使用两个栈，一个用于输入，一个用于输出",
         '''class MyQueue:
    def __init__(self):
        self.in_stack = []
        self.out_stack = []
    
    def push(self, x):
        self.in_stack.append(x)
    
    def pop(self):
        self.peek()
        return self.out_stack.pop()
    
    def peek(self):
        if not self.out_stack:
            while self.in_stack:
                self.out_stack.append(self.in_stack.pop())
        return self.out_stack[-1]
    
    def empty(self):
        return not self.in_stack and not self.out_stack'''),
        
        ("最小栈", "中等", "实现一个能在常数时间内获取最小元素的栈", 
         "使用辅助栈存储当前最小值",
         '''class MinStack:
    def __init__(self):
        self.stack = []
        self.min_stack = []
    
    def push(self, val):
        self.stack.append(val)
        if not self.min_stack or val <= self.min_stack[-1]:
            self.min_stack.append(val)
    
    def pop(self):
        if self.stack.pop() == self.min_stack[-1]:
            self.min_stack.pop()
    
    def top(self):
        return self.stack[-1]
    
    def get_min(self):
        return self.min_stack[-1]'''),
        
        ("每日温度", "中等", "给定温度列表，返回需要等待多少天才能等到更高温度",
         "单调递减栈，存储索引",
         '''def daily_temperatures(temperatures):
    stack = []
    result = [0] * len(temperatures)
    for i, temp in enumerate(temperatures):
        while stack and temp > temperatures[stack[-1]]:
            idx = stack.pop()
            result[idx] = i - idx
        stack.append(i)
    return result'''),
        
        ("逆波兰表达式求值", "中等", "根据逆波兰表示法求表达式的值",
         "使用栈，遇到运算符则弹出两个数字计算",
         '''def eval_rpn(tokens):
    stack = []
    for token in tokens:
        if token in '+-*/':
            b = stack.pop()
            a = stack.pop()
            if token == '+': stack.append(a + b)
            elif token == '-': stack.append(a - b)
            elif token == '*': stack.append(a * b)
            else: stack.append(int(a / b))
        else:
            stack.append(int(token))
    return stack[0]''')
    ],
    
    "二叉树": [
        ("二叉树的中序遍历", "简单", "返回二叉树的中序遍历结果", 
         "递归或迭代，左-根-右顺序",
         '''def inorder_traversal(root):
    result = []
    def dfs(node):
        if not node:
            return
        dfs(node.left)
        result.append(node.val)
        dfs(node.right)
    dfs(root)
    return result'''),
        
        ("二叉树的最大深度", "简单", "求二叉树的最大深度", 
         "递归：max(左子树深度, 右子树深度) + 1",
         '''def max_depth(root):
    if not root:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))'''),
        
        ("验证二叉搜索树", "中等", "判断二叉树是否为有效的二叉搜索树", 
         "中序遍历，检查结果是否递增",
         '''def is_valid_bst(root):
    def inorder(node):
        if not node:
            return []
        return inorder(node.left) + [node.val] + inorder(node.right)
    result = inorder(root)
    return all(result[i] < result[i+1] for i in range(len(result)-1))'''),
        
        ("二叉树的层序遍历", "中等", "从上到下按层输出二叉树节点", 
         "使用队列进行BFS遍历",
         '''def level_order(root):
    if not root:
        return []
    result = []
    queue = [root]
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.pop(0)
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        result.append(level)
    return result'''),
        
        ("对称二叉树", "简单", "判断二叉树是否对称", 
         "递归比较左右子树是否镜像",
         '''def is_symmetric(root):
    def is_mirror(left, right):
        if not left and not right:
            return True
        if not left or not right:
            return False
        return (left.val == right.val and 
                is_mirror(left.left, right.right) and 
                is_mirror(left.right, right.left))
    return is_mirror(root.left, root.right) if root else True''')
    ],
    
    "排序算法": [
        ("快速排序", "中等", "分治法的经典排序算法", 
         "选取基准，将小于基准的放左边，大于的放右边，递归排序",
         '''def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + quick_sort(right)'''),
        
        ("归并排序", "中等", "稳定的排序算法", 
         "分治：将数组分成两半，分别排序，再合并",
         '''def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result'''),
        
        ("冒泡排序", "简单", "相邻元素比较交换", 
         "重复遍历数组，交换相邻逆序元素",
         '''def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr'''),
        
        ("选择排序", "简单", "每次选择最小元素放到已排序序列末尾", 
         "遍历数组，找到最小值并交换",
         '''def selection_sort(arr):
    for i in range(len(arr)):
        min_idx = i
        for j in range(i + 1, len(arr)):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr'''),
        
        ("插入排序", "简单", "构建有序序列，将未排序元素插入到合适位置", 
         "从第二个元素开始，向前插入",
         '''def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr''')
    ],
    
    "动态规划": [
        ("斐波那契数列", "简单", "计算第n个斐波那契数", 
         "dp[n] = dp[n-1] + dp[n-2]",
         '''def fib(n):
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b'''),
        
        ("爬楼梯", "简单", "每次可以爬1或2阶，爬到n阶有多少种方法", 
         "dp[i] = dp[i-1] + dp[i-2]",
         '''def climb_stairs(n):
    if n <= 2:
        return n
    a, b = 1, 2
    for _ in range(3, n + 1):
        a, b = b, a + b
    return b'''),
        
        ("最大子数组和", "简单", "找到具有最大和的连续子数组", 
         "Kadane算法：维护当前子数组和和全局最大值",
         '''def max_subarray(nums):
    max_current = max_global = nums[0]
    for num in nums[1:]:
        max_current = max(num, max_current + num)
        max_global = max(max_global, max_current)
    return max_global'''),
        
        ("打家劫舍", "中等", "不能偷相邻房屋，求能偷到的最大金额", 
         "dp[i] = max(dp[i-1], dp[i-2] + nums[i])",
         '''def rob(nums):
    if not nums:
        return 0
    if len(nums) == 1:
        return nums[0]
    dp = [0] * len(nums)
    dp[0] = nums[0]
    dp[1] = max(nums[0], nums[1])
    for i in range(2, len(nums)):
        dp[i] = max(dp[i-1], dp[i-2] + nums[i])
    return dp[-1]'''),
        
        ("最长递增子序列", "中等", "找到数组中最长的递增子序列长度", 
         "dp[i] = max(dp[j]) + 1，其中nums[i] > nums[j]",
         '''def length_of_lis(nums):
    if not nums:
        return 0
    dp = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[i] > nums[j]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp)''')
    ],
    
    "搜索算法": [
        ("二分查找", "简单", "在有序数组中查找目标值", 
         "每次取中间值比较，缩小搜索范围",
         '''def binary_search(nums, target):
    left, right = 0, len(nums) - 1
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] == target:
            return mid
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1'''),
        
        ("广度优先搜索(BFS)", "中等", "图的层次遍历，最短路径", 
         "使用队列，逐层访问",
         '''from collections import deque
def bfs(graph, start):
    visited = set([start])
    queue = deque([start])
    result = []
    while queue:
        node = queue.popleft()
        result.append(node)
        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return result'''),
        
        ("深度优先搜索(DFS)", "中等", "图的深度优先遍历", 
         "使用栈或递归，深入到底再回溯",
         '''def dfs(graph, start):
    visited = set()
    result = []
    def recursive(node):
        visited.add(node)
        result.append(node)
        for neighbor in graph[node]:
            if neighbor not in visited:
                recursive(neighbor)
    recursive(start)
    return result'''),
        
        ("岛屿数量", "中等", "统计二维网格中岛屿的数量", 
         "DFS或BFS遍历陆地，每次遍历后标记为已访问",
         '''def num_islands(grid):
    if not grid:
        return 0
    def dfs(i, j):
        if i < 0 or i >= len(grid) or j < 0 or j >= len(grid[0]) or grid[i][j] != '1':
            return
        grid[i][j] = '0'
        dfs(i+1, j); dfs(i-1, j); dfs(i, j+1); dfs(i, j-1)
    count = 0
    for i in range(len(grid)):
        for j in range(len(grid[0])):
            if grid[i][j] == '1':
                dfs(i, j)
                count += 1
    return count''')
    ]
}

# 头部
st.markdown("""
<div class="main-header">
    <h1>📚 编程学习助手</h1>
    <p>C++ & Python | 语法检查 | 数据结构与算法学习</p>
    <p>🔍 智能检测中英文符号混用、括号匹配、分号遗漏等常见错误</p>
</div>
""", unsafe_allow_html=True)

# 侧边栏
with st.sidebar:
    st.markdown("### 📖 使用说明\n\n**语法检查**\n1. 粘贴代码\n2. 选择语言\n3. 点击检查\n\n**算法学习**\n切换到「算法学习中心」标签页\n\n**常见错误**\n- ❌ 中英文符号混用\n- ❌ 括号不匹配\n- ❌ 缺少分号/冒号")
    st.markdown("---")
    st.markdown("### 🎯 支持功能\n- ✅ 中英文符号检测\n- ✅ 括号匹配检查\n- ✅ 分号/冒号检查\n- ✅ 7大类算法\n- ✅ 30+算法示例")

# 主内容
tab1, tab2 = st.tabs(["🔍 语法检查助手", "📖 算法学习中心"])

# 语法检查板块
with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        with st.container():
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("### 📝 代码输入区")
            code = st.text_area("", height=450, key="code", 
                               placeholder="粘贴代码...\n\nPython示例:\ndef hello()\n    print('Hello'")
            lang = st.selectbox("🔧 编程语言", ["python", "c++"], 
                               format_func=lambda x: "🐍 Python" if x == "python" else "⚙️ C++")
            check = st.button("🔍 检查语法错误", use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        with st.container():
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("### 📊 检查结果")
            
            if check and code:
                with st.spinner("检查中..."):
                    time.sleep(0.3)
                    errors, warnings = check_syntax_errors(code, lang)
                    
                    if errors:
                        st.error(f"发现 {len(errors)} 个错误")
                        for e in errors:
                            st.markdown(f'<div class="error-highlight"><strong>❌ 错误 (行 {e["line"]})</strong><br>{e["message"]}<br>💡 {e["suggestion"]}</div>', unsafe_allow_html=True)
                    
                    if warnings:
                        st.warning(f"发现 {len(warnings)} 个警告")
                        for w in warnings:
                            st.markdown(f'<div class="warning-highlight"><strong>⚠️ 警告 (行 {w["line"]})</strong><br>{w["message"]}<br>💡 {w["suggestion"]}</div>', unsafe_allow_html=True)
                    
                    if not errors and not warnings:
                        st.markdown('<div class="success-highlight"><strong>✅ 语法检查通过！</strong><br>没有发现语法错误。</div>', unsafe_allow_html=True)
            elif check:
                st.warning("⚠️ 请先输入代码")
            else:
                st.info("👈 输入代码后点击检查")
            st.markdown('</div>', unsafe_allow_html=True)

# 算法学习板块
with tab2:
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### 📚 数据结构与算法学习中心")
        st.markdown("包含 **7大类、30+算法**，每个算法都提供 Python 代码示例")
        st.markdown("---")
        
        category = st.selectbox("选择算法类别", list(ALGORITHMS.keys()))
        st.markdown("---")
        
        # 显示该类别的算法
        for idx, (name, difficulty, desc, solution, code_example) in enumerate(ALGORITHMS[category]):
            icon = "🟢" if difficulty == "简单" else "🟡" if difficulty == "中等" else "🔴"
            with st.expander(f"{name} {icon} {difficulty}", expanded=False):
                st.markdown(f"**📖 问题描述**\n{desc}\n\n**💡 解题思路**\n{solution}")
                st.markdown("**📝 Python 代码示例**")
                st.code(code_example, language="python")
        
        st.info("💡 **学习建议**：先理解算法思想，再动手实现代码，最后分析时间复杂度和空间复杂度")

# 页脚
st.markdown('<div class="footer"><p>🎓 编程学习助手 | 语法检查 + 算法学习 | 支持 C++ 和 Python</p><p>📊 包含数组、链表、栈与队列、二叉树、排序、动态规划、搜索算法</p></div>', unsafe_allow_html=True)
