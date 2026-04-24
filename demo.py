"""
Demo script: chạy thủ công để kiểm tra agent + seeding dữ liệu.
Chạy: python demo.py
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from agent import chat, add_knowledge, update_profile, add_episode, profile_mem

# ---------------------------------------------------------------------------
# Seed semantic memory (FAQ / knowledge base)
# ---------------------------------------------------------------------------
KNOWLEDGE = [
    ("docker_service_name",
     "Trong Docker Compose, các service giao tiếp với nhau qua tên service (service name), "
     "không phải localhost. Ví dụ: service 'db' thì dùng host='db'."),
    ("python_venv",
     "Tạo virtual environment Python: python -m venv .venv. "
     "Kích hoạt: .venv\\Scripts\\activate (Windows) hoặc source .venv/bin/activate (Linux/Mac)."),
    ("git_rebase",
     "git rebase origin/main dùng để tích hợp thay đổi từ main vào nhánh hiện tại, "
     "giữ lịch sử commit gọn hơn merge."),
    ("langgraph_state",
     "LangGraph StateGraph dùng TypedDict làm state. Mỗi node nhận state, trả về dict để merge. "
     "Dùng Annotated[list, operator.add] cho list append."),
    ("allergy_note",
     "Dị ứng thực phẩm phổ biến: đậu phộng, hải sản, sữa bò, đậu nành, gluten. "
     "Luôn kiểm tra nhãn thành phần trước khi dùng."),
]

def seed_knowledge():
    from agent import add_knowledge
    for doc_id, text in KNOWLEDGE:
        add_knowledge(doc_id, text)
    print("[Seeded] Semantic memory OK.")


# ---------------------------------------------------------------------------
# Multi-turn conversation helper
# ---------------------------------------------------------------------------
def run_conversation(turns: list[str], label: str = "") -> list[str]:
    if label:
        print(f"\n{'='*60}")
        print(f"  {label}")
        print('='*60)
    replies = []
    for msg in turns:
        print(f"\nUser: {msg}")
        reply = chat(msg)
        print(f"Agent: {reply}")
        replies.append(reply)
    return replies


# ---------------------------------------------------------------------------
# Conflict handling test
# ---------------------------------------------------------------------------
def test_conflict():
    print("\n[TEST] Conflict handling — dị ứng")
    chat("Tôi dị ứng sữa bò.")
    chat("À nhầm, tôi dị ứng đậu nành chứ không phải sữa bò.")
    profile = profile_mem.get_all()
    print(f"Profile sau conflict test: {profile}")
    allergy = profile.get("allergy") or profile.get("dị ứng") or "(không tìm thấy)"
    expected_ok = "đậu nành" in str(allergy).lower()
    print(f"allergy = {allergy} | Pass: {expected_ok}")


if __name__ == "__main__":
    seed_knowledge()

    # Warm-up: seed một vài profile facts
    update_profile("name", "Trung")
    update_profile("role", "sinh viên kỹ thuật phần mềm")
    update_profile("language", "Vietnamese")

    # Seed một episode mẫu
    add_episode(
        task="Debug lỗi kết nối PostgreSQL trong Docker",
        outcome="Dùng tên service 'db' thay vì 'localhost', lỗi đã được giải quyết.",
        context="docker-compose, python, psycopg2"
    )

    test_conflict()

    run_conversation([
        "Xin chào! Tên tôi là gì?",
        "Tôi có dị ứng gì không?",
        "Tôi từng gặp lỗi gì khi dùng Docker không?",
        "Làm thế nào để connect tới DB trong Docker Compose?",
        "Tôi học ngành gì?",
    ], label="Demo multi-turn với memory")
