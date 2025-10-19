from __future__ import annotations
from typing import List, Optional, Tuple, Dict, Any
from collections import deque

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ================= App Config =================
st.set_page_config(
    page_title="DSA Lab Simulator (COMP 20039) — Stepwise",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIMARY = "#1666C0"
MUTED = "#6B7280"
ACCENT = "#F59E0B"
OK = "#10B981"
ERR = "#EF4444"

def badge(text: str, color: str = PRIMARY):
    st.markdown(
        f"<span style='background:{color}; color:white; padding:3px 8px; border-radius:12px; font-size:0.8rem;'>{text}</span>",
        unsafe_allow_html=True
    )

def hr(): st.markdown("<hr style='border:1px solid #eaeaea;'>", unsafe_allow_html=True)

def page_title(title: str, subtitle: str = ""):
    st.markdown(f"<h2 style='margin-bottom:0'>{title}</h2>", unsafe_allow_html=True)
    if subtitle:
        st.markdown(f"<p style='color:{MUTED}; margin-top:4px'>{subtitle}</p>", unsafe_allow_html=True)

# ================= Utilities =================
def parse_int_list(s: str) -> List[int]:
    if not s.strip():
        return []
    parts = [p.strip() for p in s.replace(",", " ").split()]
    out = []
    for p in parts:
        if p:
            out.append(int(p))
    return out

def array_capsules(arr: List[int], highlights: List[int] = None, label: str = ""):
    """Render array as clickable-looking capsules with highlighted indices."""
    if highlights is None: highlights = []
    spans = []
    for i, v in enumerate(arr):
        bg = "#EEE"
        fg = "#111"
        if i in highlights:
            bg = ACCENT
            fg = "white"
        spans.append(
            f"<span style='display:inline-block; min-width:36px; text-align:center; "
            f"padding:6px 10px; margin:4px; border-radius:8px; background:{bg}; color:{fg};'>"
            f"{v}<br><small style='opacity:0.8'>[{i}]</small></span>"
        )
    if label:
        st.markdown(f"<div style='margin:6px 0; color:{MUTED}'>{label}</div>", unsafe_allow_html=True)
    st.markdown("".join(spans), unsafe_allow_html=True)

def stepper_ui(steps: List[Dict[str, Any]], key: str):
    """Generic step viewer: slider + Next; render array + explanation."""
    if not steps:
        st.warning("No steps generated.")
        return

    if f"{key}_idx" not in st.session_state:
        st.session_state[f"{key}_idx"] = 0

    max_idx = len(steps) - 1
    colA, colB, colC = st.columns([6, 1, 1])
    with colA:
        idx = st.slider("Step", 0, max_idx, st.session_state[f"{key}_idx"], key=f"{key}_slider")
    with colB:
        if st.button("Next ▶", key=f"{key}_next"):
            st.session_state[f"{key}_idx"] = min(st.session_state[f"{key}_idx"] + 1, max_idx)
            idx = st.session_state[f"{key}_idx"]
    with colC:
        if st.button("⟲ Reset", key=f"{key}_reset"):
            st.session_state[f"{key}_idx"] = 0
            idx = 0

    st.session_state[f"{key}_idx"] = idx
    step = steps[idx]
    array_capsules(step["array"], step.get("highlight", []), label=f"Array after step {idx}/{max_idx}")
    st.info(step["explain"])

# ================= Algorithms (return steps) =================
def steps_bubble(arr: List[int]) -> List[Dict[str, Any]]:
    a = arr[:]
    steps = [{"array": a[:], "highlight": [], "explain": "Initial array"}]
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            # Before compare
            steps.append({"array": a[:], "highlight": [j, j+1], "explain": f"Compare a[{j}] and a[{j+1}]"})
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                steps.append({"array": a[:], "highlight": [j, j+1], "explain": f"Swap a[{j}] and a[{j+1}] (since left > right)"})
        steps.append({"array": a[:], "highlight": [n-1-i], "explain": f"End of pass {i+1}: largest element settled at index {n-1-i}"})
        if not swapped:
            steps.append({"array": a[:], "highlight": [], "explain": "No swaps this pass → array already sorted. Stop."})
            break
    steps.append({"array": a[:], "highlight": [], "explain": "Sorted (Bubble Sort)"})
    return steps

def steps_selection(arr: List[int]) -> List[Dict[str, Any]]:
    a = arr[:]
    steps = [{"array": a[:], "highlight": [], "explain": "Initial array"}]
    n = len(a)
    for i in range(n):
        min_idx = i
        steps.append({"array": a[:], "highlight": [i], "explain": f"Start selecting min for position {i}"})
        for j in range(i + 1, n):
            steps.append({"array": a[:], "highlight": [min_idx, j], "explain": f"Compare current min a[{min_idx}] with a[{j}]"})
            if a[j] < a[min_idx]:
                min_idx = j
                steps.append({"array": a[:], "highlight": [min_idx], "explain": f"New min at index {min_idx}"})
        a[i], a[min_idx] = a[min_idx], a[i]
        steps.append({"array": a[:], "highlight": [i], "explain": f"Place min at position {i}"})
    steps.append({"array": a[:], "highlight": [], "explain": "Sorted (Selection Sort)"})
    return steps

def steps_insertion(arr: List[int]) -> List[Dict[str, Any]]:
    a = arr[:]
    steps = [{"array": a[:], "highlight": [], "explain": "Initial array"}]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        steps.append({"array": a[:], "highlight": [i], "explain": f"Take key=a[{i}]={key}"})
        while j >= 0 and a[j] > key:
            steps.append({"array": a[:], "highlight": [j, j+1], "explain": f"a[{j}]={a[j]} > key={key} → shift right"})
            a[j + 1] = a[j]
            steps.append({"array": a[:], "highlight": [j+1], "explain": f"After shift"})
            j -= 1
        a[j + 1] = key
        steps.append({"array": a[:], "highlight": [j+1], "explain": f"Insert key at index {j+1}"})
    steps.append({"array": a[:], "highlight": [], "explain": "Sorted (Insertion Sort)"})
    return steps

def steps_shell(arr: List[int]) -> List[Dict[str, Any]]:
    a = arr[:]
    steps = [{"array": a[:], "highlight": [], "explain": "Initial array"}]
    n = len(a)
    gap = n // 2
    while gap > 0:
        steps.append({"array": a[:], "highlight": [], "explain": f"Gap = {gap}"})
        for i in range(gap, n):
            temp = a[i]
            j = i
            steps.append({"array": a[:], "highlight": [i], "explain": f"Insert a[{i}]={temp} in gap-sorted order"})
            while j >= gap and a[j - gap] > temp:
                steps.append({"array": a[:], "highlight": [j, j-gap], "explain": f"a[{j-gap}]={a[j-gap]} > {temp} → shift right"})
                a[j] = a[j - gap]
                j -= gap
                steps.append({"array": a[:], "highlight": [j], "explain": "After shift"})
            a[j] = temp
            steps.append({"array": a[:], "highlight": [j], "explain": f"Place {temp} at index {j}"})
        gap //= 2
    steps.append({"array": a[:], "highlight": [], "explain": "Sorted (Shell Sort)"})
    return steps

def steps_reverse(arr: List[int]) -> List[Dict[str, Any]]:
    a = arr[:]
    steps = [{"array": a[:], "highlight": [], "explain": "Initial array"}]
    i, j = 0, len(a) - 1
    while i < j:
        steps.append({"array": a[:], "highlight": [i, j], "explain": f"Swap a[{i}] and a[{j}]"})
        a[i], a[j] = a[j], a[i]
        i += 1; j -= 1
        steps.append({"array": a[:], "highlight": [i-1, j+1], "explain": "After swap"})
    steps.append({"array": a[:], "highlight": [], "explain": "Reversed"})
    return steps

def steps_linear_search(arr: List[int], target: int) -> List[Dict[str, Any]]:
    steps = [{"array": arr[:], "highlight": [], "explain": f"Search for {target}"}]
    for i, x in enumerate(arr):
        steps.append({"array": arr[:], "highlight": [i], "explain": f"Check a[{i}]={x}"})
        if x == target:
            steps.append({"array": arr[:], "highlight": [i], "explain": f"Found at index {i}"})
            return steps
    steps.append({"array": arr[:], "highlight": [], "explain": "Not found → return -1"})
    return steps

def steps_binary_search(arr: List[int], target: int) -> List[Dict[str, Any]]:
    steps = [{"array": arr[:], "highlight": [], "explain": f"Binary search for {target} (sorted required)"}]
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        steps.append({"array": arr[:], "highlight": [lo, mid, hi], "explain": f"lo={lo}, mid={mid}, hi={hi}"})
        if arr[mid] == target:
            steps.append({"array": arr[:], "highlight": [mid], "explain": f"Found at index {mid}"})
            return steps
        elif arr[mid] < target:
            steps.append({"array": arr[:], "highlight": [mid], "explain": f"a[{mid}]={arr[mid]} < {target} → move right"})
            lo = mid + 1
        else:
            steps.append({"array": arr[:], "highlight": [mid], "explain": f"a[{mid}]={arr[mid]} > {target} → move left"})
            hi = mid - 1
    steps.append({"array": arr[:], "highlight": [], "explain": "Not found → return -1"})
    return steps

def steps_merge_two_sorted(a: List[int], b: List[int]) -> List[Dict[str, Any]]:
    i = j = 0
    out: List[int] = []
    steps = [{"array": out[:], "highlight": [], "explain": f"Start merge of A={a} and B={b}"}]
    while i < len(a) and j < len(b):
        steps.append({"array": out + a[i:] + b[j:], "highlight": [len(out)], "explain": f"Compare A[{i}]={a[i]} and B[{j}]={b[j]}"})
        if a[i] <= b[j]:
            out.append(a[i]); i += 1
            steps.append({"array": out + a[i:] + b[j:], "highlight": [len(out)-1], "explain": f"Append A value"})
        else:
            out.append(b[j]); j += 1
            steps.append({"array": out + a[i:] + b[j:], "highlight": [len(out)-1], "explain": f"Append B value"})
    while i < len(a):
        out.append(a[i]); i += 1
        steps.append({"array": out + a[i:] + b[j:], "highlight": [len(out)-1], "explain": f"Drain A → append {out[-1]}"})
    while j < len(b):
        out.append(b[j]); j += 1
        steps.append({"array": out + a[i:] + b[j:], "highlight": [len(out)-1], "explain": f"Drain B → append {out[-1]}"})
    steps.append({"array": out[:], "highlight": [], "explain": f"Merged result: {out}"})
    return steps

# ========= Basic non-step algorithms for other tasks =========
def max_value(arr: List[int]) -> int:
    if not arr: raise ValueError("Empty list")
    m = arr[0]
    for x in arr[1:]:
        if x > m: m = x
    return m

def min_value(arr: List[int]) -> int:
    if not arr: raise ValueError("Empty list")
    m = arr[0]
    for x in arr[1:]:
        if x < m: m = x
    return m

# ================= Linked Lists (simple previews) =================
class SLLNode:
    def __init__(self, data: int, nxt: Optional['SLLNode']=None):
        self.data = data; self.next = nxt

def sll_from_list(values: List[int]) -> Optional[SLLNode]:
    head = None
    for v in reversed(values):
        head = SLLNode(v, head)
    return head

def sll_traverse(head: Optional[SLLNode]) -> List[int]:
    out, cur = [], head
    while cur:
        out.append(cur.data); cur = cur.next
    return out

def sll_append(head: Optional[SLLNode], value: int) -> SLLNode:
    node = SLLNode(value)
    if head is None: return node
    cur = head
    while cur.next: cur = cur.next
    cur.next = node
    return head

def sll_insert(head: Optional[SLLNode], index: int, value: int) -> SLLNode:
    if index < 0: raise IndexError("Negative index")
    dummy = SLLNode(0, head); prev = dummy
    for _ in range(index):
        if prev.next is None: raise IndexError("Index out of range")
        prev = prev.next
    node = SLLNode(value, prev.next); prev.next = node
    return dummy.next

def sll_delete(head: Optional[SLLNode], value: int) -> Optional[SLLNode]:
    dummy = SLLNode(0, head); prev, cur = dummy, head
    while cur:
        if cur.data == value:
            prev.next = cur.next; break
        prev, cur = cur, cur.next
    return dummy.next

class DLLNode:
    def __init__(self, data: int, prev: Optional['DLLNode']=None, nxt: Optional['DLLNode']=None):
        self.data = data; self.prev = prev; self.next = nxt

def dll_from_list(values: List[int]) -> Optional[DLLNode]:
    head = None; prev = None
    for v in values:
        node = DLLNode(v, prev, None)
        if prev: prev.next = node
        if head is None: head = node
        prev = node
    return head

def dll_traverse_forward(head: Optional[DLLNode]) -> Tuple[List[int], Optional[DLLNode]]:
    out = []; cur = head; tail = None
    while cur:
        out.append(cur.data); tail = cur; cur = cur.next
    return out, tail

def dll_traverse_backward(tail: Optional[DLLNode]) -> List[int]:
    out = []; cur = tail
    while cur:
        out.append(cur.data); cur = cur.prev
    return out

def dll_append(head: Optional[DLLNode], value: int) -> DLLNode:
    node = DLLNode(value)
    if head is None: return node
    cur = head
    while cur.next: cur = cur.next
    cur.next = node; node.prev = cur
    return head

def dll_insert(head: Optional[DLLNode], index: int, value: int) -> DLLNode:
    if index < 0: raise IndexError("Negative index")
    if head is None and index == 0: return DLLNode(value)
    if head is None: raise IndexError("Index out of range")
    if index == 0:
        node = DLLNode(value, None, head); head.prev = node; return node
    cur = head
    for _ in range(index - 1):
        if cur.next is None: raise IndexError("Index out of range")
        cur = cur.next
    node = DLLNode(value, cur, cur.next)
    if cur.next: cur.next.prev = node
    cur.next = node
    return head

def dll_delete(head: Optional[DLLNode], value: int) -> Optional[DLLNode]:
    if head is None: return None
    cur = head
    while cur:
        if cur.data == value:
            if cur.prev: cur.prev.next = cur.next
            else: head = cur.next
            if cur.next: cur.next.prev = cur.prev
            break
        cur = cur.next
    return head

class CLLNode:
    def __init__(self, data: int, nxt: Optional['CLLNode']=None):
        self.data = data; self.next = nxt if nxt is not None else self

def cll_from_list(values: List[int]) -> Optional[CLLNode]:
    if not values: return None
    head = CLLNode(values[0]); cur = head
    for v in values[1:]:
        node = CLLNode(v, head); cur.next = node; cur = node
    return head

def cll_traverse(head: Optional[CLLNode], limit: Optional[int]=None) -> List[int]:
    if head is None: return []
    out = []; cur = head; count = 0
    while True:
        out.append(cur.data); cur = cur.next; count += 1
        if cur is head or (limit and count >= limit): break
    return out

def cll_insert_after(head: Optional[CLLNode], index: int, value: int) -> CLLNode:
    if head is None: return CLLNode(value)
    cur = head
    for _ in range(index): cur = cur.next
    node = CLLNode(value, cur.next); cur.next = node
    return head

def cll_delete(head: Optional[CLLNode], value: int) -> Optional[CLLNode]:
    if head is None: return None
    if head.data == value:
        if head.next is head: return None
        tail = head
        while tail.next is not head: tail = tail.next
        tail.next = head.next; return head.next
    prev, cur = head, head.next
    while cur is not head:
        if cur.data == value:
            prev.next = cur.next; break
        prev, cur = cur, cur.next
    return head

class CDLLNode:
    def __init__(self, data: int):
        self.data = data; self.prev = self; self.next = self

def cdll_from_list(values: List[int]) -> Optional[CDLLNode]:
    if not values: return None
    head = CDLLNode(values[0]); tail = head
    for v in values[1:]:
        node = CDLLNode(v)
        node.prev = tail; node.next = head
        tail.next = node; head.prev = node
        tail = node
    return head

def cdll_traverse(head: Optional[CDLLNode], limit: Optional[int]=None) -> List[int]:
    if head is None: return []
    out = []; cur = head; count = 0
    while True:
        out.append(cur.data); cur = cur.next; count += 1
        if cur is head or (limit and count >= limit): break
    return out

def cdll_insert_after(head: Optional[CDLLNode], index: int, value: int) -> CDLLNode:
    if head is None: return CDLLNode(value)
    cur = head
    for _ in range(index): cur = cur.next
    node = CDLLNode(value)
    node.prev = cur; node.next = cur.next
    cur.next.prev = node; cur.next = node
    return head

def cdll_delete(head: Optional[CDLLNode], value: int) -> Optional[CDLLNode]:
    if head is None: return None
    cur = head
    while True:
        if cur.data == value:
            if cur.next is cur: return None
            cur.prev.next = cur.next; cur.next.prev = cur.prev
            if cur is head: head = cur.next
            break
        cur = cur.next
        if cur is head: break
    return head

# ================= Queue & Stack =================
class Queue:
    def __init__(self): self.d = deque()
    def enqueue(self, x): self.d.append(x)
    def dequeue(self):
        if not self.d: raise IndexError("dequeue from empty queue")
        return self.d.popleft()
    def __repr__(self): return f"Queue({list(self.d)})"

class Stack:
    def __init__(self): self.a: List[int] = []
    def push(self, x): self.a.append(x)
    def pop(self):
        if not self.a: raise IndexError("pop from empty stack")
        return self.a.pop()
    def peek(self): return self.a[-1] if self.a else None
    def __repr__(self): return f"Stack({self.a})"

# ================= Sidebar =================
with st.sidebar:
    st.image("https://static.streamlit.io/examples/dice.jpg",
             caption="Practice Lab Session — COMP 20039",
             width='stretch')
    st.markdown("### Choose a Topic")

    program = st.selectbox(
        "Programs",
        [
            "🏷️ Home",

            "1. Linear Table Definition",
            "2. Maximum Value",
            "3. Bubble Sorting Algorithm (stepwise)",
            "4. Minimum Value",
            "5. Select Sorting Algorithm (stepwise)",
            "6. Linear Table Append",
            "7. Linear Table Insert",
            "8. Linear Table Delete",
            "9. Insert Sorting Algorithm (stepwise)",
            "10. Reverse Array (stepwise)",
            "11. Linear Table Search (stepwise)",
            "12. Dichotomy Binary Search (stepwise)",
            "13. Shell Sorting (stepwise)",

            "14.1 SLL Create & Traverse",
            "14.2 SLL Add Node",
            "14.3 SLL Insert Node",
            "14.4 SLL Delete Node",

            "15.1 DLL Create & Traverse",
            "15.2 DLL Add Node",
            "15.3 DLL Insert Node",
            "15.4 DLL Delete Node",

            "16.1 CLL (Singly) Init & Traverse",
            "16.2 CLL (Singly) Insert Node",
            "16.3 CLL (Singly) Delete Node",

            "17.1 C-DLL Init & Traverse",
            "17.2 C-DLL Insert Node",
            "17.3 C-DLL Delete Node",

            "18. Queue",
            "19. Stack",
            "20. Recursive Algorithm (Factorial)",
            "21. Two-way Merge Algorithm (stepwise)",
        ],
        index=0,
    )
    hr()
    st.caption("Enter arrays as comma/space-separated integers, e.g., `10, 3, 7, 2`.")
    st.caption("All tables/buttons stretch to the container width.")

# ================= Pages =================
def home():
    page_title("DSA Lab Simulator — Stepwise", "Watch each iteration with explanations.")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("#### Arrays & Searches")
        st.write("Create, append, insert, delete; linear & binary search; reverse.")
        badge("Core")
    with c2:
        st.markdown("#### Sorting (Stepwise)")
        st.write("Bubble, Selection, Insertion, Shell, Merge with step-by-step views.")
        badge("Sorting")
    with c3:
        st.markdown("#### Linked Lists")
        st.write("SLL, DLL, Circular SLL/DLL — basic operations.")
        badge("Linked Lists")
    hr()
    st.info("Pick a topic from the sidebar, click **Run Simulation**, then use the slider/Next to follow each iteration.")

def run_gate(key: str, description: str) -> bool:
    st.markdown(
        f"<div style='padding:10px 14px; background:#F9FAFB; border:1px solid #E5E7EB; border-radius:12px; margin-bottom:10px;'>{description}</div>",
        unsafe_allow_html=True
    )
    c1, c2 = st.columns([1, 4])
    with c1: started = st.button("▶ Run Simulation", key=f"run_{key}")
    with c2: st.caption("Initialize the simulated environment and UI.")
    st.divider()
    return started

# ---- Non-step basics
def page_linear_table_definition():
    page_title("1. Linear Table Definition", "Define a list from input.")
    started = run_gate("p1", "Create a linear table (Python list) from user input.")
    if not started and "p1" not in st.session_state: st.stop()
    st.session_state["p1"] = True
    arr = parse_int_list(st.text_input("Enter elements", "3, 7, 2, 9, 5"))
    array_capsules(arr, [], "Linear Table")
    st.success(f"Linear Table: {arr}")

def page_max():
    page_title("2. Maximum Value", "Scan to find max element.")
    started = run_gate("p2", "Compute the maximum of a list.")
    if not started and "p2" not in st.session_state: st.stop()
    st.session_state["p2"] = True
    arr = parse_int_list(st.text_input("Enter elements", "3,7,2,9,5"))
    if st.button("Compute Max"):
        try:
            m = max_value(arr)
            array_capsules(arr, [arr.index(m)], "Max highlighted")
            st.success(f"Max = {m}")
        except Exception as e:
            st.error(str(e))

def page_min():
    page_title("4. Minimum Value", "Scan to find min element.")
    started = run_gate("p4", "Compute the minimum of a list.")
    if not started and "p4" not in st.session_state: st.stop()
    st.session_state["p4"] = True
    arr = parse_int_list(st.text_input("Enter elements", "3,7,2,9,5"))
    if st.button("Compute Min"):
        try:
            m = min_value(arr)
            array_capsules(arr, [arr.index(m)], "Min highlighted")
            st.success(f"Min = {m}")
        except Exception as e:
            st.error(str(e))

def page_append():
    page_title("6. Linear Table Append", "Append value to the end.")
    started = run_gate("p6", "Append an element to the linear table.")
    if not started and "p6" not in st.session_state: st.stop()
    st.session_state["p6"] = True
    arr = parse_int_list(st.text_input("Enter elements", "1,2,3"))
    val = st.number_input("Value to append", value=9, step=1)
    if st.button("Append"):
        a = arr[:] + [int(val)]
        array_capsules(a, [len(a)-1], "After append (new tail highlighted)")
        st.success(f"After append: {a}")

def page_insert():
    page_title("7. Linear Table Insert", "Insert at index (0-based).")
    started = run_gate("p7", "Insert a value at a given index.")
    if not started and "p7" not in st.session_state: st.stop()
    st.session_state["p7"] = True
    arr = parse_int_list(st.text_input("Enter elements", "1,2,4,5"))
    idx = st.number_input("Index", value=2, step=1, min_value=0)
    val = st.number_input("Value", value=3, step=1)
    if st.button("Insert"):
        try:
            if idx > len(arr): raise IndexError("Index out of range")
            a = arr[:]; a.insert(int(idx), int(val))
            array_capsules(a, [int(idx)], "After insert (inserted index highlighted)")
            st.success(f"After insert: {a}")
        except Exception as e:
            st.error(str(e))

def page_delete():
    page_title("8. Linear Table Delete", "Delete first occurrence of a value.")
    started = run_gate("p8", "Remove the first matching value if present.")
    if not started and "p8" not in st.session_state: st.stop()
    st.session_state["p8"] = True
    arr = parse_int_list(st.text_input("Enter elements", "1,2,3,2,4"))
    val = st.number_input("Value to delete", value=2, step=1)
    if st.button("Delete"):
        a = arr[:]
        if int(val) in a:
            idx = a.index(int(val))
            a.remove(int(val))
            array_capsules(a, [], f"Deleted first '{val}' (was at index {idx})")
        else:
            array_capsules(a, [], "Value not present; array unchanged")
        st.success(f"After delete: {a}")

# ---- Stepwise pages
def page_bubble():
    page_title("3. Bubble Sorting Algorithm (stepwise)", "Stable O(n²) — show each compare/swap.")
    started = run_gate("p3", "Follow each pass; swaps and settled tails are highlighted.")
    if not started and "p3" not in st.session_state: st.stop()
    st.session_state["p3"] = True
    arr = parse_int_list(st.text_input("Enter elements", "5,1,4,2,8"))
    if st.button("Generate Steps"):
        st.session_state["p3_steps"] = steps_bubble(arr)
    if "p3_steps" in st.session_state:
        stepper_ui(st.session_state["p3_steps"], "p3steps")

def page_selection():
    page_title("5. Select Sorting Algorithm (stepwise)", "Pick min and place at front each pass.")
    started = run_gate("p5", "Watch min selection and placement per iteration.")
    if not started and "p5" not in st.session_state: st.stop()
    st.session_state["p5"] = True
    arr = parse_int_list(st.text_input("Enter elements", "64,25,12,22,11"))
    if st.button("Generate Steps"):
        st.session_state["p5_steps"] = steps_selection(arr)
    if "p5_steps" in st.session_state:
        stepper_ui(st.session_state["p5_steps"], "p5steps")

def page_insertion():
    page_title("9. Insert Sorting Algorithm (stepwise)", "Insert each key into the sorted left partition.")
    started = run_gate("p9", "View shifts and final placement of each key.")
    if not started and "p9" not in st.session_state: st.stop()
    st.session_state["p9"] = True
    arr = parse_int_list(st.text_input("Enter elements", "12,11,13,5,6"))
    if st.button("Generate Steps"):
        st.session_state["p9_steps"] = steps_insertion(arr)
    if "p9_steps" in st.session_state:
        stepper_ui(st.session_state["p9_steps"], "p9steps")

def page_reverse():
    page_title("10. Reverse Array (stepwise)", "Swap from ends towards center.")
    started = run_gate("p10", "Each swap is shown with highlights.")
    if not started and "p10" not in st.session_state: st.stop()
    st.session_state["p10"] = True
    arr = parse_int_list(st.text_input("Enter elements", "1,2,3,4,5"))
    if st.button("Generate Steps"):
        st.session_state["p10_steps"] = steps_reverse(arr)
    if "p10_steps" in st.session_state:
        stepper_ui(st.session_state["p10_steps"], "p10steps")

def page_linear_search_step():
    page_title("11. Linear Table Search (stepwise)", "Check each index left-to-right.")
    started = run_gate("p11", "Highlights current index; stops on match.")
    if not started and "p11" not in st.session_state: st.stop()
    st.session_state["p11"] = True
    arr = parse_int_list(st.text_input("Enter elements", "3,5,2,4,9"))
    target = st.number_input("Target", value=4, step=1)
    if st.button("Generate Steps"):
        st.session_state["p11_steps"] = steps_linear_search(arr, int(target))
    if "p11_steps" in st.session_state:
        stepper_ui(st.session_state["p11_steps"], "p11steps")

def page_binary_search_step():
    page_title("12. Dichotomy Binary Search (stepwise)", "Use lo/mid/hi to narrow the range.")
    started = run_gate("p12", "Requires sorted input; highlights lo, mid, hi each iteration.")
    if not started and "p12" not in st.session_state: st.stop()
    st.session_state["p12"] = True
    arr = parse_int_list(st.text_input("Enter sorted elements", "1,3,5,7,9,11"))
    target = st.number_input("Target", value=7, step=1)
    if st.button("Generate Steps"):
        st.session_state["p12_steps"] = steps_binary_search(arr, int(target))
    if "p12_steps" in st.session_state:
        stepper_ui(st.session_state["p12_steps"], "p12steps")

def page_shell_step():
    page_title("13. Shell Sorting (stepwise)", "Gap-based h-sorts shrinking to 1.")
    started = run_gate("p13", "Shows gap, shifts, and placements.")
    if not started and "p13" not in st.session_state: st.stop()
    st.session_state["p13"] = True
    arr = parse_int_list(st.text_input("Enter elements", "12,34,54,2,3"))
    if st.button("Generate Steps"):
        st.session_state["p13_steps"] = steps_shell(arr)
    if "p13_steps" in st.session_state:
        stepper_ui(st.session_state["p13_steps"], "p13steps")

# ---- Linked lists (simple previews, not stepwise pointers)
def page_sll_create(): 
    page_title("14.1 SLL Create & Traverse", "Build and traverse SLL.")
    started = run_gate("p141", "Create a singly linked list and list its elements.")
    if not started and "p141" not in st.session_state: st.stop()
    st.session_state["p141"] = True
    arr = parse_int_list(st.text_input("Enter elements", "1,2,3,4"))
    head = sll_from_list(arr)
    array_capsules(sll_traverse(head), [], "Traversal")

def page_sll_add():
    page_title("14.2 SLL Add Node", "Append a node at tail.")
    started = run_gate("p142", "Append and traverse.")
    if not started and "p142" not in st.session_state: st.stop()
    st.session_state["p142"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,3"))
    val = st.number_input("Value to append", value=4, step=1)
    head = sll_from_list(arr); head = sll_append(head, int(val))
    array_capsules(sll_traverse(head), [], "After append")

def page_sll_insert():
    page_title("14.3 SLL Insert Node", "Insert value at index.")
    started = run_gate("p143", "Insert and traverse.")
    if not started and "p143" not in st.session_state: st.stop()
    st.session_state["p143"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,4"))
    idx = st.number_input("Index", value=2, step=1, min_value=0)
    val = st.number_input("Value", value=3, step=1)
    try:
        head = sll_from_list(arr); head = sll_insert(head, int(idx), int(val))
        array_capsules(sll_traverse(head), [int(idx)], "After insert")
    except Exception as e:
        st.error(str(e))

def page_sll_delete():
    page_title("14.4 SLL Delete Node", "Delete first matching value.")
    started = run_gate("p144", "Delete and traverse.")
    if not started and "p144" not in st.session_state: st.stop()
    st.session_state["p144"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,3,2,4"))
    val = st.number_input("Value to delete", value=2, step=1)
    head = sll_from_list(arr); head = sll_delete(head, int(val))
    array_capsules(sll_traverse(head), [], f"After delete {val}")

def page_dll_create():
    page_title("15.1 DLL Create & Traverse", "Forward/backward traversal.")
    started = run_gate("p151", "Build DLL, traverse both ways.")
    if not started and "p151" not in st.session_state: st.stop()
    st.session_state["p151"] = True
    arr = parse_int_list(st.text_input("Enter elements", "1,2,3,4"))
    head = dll_from_list(arr); fwd, tail = dll_traverse_forward(head)
    bwd = dll_traverse_backward(tail)
    array_capsules(fwd, [], "Forward"); array_capsules(bwd, [], "Backward")

def page_dll_add():
    page_title("15.2 DLL Add Node", "Append at tail; forward traversal.")
    started = run_gate("p152", "Append and traverse.")
    if not started and "p152" not in st.session_state: st.stop()
    st.session_state["p152"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,3"))
    val = st.number_input("Value to append", value=4, step=1)
    head = dll_from_list(arr); head = dll_append(head, int(val))
    array_capsules(dll_traverse_forward(head)[0], [], "After append (forward)")

def page_dll_insert():
    page_title("15.3 DLL Insert Node", "Insert at index; forward traversal.")
    started = run_gate("p153", "Insert and traverse.")
    if not started and "p153" not in st.session_state: st.stop()
    st.session_state["p153"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,4"))
    idx = st.number_input("Index", value=2, step=1, min_value=0)
    val = st.number_input("Value", value=3, step=1)
    try:
        head = dll_from_list(arr); head = dll_insert(head, int(idx), int(val))
        array_capsules(dll_traverse_forward(head)[0], [int(idx)], "After insert (forward)")
    except Exception as e:
        st.error(str(e))

def page_dll_delete():
    page_title("15.4 DLL Delete Node", "Delete by value; forward traversal.")
    started = run_gate("p154", "Delete and traverse.")
    if not started and "p154" not in st.session_state: st.stop()
    st.session_state["p154"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,3,2,4"))
    val = st.number_input("Value to delete", value=2, step=1)
    head = dll_from_list(arr); head = dll_delete(head, int(val))
    array_capsules(dll_traverse_forward(head)[0], [], f"After delete {val} (forward)")

def page_cll_init():
    page_title("16.1 CLL (Singly) Init & Traverse", "Traverse once around.")
    started = run_gate("p161", "Create circular list and traverse once.")
    if not started and "p161" not in st.session_state: st.stop()
    st.session_state["p161"] = True
    arr = parse_int_list(st.text_input("Enter elements", "1,2,3,4"))
    head = cll_from_list(arr)
    array_capsules(cll_traverse(head), [], "One loop traversal")

def page_cll_insert():
    page_title("16.2 CLL (Singly) Insert Node", "Insert after index; one loop traversal.")
    started = run_gate("p162", "Insert and traverse once.")
    if not started and "p162" not in st.session_state: st.stop()
    st.session_state["p162"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,3"))
    idx = st.number_input("Index (after which to insert)", value=1, step=1, min_value=0)
    val = st.number_input("Value", value=99, step=1)
    head = cll_from_list(arr); head = cll_insert_after(head, int(idx), int(val))
    array_capsules(cll_traverse(head), [], "After insert (one loop)")

def page_cll_delete():
    page_title("16.3 CLL (Singly) Delete Node", "Delete by value; one loop traversal.")
    started = run_gate("p163", "Delete and traverse once.")
    if not started and "p163" not in st.session_state: st.stop()
    st.session_state["p163"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,3,2,4"))
    val = st.number_input("Value to delete", value=2, step=1)
    head = cll_from_list(arr); head = cll_delete(head, int(val))
    array_capsules(cll_traverse(head), [], f"After delete {val} (one loop)")

def page_cdll_init():
    page_title("17.1 C-DLL Init & Traverse", "Circular doubly; one loop traversal.")
    started = run_gate("p171", "Create circular doubly list and traverse once.")
    if not started and "p171" not in st.session_state: st.stop()
    st.session_state["p171"] = True
    arr = parse_int_list(st.text_input("Enter elements", "1,2,3,4"))
    head = cdll_from_list(arr)
    array_capsules(cdll_traverse(head), [], "One loop traversal")

def page_cdll_insert():
    page_title("17.2 C-DLL Insert Node", "Insert after index; one loop traversal.")
    started = run_gate("p172", "Insert and traverse once.")
    if not started and "p172" not in st.session_state: st.stop()
    st.session_state["p172"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,3"))
    idx = st.number_input("Index (after which to insert)", value=1, step=1, min_value=0)
    val = st.number_input("Value", value=99, step=1)
    head = cdll_from_list(arr); head = cdll_insert_after(head, int(idx), int(val))
    array_capsules(cdll_traverse(head), [], "After insert (one loop)")

def page_cdll_delete():
    page_title("17.3 C-DLL Delete Node", "Delete by value; one loop traversal.")
    started = run_gate("p173", "Delete and traverse once.")
    if not started and "p173" not in st.session_state: st.stop()
    st.session_state["p173"] = True
    arr = parse_int_list(st.text_input("Starting list", "1,2,3,2,4"))
    val = st.number_input("Value to delete", value=2, step=1)
    head = cdll_from_list(arr); head = cdll_delete(head, int(val))
    array_capsules(cdll_traverse(head), [], f"After delete {val} (one loop)")

def page_queue():
    page_title("18. Queue", "FIFO ticket service.")
    started = run_gate("p18", "Enqueue new tickets; dequeue serves oldest first.")
    if not started and "p18" not in st.session_state: st.stop()
    st.session_state["p18"] = True
    if "queue_obj" not in st.session_state: st.session_state.queue_obj = Queue()
    q = st.session_state.queue_obj
    col1, col2 = st.columns([2,1])
    with col1:
        val = st.text_input("New ticket (string)", "Ticket A")
        if st.button("Enqueue"):
            q.enqueue(val); st.success(f"Enqueued: {val}")
    with col2:
        if st.button("Dequeue"):
            try:
                served = q.dequeue(); st.success(f"Served: {served}")
            except Exception as e: st.error(str(e))
    st.info(f"Queue: {list(q.d)}")

def page_stack():
    page_title("19. Stack", "LIFO operations.")
    started = run_gate("p19", "Push, pop, peek on a stack.")
    if not started and "p19" not in st.session_state: st.stop()
    st.session_state["p19"] = True
    if "stack_obj" not in st.session_state: st.session_state.stack_obj = []
    s: List[int] = st.session_state.stack_obj
    c1, c2, c3 = st.columns(3)
    with c1:
        val = st.number_input("Value to push", value=10, step=1)
        if st.button("Push"):
            s.append(int(val)); st.success(f"Pushed: {val}")
    with c2:
        if st.button("Pop"):
            if s: st.success(f"Popped: {s.pop()}")
            else: st.error("pop from empty stack")
    with c3:
        if st.button("Peek"):
            st.info(f"Top: {s[-1] if s else None}")
    array_capsules(s, [len(s)-1] if s else [], "Current stack (top highlighted)")

def page_factorial():
    page_title("20. Recursive Algorithm (Factorial)", "n! via recursion")
    started = run_gate("p20", "Handles n ≥ 0; raises on negatives.")
    if not started and "p20" not in st.session_state: st.stop()
    st.session_state["p20"] = True
    n = st.number_input("n", value=5, step=1, min_value=0)
    def fact_steps(k: int, depth=0, steps=None):
        if steps is None: steps=[]
        steps.append(f"{'  '*depth}fact({k}) called")
        if k in (0,1):
            steps.append(f"{'  '*depth}return 1")
            return 1, steps
        val, steps = fact_steps(k-1, depth+1, steps)
        steps.append(f"{'  '*depth}return {k}*{val} = {k*val}")
        return k*val, steps
    if st.button("Compute"):
        val, trace = fact_steps(int(n))
        st.code("\n".join(trace))
        st.success(f"{n}! = {val}")

def page_merge_step():
    page_title("21. Two-way Merge Algorithm (stepwise)", "Merge two sorted arrays.")
    started = run_gate("p21", "Watch pointers i/j and how output grows.")
    if not started and "p21" not in st.session_state: st.stop()
    st.session_state["p21"] = True
    a = parse_int_list(st.text_input("Sorted A", "1,3,5,7"))
    b = parse_int_list(st.text_input("Sorted B", "2,4,6,8,9"))
    if st.button("Generate Steps"):
        st.session_state["p21_steps"] = steps_merge_two_sorted(a, b)
    if "p21_steps" in st.session_state:
        stepper_ui(st.session_state["p21_steps"], "p21steps")

# ================= Router =================
routes = {
    "🏷️ Home": home,

    "1. Linear Table Definition": page_linear_table_definition,
    "2. Maximum Value": page_max,
    "3. Bubble Sorting Algorithm (stepwise)": page_bubble,
    "4. Minimum Value": page_min,
    "5. Select Sorting Algorithm (stepwise)": page_selection,
    "6. Linear Table Append": page_append,
    "7. Linear Table Insert": page_insert,
    "8. Linear Table Delete": page_delete,
    "9. Insert Sorting Algorithm (stepwise)": page_insertion,
    "10. Reverse Array (stepwise)": page_reverse,
    "11. Linear Table Search (stepwise)": page_linear_search_step,
    "12. Dichotomy Binary Search (stepwise)": page_binary_search_step,
    "13. Shell Sorting (stepwise)": page_shell_step,

    "14.1 SLL Create & Traverse": page_sll_create,
    "14.2 SLL Add Node": page_sll_add,
    "14.3 SLL Insert Node": page_sll_insert,
    "14.4 SLL Delete Node": page_sll_delete,

    "15.1 DLL Create & Traverse": page_dll_create,
    "15.2 DLL Add Node": page_dll_add,
    "15.3 DLL Insert Node": page_dll_insert,
    "15.4 DLL Delete Node": page_dll_delete,

    "16.1 CLL (Singly) Init & Traverse": page_cll_init,
    "16.2 CLL (Singly) Insert Node": page_cll_insert,
    "16.3 CLL (Singly) Delete Node": page_cll_delete,

    "17.1 C-DLL Init & Traverse": page_cdll_init,
    "17.2 C-DLL Insert Node": page_cdll_insert,
    "17.3 C-DLL Delete Node": page_cdll_delete,

    "18. Queue": page_queue,
    "19. Stack": page_stack,
    "20. Recursive Algorithm (Factorial)": page_factorial,
    "21. Two-way Merge Algorithm (stepwise)": page_merge_step,
}
routes.get(program, home)()
