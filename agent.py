"""
Multi-Memory Agent — LangGraph skeleton + LM Studio (OpenAI-compatible API).

Architecture:
  retrieve_memory → call_llm → save_memory → END
"""
import re
from typing import TypedDict, Annotated
import operator

# Patterns for rule-based profile extraction from user input (not LLM-generated)
_ALLERGY_RE = re.compile(
    r"(?:dị ứng|allergic to|allergy)\s+([\w\sàáâãèéêìíòóôõùúýăđơư]+?)(?:\s+(?:chứ|không|nhưng|và|,|\.)|[.,!?]|$)",
    re.IGNORECASE | re.UNICODE,
)
_NAME_RE = re.compile(
    r"(?:tên(?:\s+tôi)?(?:\s+là)?|tôi tên|my name is|i(?:'m| am) called)\s+([A-ZÀ-Ỹa-zà-ỹ]+)",
    re.IGNORECASE | re.UNICODE,
)
_AGE_RE = re.compile(r"(?:tôi|i am|i'm|i)\s+(\d+)\s*(?:tuổi|years? old)", re.IGNORECASE)
_LANG_PREF_RE = re.compile(
    r"(?:thích|prefer|like)\s+(python|java|javascript|typescript|go|rust|c\+\+|kotlin|swift)\s+(?:hơn|more|over)",
    re.IGNORECASE,
)

from langgraph.graph import StateGraph, END
from openai import OpenAI

from memory_backends import (
    ShortTermMemory,
    LongTermProfileMemory,
    EpisodicMemory,
    SemanticMemory,
)

# ---------------------------------------------------------------------------
# LM Studio client (OpenAI-compatible)
# ---------------------------------------------------------------------------
LMS_BASE_URL = "http://127.0.0.1:1234/v1"
LMS_MODEL = "google/gemma-3-1b"  # model ID từ LM Studio

lm_client = OpenAI(base_url=LMS_BASE_URL, api_key="lm-studio")

# ---------------------------------------------------------------------------
# Global memory backends (shared across graph invocations)
# ---------------------------------------------------------------------------
short_term = ShortTermMemory(max_turns=10)
profile_mem = LongTermProfileMemory("profile_store.json")
episodic_mem = EpisodicMemory("episodic_store.json")
semantic_mem = SemanticMemory(persist_dir="./chroma_db")

# ---------------------------------------------------------------------------
# LangGraph State
# ---------------------------------------------------------------------------
class MemoryState(TypedDict):
    messages: Annotated[list[dict], operator.add]   # raw conversation turns
    user_input: str                                  # current user message
    user_profile: dict                               # long-term profile facts
    episodes: list[dict]                             # retrieved episodic hits
    semantic_hits: list[str]                         # retrieved semantic chunks
    memory_budget: int                               # token budget from LM Studio usage
    agent_reply: str                                 # final assistant reply
    token_usage: dict                                # prompt/completion/total tokens from LM Studio


# ---------------------------------------------------------------------------
# TOKEN BUDGET — dùng token thật từ LM Studio usage
# ---------------------------------------------------------------------------
TOKEN_BUDGET = 800  # max prompt tokens cho memory sections

def _trim_to_token_budget(text: str, budget: int) -> str:
    """Trim bằng token thật (1 token ≈ 4 chars, proxy nhanh cho multilingual)."""
    if len(text) // 4 <= budget:
        return text
    return text[: budget * 4] + " [trimmed]"


# ---------------------------------------------------------------------------
# NODE 1: retrieve_memory
# ---------------------------------------------------------------------------
def retrieve_memory(state: MemoryState) -> dict:
    query = state["user_input"]

    profile = profile_mem.get_all()
    episodes = episodic_mem.search(query, top_k=3)
    if not episodes:
        episodes = episodic_mem.get_recent(n=2)
    semantic_hits = semantic_mem.search(query, top_k=3)
    recent_messages = short_term.get_recent(n_turns=5)

    return {
        "user_profile": profile,
        "episodes": episodes,
        "semantic_hits": semantic_hits,
        "messages": recent_messages,
        "memory_budget": TOKEN_BUDGET,
        "token_usage": {},
    }


# ---------------------------------------------------------------------------
# NODE 2: call_llm  (prompt injection)
# ---------------------------------------------------------------------------
def call_llm(state: MemoryState) -> dict:
    profile = state["user_profile"]
    episodes = state["episodes"]
    semantic_hits = state["semantic_hits"]
    recent_msgs = state["messages"]
    budget = state["memory_budget"]

    # --- build memory sections, trim theo token budget thật ---
    section_budget = budget // 4  # chia đều 4 sections

    profile_text = "\n".join(f"- {k}: {v}" for k, v in profile.items()) or "(empty)"
    profile_text = _trim_to_token_budget(profile_text, section_budget)

    episode_text = "\n".join(
        f"- [{ep.get('timestamp','')[:10]}] Task: {ep.get('task','')} | Outcome: {ep.get('outcome','')}"
        for ep in episodes
    ) or "(empty)"
    episode_text = _trim_to_token_budget(episode_text, section_budget)

    semantic_text = "\n".join(f"- {s}" for s in semantic_hits) or "(empty)"
    semantic_text = _trim_to_token_budget(semantic_text, section_budget)

    recent_conv = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in recent_msgs
    ) or "(empty)"
    recent_conv = _trim_to_token_budget(recent_conv, section_budget)

    system_prompt = f"""You are a helpful assistant with access to memory. Use the memory facts below to answer. If the answer is in the memory, quote it directly. Be concise. Answer in the same language as the user.

[Profile]
{profile_text}

[Past events]
{episode_text}

[Knowledge base]
{semantic_text}

[Recent conversation]
{recent_conv}

Rule: if Knowledge base contains the answer, use it verbatim. Do not invent facts."""

    # recent_msgs already injected in system prompt — only send current turn to avoid echo
    messages_to_send = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": state["user_input"]},
    ]

    response = lm_client.chat.completions.create(
        model=LMS_MODEL,
        messages=messages_to_send,
        temperature=0.1,
        max_tokens=256,
    )
    reply = response.choices[0].message.content.strip()
    # Strip role prefixes Gemma sometimes echoes back
    reply = re.sub(r"^(ASSISTANT|USER|SYSTEM)\s*:\s*", "", reply, flags=re.IGNORECASE).strip()

    # Lấy token usage thật từ LM Studio response
    usage = response.usage
    token_usage = {
        "prompt_tokens": usage.prompt_tokens if usage else 0,
        "completion_tokens": usage.completion_tokens if usage else 0,
        "total_tokens": usage.total_tokens if usage else 0,
    }

    return {"agent_reply": reply, "token_usage": token_usage}


# ---------------------------------------------------------------------------
# NODE 3: save_memory
# ---------------------------------------------------------------------------
_UPDATE_PROFILE_RE = re.compile(r"\[UPDATE_PROFILE:\s*([^=\]]+)=([^\]]+)\]")
_SAVE_EPISODE_RE = re.compile(r"\[SAVE_EPISODE:\s*task=([^|]+)\|?\s*outcome=([^\]]+)\]")


def _rule_based_profile_extract(user_input: str) -> None:
    """Extract profile facts directly from user input — not LLM-dependent."""
    text = user_input.strip()

    # Name
    m = _NAME_RE.search(text)
    if m:
        profile_mem.set("name", m.group(1).strip())

    # Age
    m = _AGE_RE.search(text)
    if m:
        profile_mem.set("age", m.group(1).strip())

    # Allergy — correction always overwrites; new fact also overwrites (last-write-wins)
    m = _ALLERGY_RE.search(text)
    if m:
        allergy_val = m.group(1).strip().rstrip(".,!?")
        profile_mem.set("allergy", allergy_val)

    # Language preference
    m = _LANG_PREF_RE.search(text)
    if m:
        profile_mem.set("preferred_language", m.group(1).lower())


def save_memory(state: MemoryState) -> dict:
    reply = state["agent_reply"]
    user_input = state["user_input"]

    # --- rule-based extract from user input (reliable on small models) ---
    _rule_based_profile_extract(user_input)

    # --- save to short-term ---
    short_term.add("user", user_input)
    short_term.add("assistant", reply)

    # --- LLM-based extraction: parse tags với error handling ---
    for match in _UPDATE_PROFILE_RE.finditer(reply):
        try:
            key = match.group(1).strip()
            value = match.group(2).strip()
            if key and value:
                profile_mem.set(key, value)
        except Exception as e:
            # log nhưng không crash — model nhỏ hay emit tag sai format
            print(f"[WARN] UPDATE_PROFILE parse error: {e} | raw='{match.group(0)}'")

    for match in _SAVE_EPISODE_RE.finditer(reply):
        try:
            task = match.group(1).strip()
            outcome = match.group(2).strip()
            if task and outcome:
                episodic_mem.add_episode(task=task, outcome=outcome, context=user_input)
        except Exception as e:
            print(f"[WARN] SAVE_EPISODE parse error: {e} | raw='{match.group(0)}'")

    # clean reply — remove annotation tags before returning
    clean_reply = _UPDATE_PROFILE_RE.sub("", reply)
    clean_reply = _SAVE_EPISODE_RE.sub("", clean_reply).strip()

    return {"agent_reply": clean_reply}


# ---------------------------------------------------------------------------
# Build LangGraph
# ---------------------------------------------------------------------------
def build_graph() -> StateGraph:
    builder = StateGraph(MemoryState)
    builder.add_node("retrieve_memory", retrieve_memory)
    builder.add_node("call_llm", call_llm)
    builder.add_node("save_memory", save_memory)

    builder.set_entry_point("retrieve_memory")
    builder.add_edge("retrieve_memory", "call_llm")
    builder.add_edge("call_llm", "save_memory")
    builder.add_edge("save_memory", END)

    return builder.compile()


graph = build_graph()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def chat(user_input: str) -> str:
    """Single turn: returns clean assistant reply."""
    return chat_with_usage(user_input)[0]


def chat_with_usage(user_input: str) -> tuple[str, dict]:
    """Single turn: returns (reply, token_usage) — token_usage từ LM Studio thật."""
    init_state: MemoryState = {
        "messages": [],
        "user_input": user_input,
        "user_profile": {},
        "episodes": [],
        "semantic_hits": [],
        "memory_budget": TOKEN_BUDGET,
        "agent_reply": "",
        "token_usage": {},
    }
    result = graph.invoke(init_state)
    return result["agent_reply"], result.get("token_usage", {})


def add_knowledge(doc_id: str, text: str, metadata: dict | None = None) -> None:
    """Thêm document vào semantic memory."""
    semantic_mem.add_document(doc_id, text, metadata)


def update_profile(key: str, value) -> None:
    """Cập nhật profile fact trực tiếp."""
    profile_mem.set(key, value)


def add_episode(task: str, outcome: str, context: str = "") -> None:
    """Ghi thêm episode trực tiếp."""
    episodic_mem.add_episode(task, outcome, context)
