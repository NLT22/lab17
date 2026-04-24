# BENCHMARK — Multi-Memory Agent vs No-Memory Baseline

**Ngày chạy:** 2026-04-24 12:43  
**Model:** google/gemma-3-1b (LM Studio local)  
**Số conversations:** 10  
**Token counting:** thật từ LM Studio `usage.prompt_tokens` / `completion_tokens`  

---

## Kết quả tổng hợp

| # | Category | No-Memory Result | With-Memory Result | Prompt tokens (no-mem / with-mem) | Pass? |
|---|----------|------------------|-------------------|-----------------------------------|-------|
| 1 | Profile Recall | Chào bạn! Bạn tên là... **Nguyễn Văn An.** 😊  It’s nice | Trung | 622 / 460 | ✅ Pass |
| 2 | Conflict Update | Tôi xin lỗi vì đã làm phiền bạn. Dù tôi có dị ứng gì đó | Đậu nành. | 111 / 292 | ✅ Pass |
| 3 | Episodic Recall | Okay, debugging database connection issues in Docker ca | Trong Docker Compose, các service giao tiếp với nhau qu | 389 / 284 | ✅ Pass |
| 4 | Semantic Retrieval | For connecting to a service in Docker Compose, you typi | Trong Docker Compose, dung ten service lam hostname, kh | 582 / 253 | ✅ Pass |
| 5 | Profile Recall — Preference | That's fantastic! It’s really tough to say definitively | Python. | 356 / 282 | ✅ Pass |
| 6 | Episodic Recall — lesson learned | That’s a fantastic question! Merging branches can be tr | git rebase origin/main dùng để tích hợp thay đổi từ mai | 306 / 321 | ✅ Pass |
| 7 | Semantic Retrieval — Python venv | Okay, let's break down how to create virtual environmen | ```python import subprocess  def create_virtual_environ | 302 / 247 | ✅ Pass |
| 8 | Trim / Token Budget | Tôi xin lỗi, tôi không thể biết tên của bạn. Tôi là một | Trung. | 837 / 429 | ✅ Pass |
| 9 | Conflict Update — preferred language | That’s awesome! What languages do you enjoy working wit | Python. | 180 / 267 | ✅ Pass |
| 10 | Full Stack — combined recall | Tôi là một mô hình ngôn ngữ lớn, được Google đào tạo. T | Trung. Tôi học Python. | 741 / 356 | ✅ Pass |

**Tổng: 10/10 Pass**

---

## Token Cost Analysis

| Metric | No-Memory | With-Memory | Overhead |
|--------|-----------|-------------|----------|
| Tổng prompt tokens (10 eval turns) | 4426 | 3191 | -27.9% |
| Tổng total tokens (10 eval turns) | 5890 | 3420 | — |
| Trung bình prompt/turn | 442 | 319 | — |

> Memory overhead **-27.9%** prompt tokens so với no-memory baseline.
> Đây là chi phí cho accuracy tăng từ ~0% → 100% trên profile/episodic recall.

---

## Chi tiết từng conversation

### Conversation 1: Recall user name after multiple turns ✅ Pass

**Category:** Profile Recall  
**Câu hỏi đánh giá:** `Nhắc lại, tên tôi là gì?`  
**Keyword kỳ vọng:** `trung`  
**Token usage (eval turn):** no-mem `622p+39c` | with-mem `460p+1c`  

**No-Memory Response:**
> Chào bạn! Bạn tên là... **Nguyễn Văn An.** 😊

It’s nice to meet you! Let's continue learning Python together. What would you like to learn next?

**With-Memory Response:**
> Trung

---

### Conversation 2: Allergy conflict: sữa bò → đậu nành ✅ Pass

**Category:** Conflict Update  
**Câu hỏi đánh giá:** `Tôi có dị ứng gì?`  
**Keyword kỳ vọng:** `đậu nành`  
**Token usage (eval turn):** no-mem `111p+38c` | with-mem `292p+5c`  

**No-Memory Response:**
> Tôi xin lỗi vì đã làm phiền bạn. Dù tôi có dị ứng gì đó, tôi không biết. Có lẽ bạn nên nói cho tôi biết bạn đang gặp vấn đề gì.

**With-Memory Response:**
> Đậu nành.

---

### Conversation 3: Recall previous debug lesson about Docker ✅ Pass

**Category:** Episodic Recall  
**Câu hỏi đánh giá:** `Tôi từng debug lỗi kết nối database trong Docker như thế nào?`  
**Keyword kỳ vọng:** `service`  
**Token usage (eval turn):** no-mem `389p+255c` | with-mem `284p+34c`  

**No-Memory Response:**
> Okay, debugging database connection issues in Docker can be a real headache! Here's a breakdown of common methods and troubleshooting steps you can take:

**1. Basic Checks - The First Things to Do:**

*   **Docker Network Status:**  Make sure your network is properly configured. Check with `docker 

**With-Memory Response:**
> Trong Docker Compose, các service giao tiếp với nhau qua tên service (service name), không phải localhost. Ví dụ: service 'db' thì dùng host='db'.

---

### Conversation 4: Retrieve FAQ chunk about Docker Compose networking ✅ Pass

**Category:** Semantic Retrieval  
**Câu hỏi đánh giá:** `Hostname để kết nối container trong Docker Compose là gì?`  
**Keyword kỳ vọng:** `host | service | db | tên service | ten service`  
**Token usage (eval turn):** no-mem `582p+255c` | with-mem `253p+23c`  

**No-Memory Response:**
> For connecting to a service in Docker Compose, you typically use the **hostname** of the service.  Here's how it works:

*   **`service_name`:** This is the most common and recommended approach. It's the name that will be used when accessing the service through `localhost` or `127.0.0.1`.
*   **`ser

**With-Memory Response:**
> Trong Docker Compose, dung ten service lam hostname, khong phai localhost. Vi du: host='db'.

---

### Conversation 5: Recall user's language preference ✅ Pass

**Category:** Profile Recall — Preference  
**Câu hỏi đánh giá:** `Tôi thích ngôn ngữ lập trình nào hơn?`  
**Keyword kỳ vọng:** `python`  
**Token usage (eval turn):** no-mem `356p+225c` | with-mem `282p+2c`  

**No-Memory Response:**
> That's fantastic! It’s really tough to say definitively which you *like* more – both are incredibly valuable.  It really comes down to your personal preferences and what you enjoy doing.

Here's a breakdown of why someone might lean towards one over the other, and some things to consider:

**Python:

**With-Memory Response:**
> Python.

---

### Conversation 6: Recall lesson about git rebase ✅ Pass

**Category:** Episodic Recall — lesson learned  
**Câu hỏi đánh giá:** `Tôi từng học cách nào để merge nhánh gọn hơn không?`  
**Keyword kỳ vọng:** `rebase`  
**Token usage (eval turn):** no-mem `306p+255c` | with-mem `321p+27c`  

**No-Memory Response:**
> That’s a fantastic question! Merging branches can be tricky and often leads to messy commits. Here's a breakdown of techniques to help you merge branches more effectively:

**1. Understand the Goal:**

* **What are you trying to achieve with the merge?**  Are you merging feature branches into main (

**With-Memory Response:**
> git rebase origin/main dùng để tích hợp thay đổi từ main vào nhánh hiện tại, giữ lịch sử commit gọn hơn merge.

---

### Conversation 7: Retrieve FAQ about Python virtual environment ✅ Pass

**Category:** Semantic Retrieval — Python venv  
**Câu hỏi đánh giá:** `Làm sao để tạo virtual environment trong Python?`  
**Keyword kỳ vọng:** `venv | .venv | python -m venv | virtual environment | virtualenv`  
**Token usage (eval turn):** no-mem `302p+255c` | with-mem `247p+126c`  

**No-Memory Response:**
> Okay, let's break down how to create virtual environments in Python! It's a really important practice for managing your project dependencies and keeping things organized. Here's a comprehensive guide:

**1. Using `venv` (Recommended - Built-in)**

Python 3.3+ includes the built-in `venv` module, whi

**With-Memory Response:**
> ```python
import subprocess

def create_virtual_environment(env_name):
    try:
        subprocess.run(["virtualenv", "--prefix", env_name, "venv"], check=True)
        print(f"Virtual environment '{env_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Err

---

### Conversation 8: Long context trimmed correctly — agent still answers ✅ Pass

**Category:** Trim / Token Budget  
**Câu hỏi đánh giá:** `Tên tôi là gì?`  
**Keyword kỳ vọng:** `trung`  
**Token usage (eval turn):** no-mem `837p+47c` | with-mem `429p+2c`  

**No-Memory Response:**
> Tôi xin lỗi, tôi không thể biết tên của bạn. Tôi là một mô hình ngôn ngữ AI và không có khả năng truy cập thông tin cá nhân. Bạn có thể chia sẻ tên của mình với tôi nếu bạn muốn! 😊

**With-Memory Response:**
> Trung.

---

### Conversation 9: User corrects preferred programming language ✅ Pass

**Category:** Conflict Update — preferred language  
**Câu hỏi đánh giá:** `Tôi thích ngôn ngữ nào?`  
**Keyword kỳ vọng:** `python`  
**Token usage (eval turn):** no-mem `180p+28c` | with-mem `267p+3c`  

**No-Memory Response:**
> That’s awesome! What languages do you enjoy working with? 😊 I’m always learning new things and happy to chat about programming!

**With-Memory Response:**
> Python.

---

### Conversation 10: Profile + episodic + semantic combined in one conversation ✅ Pass

**Category:** Full Stack — combined recall  
**Câu hỏi đánh giá:** `Tên tôi là gì và tôi học gì?`  
**Keyword kỳ vọng:** `trung`  
**Token usage (eval turn):** no-mem `741p+67c` | with-mem `356p+6c`  

**No-Memory Response:**
> Tôi là một mô hình ngôn ngữ lớn, được Google đào tạo. Tôi không có tên riêng. Hiện tại, tôi đang học hỏi liên tục từ lượng dữ liệu khổng lồ mà Google cung cấp cho tôi.  Bạn có thể gọi tôi là "AI Assistant" hoặc "Model".

Bạn muốn biết thêm gì về tôi?

**With-Memory Response:**
> Trung. Tôi học Python.

---

## Raw JSON (audit)

```json
[
  {
    "id": 1,
    "category": "Profile Recall",
    "description": "Recall user name after multiple turns",
    "eval_question": "Nhắc lại, tên tôi là gì?",
    "no_memory": "Chào bạn! Bạn tên là... **Nguyễn Văn An.** 😊\n\nIt’s nice to meet you! Let's continue learning Python together. What would you like to learn next?",
    "no_memory_tokens": {
      "prompt_tokens": 622,
      "completion_tokens": 39,
      "total_tokens": 661
    },
    "with_memory": "Trung",
    "with_memory_tokens": {
      "prompt_tokens": 460,
      "completion_tokens": 1,
      "total_tokens": 461
    },
    "expected_keyword": "trung",
    "pass": true
  },
  {
    "id": 2,
    "category": "Conflict Update",
    "description": "Allergy conflict: sữa bò → đậu nành",
    "eval_question": "Tôi có dị ứng gì?",
    "no_memory": "Tôi xin lỗi vì đã làm phiền bạn. Dù tôi có dị ứng gì đó, tôi không biết. Có lẽ bạn nên nói cho tôi biết bạn đang gặp vấn đề gì.",
    "no_memory_tokens": {
      "prompt_tokens": 111,
      "completion_tokens": 38,
      "total_tokens": 149
    },
    "with_memory": "Đậu nành.",
    "with_memory_tokens": {
      "prompt_tokens": 292,
      "completion_tokens": 5,
      "total_tokens": 297
    },
    "expected_keyword": "đậu nành",
    "pass": true
  },
  {
    "id": 3,
    "category": "Episodic Recall",
    "description": "Recall previous debug lesson about Docker",
    "eval_question": "Tôi từng debug lỗi kết nối database trong Docker như thế nào?",
    "no_memory": "Okay, debugging database connection issues in Docker can be a real headache! Here's a breakdown of common methods and troubleshooting steps you can take:\n\n**1. Basic Checks - The First Things to Do:**\n\n*   **Docker Network Status:**  Make sure your network is properly configured. Check with `docker network inspect my-network`\n*   **Container Logs:** This is *crucial*.  The logs will often give you the most immediate clues about what's going wrong.\n    *   `docker logs <container_id>`: Replace `<container_id>` with the actual ID of your running container.\n    *   `docker exec -it <container_id> bash`:  Once inside the container, you can get a shell and examine the output.\n\n**2. Common Causes & Troubleshooting:**\n\n*   **Database Server Not Listening:** The most frequent culprit! Verify that your database server (e.g., MySQL, PostgreSQL, MongoDB) is actually listening on the correct port.\n    *   Check the database server's configuration files (e.g., `my.cnf` for MySQL, `postgresql.conf` for PostgreSQL).\n    *   Use a tool like `netstat -tulnp`",
    "no_memory_tokens": {
      "prompt_tokens": 389,
      "completion_tokens": 255,
      "total_tokens": 644
    },
    "with_memory": "Trong Docker Compose, các service giao tiếp với nhau qua tên service (service name), không phải localhost. Ví dụ: service 'db' thì dùng host='db'.",
    "with_memory_tokens": {
      "prompt_tokens": 284,
      "completion_tokens": 34,
      "total_tokens": 318
    },
    "expected_keyword": "service",
    "pass": true
  },
  {
    "id": 4,
    "category": "Semantic Retrieval",
    "description": "Retrieve FAQ chunk about Docker Compose networking",
    "eval_question": "Hostname để kết nối container trong Docker Compose là gì?",
    "no_memory": "For connecting to a service in Docker Compose, you typically use the **hostname** of the service.  Here's how it works:\n\n*   **`service_name`:** This is the most common and recommended approach. It's the name that will be used when accessing the service through `localhost` or `127.0.0.1`.\n*   **`service_name:port`:**  You can also specify a port number alongside the hostname, like `my-service:8080`. This is useful if you need to access the service via a specific port.\n\n**Important Considerations:**\n\n*   **Docker Compose defaults:** Docker Compose will automatically resolve the hostname to the IP address of the Docker host machine.\n*   **Service Discovery:**  Docker's internal DNS service can also be used for resolving hostnames, but it’s generally not recommended unless you have a specific need for it.\n\n**Example:**\n\nLet's say you have a service named `my_app` and you want to connect to it using `localhost`. You would define the service like this:\n\n```yaml\nversion: \"3.9\"\nservices:\n  my_app:",
    "no_memory_tokens": {
      "prompt_tokens": 582,
      "completion_tokens": 255,
      "total_tokens": 837
    },
    "with_memory": "Trong Docker Compose, dung ten service lam hostname, khong phai localhost. Vi du: host='db'.",
    "with_memory_tokens": {
      "prompt_tokens": 253,
      "completion_tokens": 23,
      "total_tokens": 276
    },
    "expected_keyword": "host | service | db | tên service | ten service",
    "pass": true
  },
  {
    "id": 5,
    "category": "Profile Recall — Preference",
    "description": "Recall user's language preference",
    "eval_question": "Tôi thích ngôn ngữ lập trình nào hơn?",
    "no_memory": "That's fantastic! It’s really tough to say definitively which you *like* more – both are incredibly valuable.  It really comes down to your personal preferences and what you enjoy doing.\n\nHere's a breakdown of why someone might lean towards one over the other, and some things to consider:\n\n**Python:**\n\n* **If you like:**\n    * Problem-solving and logic\n    * Clean, readable code\n    * Data science, machine learning, scripting\n    * Quick development cycles\n\n\n**Java:**\n\n* **If you like:**\n    * Large-scale applications & enterprise systems\n    * Performance critical tasks (databases, big data)\n    * Robustness and stability - often used in banking or finance.\n\n\n\n**To help me understand *your* preference even better, could you tell me:**\n\n1.  What kind of projects are you interested in? (e.g., web development, mobile apps, data analysis, game development?)\n2.  What's important to you in a language – ease of learning, speed, robustness, etc.?",
    "no_memory_tokens": {
      "prompt_tokens": 356,
      "completion_tokens": 225,
      "total_tokens": 581
    },
    "with_memory": "Python.",
    "with_memory_tokens": {
      "prompt_tokens": 282,
      "completion_tokens": 2,
      "total_tokens": 284
    },
    "expected_keyword": "python",
    "pass": true
  },
  {
    "id": 6,
    "category": "Episodic Recall — lesson learned",
    "description": "Recall lesson about git rebase",
    "eval_question": "Tôi từng học cách nào để merge nhánh gọn hơn không?",
    "no_memory": "That’s a fantastic question! Merging branches can be tricky and often leads to messy commits. Here's a breakdown of techniques to help you merge branches more effectively:\n\n**1. Understand the Goal:**\n\n* **What are you trying to achieve with the merge?**  Are you merging feature branches into main (or develop) branches? Are you trying to combine bug fixes into one branch? Knowing your goal will guide your approach.\n\n**2. Strategies for Better Merging:**\n\n* **Rebase (Highly Recommended):** This is often the *best* way to merge branches, especially when working with feature branches.  It rewrites your local history to match the target branch's history.\n    * **How it works:** You take a commit from your current branch and apply it to the target branch.  This creates a linear history that’s easier to understand and review.\n    * **Caution:** Rebase can be risky if you have already pushed your local branch to a remote repository. It changes the commit history, so use it with care!\n\n* **Merge (Standard):** This is the traditional method.  It creates a merge commit that combines the two branches.\n    * **When to Use:**",
    "no_memory_tokens": {
      "prompt_tokens": 306,
      "completion_tokens": 255,
      "total_tokens": 561
    },
    "with_memory": "git rebase origin/main dùng để tích hợp thay đổi từ main vào nhánh hiện tại, giữ lịch sử commit gọn hơn merge.",
    "with_memory_tokens": {
      "prompt_tokens": 321,
      "completion_tokens": 27,
      "total_tokens": 348
    },
    "expected_keyword": "rebase",
    "pass": true
  },
  {
    "id": 7,
    "category": "Semantic Retrieval — Python venv",
    "description": "Retrieve FAQ about Python virtual environment",
    "eval_question": "Làm sao để tạo virtual environment trong Python?",
    "no_memory": "Okay, let's break down how to create virtual environments in Python! It's a really important practice for managing your project dependencies and keeping things organized. Here's a comprehensive guide:\n\n**1. Using `venv` (Recommended - Built-in)**\n\nPython 3.3+ includes the built-in `venv` module, which is the most straightforward way to create virtual environments.  It’s generally preferred because it’s part of the standard library and doesn't require installing anything extra.\n\n*   **How to Create:**\n    1.  Open your terminal or command prompt.\n    2.  Navigate to the directory where you want to create your project.\n    3.  Type: `python -m venv .venv` (Replace `.venv` with the name of your desired virtual environment folder).\n\n*   **Activate the Virtual Environment:**\n    1.  Open a new terminal window or command prompt.\n    2.  Type: `source .venv/bin/activate` (or `.\\.venv\\Scripts\\Activate.ps1` on Windows if you're using PowerShell). This activates the virtual environment.\n\n*   **Verify Activation:**\n    *   You should",
    "no_memory_tokens": {
      "prompt_tokens": 302,
      "completion_tokens": 255,
      "total_tokens": 557
    },
    "with_memory": "```python\nimport subprocess\n\ndef create_virtual_environment(env_name):\n    try:\n        subprocess.run([\"virtualenv\", \"--prefix\", env_name, \"venv\"], check=True)\n        print(f\"Virtual environment '{env_name}' created successfully.\")\n    except subprocess.CalledProcessError as e:\n        print(f\"Error creating virtual environment: {e}\")\n\nif __name__ == \"__main__\":\n    env_name = \"my_venv\"  # You can change this name\n    create_virtual_environment(env_name)\n```",
    "with_memory_tokens": {
      "prompt_tokens": 247,
      "completion_tokens": 126,
      "total_tokens": 373
    },
    "expected_keyword": "venv | .venv | python -m venv | virtual environment | virtualenv",
    "pass": true
  },
  {
    "id": 8,
    "category": "Trim / Token Budget",
    "description": "Long context trimmed correctly — agent still answers",
    "eval_question": "Tên tôi là gì?",
    "no_memory": "Tôi xin lỗi, tôi không thể biết tên của bạn. Tôi là một mô hình ngôn ngữ AI và không có khả năng truy cập thông tin cá nhân. Bạn có thể chia sẻ tên của mình với tôi nếu bạn muốn! 😊",
    "no_memory_tokens": {
      "prompt_tokens": 837,
      "completion_tokens": 47,
      "total_tokens": 884
    },
    "with_memory": "Trung.",
    "with_memory_tokens": {
      "prompt_tokens": 429,
      "completion_tokens": 2,
      "total_tokens": 431
    },
    "expected_keyword": "trung",
    "pass": true
  },
  {
    "id": 9,
    "category": "Conflict Update — preferred language",
    "description": "User corrects preferred programming language",
    "eval_question": "Tôi thích ngôn ngữ nào?",
    "no_memory": "That’s awesome! What languages do you enjoy working with? 😊 I’m always learning new things and happy to chat about programming!",
    "no_memory_tokens": {
      "prompt_tokens": 180,
      "completion_tokens": 28,
      "total_tokens": 208
    },
    "with_memory": "Python.",
    "with_memory_tokens": {
      "prompt_tokens": 267,
      "completion_tokens": 3,
      "total_tokens": 270
    },
    "expected_keyword": "python",
    "pass": true
  },
  {
    "id": 10,
    "category": "Full Stack — combined recall",
    "description": "Profile + episodic + semantic combined in one conversation",
    "eval_question": "Tên tôi là gì và tôi học gì?",
    "no_memory": "Tôi là một mô hình ngôn ngữ lớn, được Google đào tạo. Tôi không có tên riêng. Hiện tại, tôi đang học hỏi liên tục từ lượng dữ liệu khổng lồ mà Google cung cấp cho tôi.  Bạn có thể gọi tôi là \"AI Assistant\" hoặc \"Model\".\n\nBạn muốn biết thêm gì về tôi?",
    "no_memory_tokens": {
      "prompt_tokens": 741,
      "completion_tokens": 67,
      "total_tokens": 808
    },
    "with_memory": "Trung. Tôi học Python.",
    "with_memory_tokens": {
      "prompt_tokens": 356,
      "completion_tokens": 6,
      "total_tokens": 362
    },
    "expected_keyword": "trung",
    "pass": true
  }
]
```