# Lab 17 — Multi-Memory Agent với LangGraph

**Sinh viên:** Nguyễn Lê Trung — Cao học Kỹ sư Chuyên sâu  
**Model:** google/gemma-3-1b (LM Studio local)  
**Stack:** LangGraph · ChromaDB · OpenAI-compatible API

---

## Kiến trúc

```
User Input
    │
    ▼
[retrieve_memory]  ← short-term + profile + episodic + semantic
    │
    ▼
[call_llm]         ← inject 4 memory sections vào system prompt
    │
    ▼
[save_memory]      ← rule-based extract profile facts + LLM-based episode save
    │
    ▼
Agent Reply
```

### 4 Memory Backends

| Type | Backend | File |
|------|---------|------|
| Short-term | Sliding window deque (20 msgs) | in-memory |
| Long-term Profile | JSON key-value store | `profile_store.json` |
| Episodic | JSON log + keyword search | `episodic_store.json` |
| Semantic | ChromaDB vector store (all-MiniLM-L6-v2) | `./chroma_db/` |

---

## Yêu cầu

- Python 3.10+
- [LM Studio](https://lmstudio.ai) đang chạy với model loaded, server bật tại `http://127.0.0.1:1234`

---

## Cài đặt

```bash
# 1. Tạo và activate virtual environment
python -m venv venv
source venv/Scripts/activate        # Windows Git Bash
# hoặc: venv\Scripts\activate.bat  # Windows CMD

# 2. Nâng pip (bắt buộc — pip cũ không resolve được langgraph)
python -m pip install --upgrade pip

# 3. Cài dependencies
pip install -r requirements.txt
```

> Lần đầu chạy, ChromaDB sẽ tự download embedding model `all-MiniLM-L6-v2` (~80MB). Cần internet.

---

## Đổi model trong LM Studio

Chỉ cần load model khác trong LM Studio, **không cần sửa code** nếu model cùng server port.  
Nếu muốn đổi model ID trong code, sửa dòng này trong [agent.py](agent.py):

```python
LMS_MODEL = "google/gemma-3-1b"   # ← đổi thành model ID mới
```

Model ID lấy từ tab **API Usage** bên phải trong LM Studio (ví dụ: `lmstudio-community/Meta-Llama-3-8B-Instruct-GGUF`).

---

## Chạy demo

```bash
# Activate venv trước
source venv/Scripts/activate

# Chạy demo: seed knowledge, test conflict handling, multi-turn conversation
python demo.py
```

**Output mong đợi:**
```
[Seeded] Semantic memory OK.

[TEST] Conflict handling — dị ứng
Profile sau conflict test: {'allergy': 'đậu nành', ...}
allergy = đậu nành | Pass: True

=== Demo multi-turn với memory ===
User: Xin chào! Tên tôi là gì?
Agent: Trung.
...
```

---

## Chạy benchmark

```bash
python benchmark_runner.py
```

Chạy 10 multi-turn conversations, so sánh **no-memory vs with-memory**, ghi kết quả vào `BENCHMARK.md`.

**Lưu ý:** Mỗi lần chạy sẽ ghi đè `BENCHMARK.md` với kết quả mới từ LLM.

---

## Graph flow demo

```python
# In ra cấu trúc graph nodes và edges
from agent import graph

print("=== LangGraph Nodes ===")
for node in graph.nodes:
    print(f"  • {node}")

print("\n=== LangGraph Edges ===")
for src, dst in graph.edges:
    print(f"  {src} → {dst}")
```

Output:
```
=== LangGraph Nodes ===
  • retrieve_memory
  • call_llm
  • save_memory

=== LangGraph Edges ===
  retrieve_memory → call_llm
  call_llm → save_memory
  save_memory → __end__
```

Xem token usage thật từ LM Studio:

```python
from agent import chat_with_usage

reply, usage = chat_with_usage("Tên tôi là gì?")
print(reply)
print(f"Prompt tokens : {usage['prompt_tokens']}")
print(f"Completion    : {usage['completion_tokens']}")
print(f"Total         : {usage['total_tokens']}")
```

---

## Chat tương tác

```python
# Trong Python shell hoặc notebook
from agent import chat, update_profile, add_knowledge, add_episode

# Seed profile
update_profile("name", "Trung")
update_profile("preferred_language", "Python")

# Thêm knowledge
add_knowledge("docker_tip", "Trong Docker Compose dùng tên service làm hostname.")

# Chat
reply = chat("Tên tôi là gì?")
print(reply)  # → Trung
```

---

## Cấu trúc files

```
lab17/
├── agent.py              # LangGraph graph + 3 nodes
├── memory_backends.py    # 4 memory backend classes
├── demo.py               # Demo + conflict handling test
├── benchmark_runner.py   # Benchmark 10 conversations
├── BENCHMARK.md          # Kết quả benchmark (tự generate)
├── REFLECTION.md         # Privacy & limitations analysis
├── requirements.txt
├── profile_store.json    # (tự tạo khi chạy)
├── episodic_store.json   # (tự tạo khi chạy)
└── chroma_db/            # (tự tạo khi chạy)
```

---

## Reset state

```bash
# Xóa toàn bộ memory để bắt đầu lại sạch
rm -f profile_store.json episodic_store.json
rm -rf chroma_db/
```
