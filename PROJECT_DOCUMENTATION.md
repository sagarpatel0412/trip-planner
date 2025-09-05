
---

## Suggested **PROJECT_DOCUMENTATION.md**
```markdown
# Travel Planner Chat — Project Documentation

## 1. Project Goals
- Build a **custom AI chatbot** that helps travelers plan trips.
- Persist conversation history in a **PostgreSQL** database for later reference.
- Provide an easy-to-use **Streamlit** UI with multiple conversations.
- Allow future extensions (e.g., semantic search, itinerary exports).

---

## 2. Architecture
- **Frontend**: Streamlit (chat UI, conversation management).
- **Backend / Persistence**: PostgreSQL (via SQLAlchemy).
- **AI Model**: OpenAI `gpt-4o-mini` (configurable in `.env`).
- **Deployment**: Local dev with Docker Compose (Postgres container).

---

## 3. Data Sources
- **Conversations** and **messages** are stored in the database.
- No external travel datasets yet (but future work could include hotel/flight APIs).
- Demo mode (no API key) provides canned responses for UI testing.

---

## 4. Key Design Decisions
- **Database schema**:
  - `conversations(id, title, system_prompt, created_at)`
  - `messages(id, conversation_id, role, content, created_at)`
- **System prompt per conversation** so different planning “modes” can be tested.
- **Streamlit `st.chat_message` API** for modern chat UI.
- **Docker Compose** for reproducible Postgres setup.
- **.env + dotenv** for secrets/config separation.

---

## 5. Challenges & Solutions
- **Docker networking**: Fixed by exposing Postgres on host port `5433`.
- **OpenAI SDK migration**: Needed to switch from old `openai.ChatCompletion.create` (0.x) to the new `OpenAI()` client (1.x).
- **httpx incompatibility**: Error due to `httpx==0.28`; solved by pinning `httpx==0.27.2`.
- **Quota errors (429)**: Required adding billing/credits in OpenAI dashboard.
- **Data seeding issues**: Resolved by adjusting seed script to load correct formats.

---

## 6. Future Improvements
- Integrate **pgvector** for semantic search over past chats.
- Connect external APIs (e.g., Skyscanner, Booking.com).
- Export itineraries as PDF/ICS calendar.
- Add authentication for multi-user deployment.

---

## 7. Conclusion
This project demonstrates a full pipeline:
- **Idea → Prototype → AI integration → DB persistence → UI delivery.**

It’s extendable, production-ready with a few enhancements, and a good template for other AI-driven chat apps.
