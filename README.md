# Travel Planner Chat (Streamlit + Postgres)

Chat app to plan trips. Conversations and messages are stored in PostgreSQL.
Integrates with OpenAI for replies (optional).

## Run

```bash
pip install -r requirements.txt
cp .env.example .env

docker compose up -d
python seed_db.py

streamlit run app.py
```
