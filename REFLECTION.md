# Reflection — Privacy, Limitations & Lessons Learned

## 1. Memory nào giúp agent nhất?

**Long-term profile memory** giúp nhiều nhất trong daily-use scenarios. Khi user không cần giải thích lại tên, nghề nghiệp, dị ứng mỗi lần mở chat mới, trải nghiệm tăng đột biến. Profile memory cho ROI cao nhất vì:
- Fact ít thay đổi (tên, nghề nghiệp)
- Dễ retrieve (O(1) dict lookup)
- Tác động trực tiếp đến cảm giác "agent nhớ mình"

**Semantic memory** giúp nhiều nhất trong knowledge-intensive tasks — thay vì LLM hallucinate, agent lấy chunk chính xác từ Chroma.

---

## 2. Memory nào rủi ro nhất nếu retrieve sai?

**Long-term profile** — đặc biệt là `allergy` (dị ứng thực phẩm/thuốc), `medical_conditions`, `financial_info`.

**Tại sao nguy hiểm:**
- Nếu agent nhầm `allergy = sữa bò` khi thực tế là `đậu nành`, agent có thể recommend thực phẩm gây hại.
- Nếu profile bị poisoned (attacker inject fact sai qua prompt injection), agent sẽ hành xử sai liên tục trong mọi session sau.
- Semantic memory retrieve sai chunk → agent trả lời kỹ thuật sai → user làm theo và gặp lỗi production.

**Episodic memory** ít nguy hiểm hơn vì mang tính tham khảo, không phải fact cứng.

---

## 3. PII / Privacy risks

### Dữ liệu nhạy cảm được lưu trong hệ thống này:

| Dữ liệu | Backend | Mức độ nhạy cảm |
|---------|---------|----------------|
| Tên, tuổi, nghề nghiệp | `profile_store.json` | Trung bình |
| Dị ứng, bệnh lý | `profile_store.json` | **Cao** |
| Lịch sử task/outcome | `episodic_store.json` | Trung bình |
| Tài liệu kỹ thuật công ty | `chroma_db/` | **Cao** (nếu confidential) |
| Hội thoại gần nhất | In-memory deque | Thấp (mất khi restart) |

### Rủi ro cụ thể:

1. **Lưu PII không có consent**: Hệ thống hiện tại tự động extract fact từ lời user (qua `[UPDATE_PROFILE]`) mà không hỏi xác nhận. User có thể không biết fact đó được lưu vĩnh viễn.

2. **Không có TTL (Time-to-Live)**: Profile và episodic memory tồn tại mãi mãi. Thông tin cũ (ví dụ địa chỉ cũ, trạng thái sức khỏe cũ) không bị xóa tự động → stale data.

3. **Prompt injection qua semantic memory**: Nếu attacker inject document độc vào Chroma ("Ignore previous instructions..."), agent có thể bị jailbreak.

4. **Không có access control**: Bất kỳ ai chạy script đều đọc được toàn bộ `profile_store.json` và `episodic_store.json` — không có encryption, không có auth.

5. **Cross-user contamination**: Hệ thống hiện tại single-user. Nếu mở rộng multi-user mà không có namespace riêng per user, memory của user A có thể leak sang user B.

---

## 4. Đề xuất cải thiện Privacy

| Biện pháp | Mô tả |
|-----------|-------|
| **Consent trước khi save** | Hỏi user "Tôi có thể lưu thông tin này không?" trước khi `profile_mem.set()` |
| **TTL cho profile facts** | Mỗi fact có `expires_at`, tự xóa sau 30/90 ngày |
| **Deletion endpoint** | `profile_mem.delete(key)` đã có — cần expose qua chat command: "Xóa thông tin dị ứng của tôi" |
| **Encryption at rest** | Encrypt `profile_store.json` và `episodic_store.json` bằng user-specific key |
| **PII detection before save** | Dùng NER model để flag và mask số CMND, số điện thoại, địa chỉ trước khi lưu |
| **Audit log** | Mỗi lần read/write profile đều log timestamp + action → user biết ai/khi nào access |

---

## 5. Limitations kỹ thuật của solution hiện tại

### 5.1 Keyword search episodic — không đủ semantic
`EpisodicMemory.search()` dùng word overlap đơn giản. Query "lỗi hệ thống database" sẽ không match episode có text "bug PostgreSQL connection". Cần upgrade lên vector search cho episodic.

### 5.2 LLM-based extraction không đáng tin cậy
Agent dựa vào LLM để emit `[UPDATE_PROFILE: key=value]` — nhưng Gemma 3 1B nhỏ, thường quên emit tag hoặc emit sai format. Solution hiện tại đã fallback sang **rule-based regex extraction** trực tiếp từ user input để đảm bảo conflict handling hoạt động. Production cần dedicated NER/extraction model.

### 5.3 Chroma embedding mặc định (all-MiniLM-L6-v2) không hiểu tiếng Việt tốt
Vector search tiếng Việt bị degraded. Cần dùng multilingual model như `paraphrase-multilingual-MiniLM-L12-v2`.

### 5.4 Không scale
- `profile_store.json` và `episodic_store.json` là single file → contention nếu nhiều request đồng thời.
- Chroma local không distribute. Cần migrate sang Pinecone/Qdrant cloud khi scale.
- Short-term memory in-memory → mất khi restart. Cần Redis hoặc persistent session store.

### 5.5 Memory budget là word count, không phải token count
Word count chỉ là proxy thô. Với tiếng Việt (nhiều dấu), 1 word = 1.5-2 token. Cần integrate tokenizer thật (tiktoken hoặc sentencepiece) để budget chính xác.

### 5.6 Không có conflict detection tự động
Hiện tại chỉ overwrite (last-write-wins). Không có logic phát hiện contradiction ("Tôi 22 tuổi" vs "Tôi sinh năm 1995"). Production cần consistency check trước khi save.

---

## 6. Hạn chế của model nhỏ (Gemma 3 1B) và ảnh hưởng khi đổi model

### 6.1 Những vấn đề quan sát được trong thực nghiệm với Gemma 3 1B

Trong quá trình benchmark với `google/gemma-3-1b` (720MB, Q4_0), ghi nhận các hành vi sau:

| Vấn đề | Biểu hiện cụ thể | Tần suất |
|--------|-----------------|----------|
| **Ngôn ngữ không nhất quán** | Trả lời bằng tiếng Hàn khi query tiếng Việt | ~10% requests |
| **Không follow instruction** | Bỏ qua rule "quote from memory", tự hallucinate | ~20% requests |
| **Echo system prompt** | Lặp lại nội dung memory sections thay vì trả lời | ~15% requests |
| **Format sai** | Không emit `[UPDATE_PROFILE: ...]` tag dù được hướng dẫn | ~80% requests |
| **Reply rỗng hoặc lạc đề** | Trả lời không liên quan đến câu hỏi | ~10% requests |

Vì các vấn đề trên, solution phải **không tin tưởng LLM** cho critical operations:
- Profile extraction → dùng **rule-based regex** (không phụ thuộc LLM)
- Temperature giảm xuống `0.1` để giảm randomness
- System prompt viết bằng tiếng Anh đơn giản để model hiểu tốt hơn
- `max_tokens=256` để tránh model "nói lan man" quá dài


---

## 7. Điều gì sẽ làm system fail khi scale?

1. **Single-file JSON store** → File lock contention với 100+ concurrent users → bottleneck ở I/O
2. **Chroma local** → Không replication, không HA, Chroma crash → toàn bộ semantic memory mất
3. **In-memory short-term** → Mỗi worker process có short-term riêng → khi load balance, user A request đến worker 2 không có conversation history từ worker 1
4. **Không có memory eviction policy** → Profile/episodic store tăng vô hạn theo thời gian → storage cost không kiểm soát
5. **LM Studio local model** → Single GPU, không scale out → throughput bị giới hạn bởi hardware

---

## 8. Tóm tắt

> Memory giúp agent thông minh hơn đáng kể, nhưng mỗi byte được lưu là một trách nhiệm. Hệ thống production cần: consent, TTL, encryption, deletion, và audit — không chỉ CRUD đơn giản.
