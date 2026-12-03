import sqlite3
import httpx
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Rahil Darc Agency & CRM API")

# Allow frontend pages to communicate with the Python backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
ADMIN_CHAT_ID = "YOUR_ADMIN_CHAT_ID"
DB_NAME = "rahildarc.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            primary_focus TEXT,
            budget TEXT,
            requirements TEXT,
            status TEXT DEFAULT 'New Lead',
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

class LeadCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = "Not provided"
    primary_focus: str
    budget: str
    requirements: str

class StatusUpdate(BaseModel):
    status: str

async def notify_telegram(lead: LeadCreate, lead_id: int):
    if BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
        return
    text = (
        f"🚨 *NEW PROJECT INQUIRY #{lead_id} — RAHIL DARC*\n\n"
        f"👤 *Client:* {lead.name}\n"
        f"📧 *Email:* {lead.email}\n"
        f"📱 *WhatsApp/Phone:* {lead.phone}\n"
        f"🎯 *Focus:* {lead.primary_focus}\n"
        f"💰 *Budget:* {lead.budget}\n"
        f"📝 *Scope:* {lead.requirements}\n\n"
        f"Reply with `/status {lead_id} Active` or `/status {lead_id} Closed`"
    )
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    async with httpx.AsyncClient() as client:
        await client.post(url, json={
            "chat_id": ADMIN_CHAT_ID,
            "text": text,
            "parse_mode": "Markdown"
        })

@app.post("/api/inquiries")
async def create_inquiry(lead: LeadCreate):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute("""
        INSERT INTO clients (name, email, phone, primary_focus, budget, requirements, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'New Lead', ?)
    """, (lead.name, lead.email, lead.phone, lead.primary_focus, lead.budget, lead.requirements, now))
    lead_id = cursor.lastrowid
    conn.commit()
    conn.close()

    await notify_telegram(lead, lead_id)
    return {"message": "Inquiry logged and sent to Rahil Darc Command", "id": lead_id}

@app.get("/api/clients")
def get_clients():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clients ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

@app.patch("/api/clients/{client_id}")
def update_client_status(client_id: int, update: StatusUpdate):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE clients SET status = ? WHERE id = ?", (update.status, client_id))
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Client not found")
    conn.commit()
    conn.close()
    return {"message": f"Client #{client_id} updated to {update.status}"}

@app.delete("/api/clients/{client_id}")
def delete_client(client_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))
    conn.commit()
    conn.close()
    return {"message": "Client deleted"}