from pathlib import Path
import sqlite3, os, hashlib, hmac, secrets, csv, io
from datetime import date, timedelta
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse, JSONResponse
from starlette.middleware.sessions import SessionMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE = Path(__file__).parent
DATA_DIR = Path(os.environ.get("COSTA_BRAVA_DATA", str(Path.home() / ".costa_brava_management")))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB = DATA_DIR / "costa_brava.db"
DEMO_USER = os.environ.get("DEMO_USER", "demo")
DEMO_PASSWORD = os.environ.get("DEMO_PASSWORD", "CostaBrava2026!")
SESSION_SECRET = os.environ.get("SESSION_SECRET", "local-demo-secret-change-before-production-" + secrets.token_hex(16))
app = FastAPI(title="Costa Brava Management", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

@app.middleware("http")
async def require_login(request: Request, call_next):
    path = request.url.path
    if path.startswith("/api/") and path not in ("/api/login", "/api/me", "/api/health") and not request.session.get("user"):
        return JSONResponse({"detail": "Sesión vencida. Iniciá sesión nuevamente."}, status_code=401)
    return await call_next(request)

app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, session_cookie="cbm_session", max_age=60*60*10, same_site="lax", https_only=os.environ.get("COOKIE_SECURE", "0") == "1")

@app.get("/api/health")
def health():
    return {"status": "ok", "application": "Costa Brava Management", "version": "1.0.0"}

@app.get("/api/me")
def me(request: Request):
    return {"authenticated": bool(request.session.get("user")), "user": request.session.get("user")}

@app.post("/api/login")
def login(payload: dict, request: Request):
    username = str(payload.get("username", ""))
    password = str(payload.get("password", ""))
    if hmac.compare_digest(username, DEMO_USER) and hmac.compare_digest(password, DEMO_PASSWORD):
        request.session["user"] = {"username": DEMO_USER, "name": "Administración Demo", "role": "Administrador"}
        return {"ok": True, "user": request.session["user"]}
    raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

@app.post("/api/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT DEFAULT '',
            email TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS boats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
            name TEXT NOT NULL,
            registration TEXT DEFAULT '',
            brand_model TEXT DEFAULT '',
            length_m REAL DEFAULT 0,
            storage_location TEXT DEFAULT '',
            monthly_fee REAL NOT NULL DEFAULT 150000,
            active INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS charges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
            boat_id INTEGER REFERENCES boats(id) ON DELETE SET NULL,
            concept TEXT NOT NULL,
            service_type TEXT NOT NULL,
            amount REAL NOT NULL,
            charge_date TEXT NOT NULL,
            period TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
            amount REAL NOT NULL,
            payment_date TEXT NOT NULL,
            method TEXT DEFAULT '',
            reference TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)
init_db()


def seed_demo():
    """Datos ficticios para que una empresa pueda recorrer la demo desde el primer ingreso."""
    with connect() as con:
        if con.execute("SELECT COUNT(*) n FROM clients").fetchone()["n"]:
            return
        sample = [
            ("Martín Fernández", "+54 9 11 5555-0101", "martin.fernandez@example.com", "Cliente de demostración"),
            ("Lucía Benítez", "+54 9 11 5555-0102", "lucia.benitez@example.com", "Cliente de demostración"),
            ("Náutica del Sur S.A.", "+54 9 11 5555-0103", "operaciones@example.com", "Cuenta corporativa ficticia")]
        ids=[]
        for row in sample:
            ids.append(con.execute("INSERT INTO clients(name,phone,email,notes) VALUES(?,?,?,?)", row).lastrowid)
        boat_rows=[(ids[0],"Brisa", "AR-001-XX", "Tracker 520", 5.2, "Galpón A · 01", 185000,1),
                   (ids[0],"Aventura", "AR-002-XX", "Lancha deportiva", 6.1, "Galpón A · 02", 210000,1),
                   (ids[1],"Luna Azul", "AR-003-XX", "Crucero", 7.4, "Marina · Muelle 3", 260000,1),
                   (ids[2],"Sur I", "AR-004-XX", "Semirrígido", 6.0, "Galpón B · 04", 195000,1)]
        boat_ids=[]
        for row in boat_rows:
            boat_ids.append(con.execute("INSERT INTO boats(client_id,name,registration,brand_model,length_m,storage_location,monthly_fee,active) VALUES(?,?,?,?,?,?,?,?)", row).lastrowid)
        today=date.today()
        for i,(cid,bid,amount,service,concept,days) in enumerate([
            (ids[0],boat_ids[0],185000,"Guardería","Guardería mensual · Brisa",2),
            (ids[0],boat_ids[1],45000,"Mantenimiento","Servicio de mantenimiento preventivo",5),
            (ids[1],boat_ids[2],260000,"Guardería","Guardería mensual · Luna Azul",7),
            (ids[2],boat_ids[3],195000,"Guardería","Guardería mensual · Sur I",9)]):
            d=(today-timedelta(days=days)).isoformat()
            con.execute("INSERT INTO charges(client_id,boat_id,concept,service_type,amount,charge_date,period,notes) VALUES(?,?,?,?,?,?,?,?)",(cid,bid,concept,service,amount,d,today.strftime("%Y-%m"),"Registro ficticio de demostración"))
        for cid,amount,method,days in [(ids[0],185000,"Transferencia",1),(ids[1],100000,"Transferencia",3),(ids[2],195000,"Efectivo",4)]:
            con.execute("INSERT INTO payments(client_id,amount,payment_date,method,reference,notes) VALUES(?,?,?,?,?,?)",(cid,amount,(today-timedelta(days=days)).isoformat(),method,"DEMO-"+str(cid),"Pago ficticio de demostración"))

seed_demo()

class ClientIn(BaseModel):
    name: str = Field(min_length=1)
    phone: str = ""
    email: str = ""
    notes: str = ""

class BoatIn(BaseModel):
    client_id: int
    name: str = Field(min_length=1)
    registration: str = ""
    brand_model: str = ""
    length_m: float = 0
    storage_location: str = ""
    monthly_fee: float = 150000
    active: bool = True

class ChargeIn(BaseModel):
    client_id: int
    boat_id: int | None = None
    concept: str
    service_type: str
    amount: float = Field(gt=0)
    charge_date: str = Field(default_factory=lambda: date.today().isoformat())
    period: str = ""
    notes: str = ""

class PaymentIn(BaseModel):
    client_id: int
    amount: float = Field(gt=0)
    payment_date: str = Field(default_factory=lambda: date.today().isoformat())
    method: str = ""
    reference: str = ""
    notes: str = ""

@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")

@app.get("/api/dashboard")
def dashboard():
    with connect() as con:
        clients = con.execute("SELECT COUNT(*) n FROM clients").fetchone()["n"]
        boats = con.execute("SELECT COUNT(*) n FROM boats WHERE active=1").fetchone()["n"]
        charges = con.execute("SELECT COALESCE(SUM(amount),0) n FROM charges").fetchone()["n"]
        payments = con.execute("SELECT COALESCE(SUM(amount),0) n FROM payments").fetchone()["n"]
        due = charges - payments
        recent = con.execute("""
          SELECT c.id, cl.name, c.service_type, c.concept, c.amount, c.charge_date
          FROM charges c JOIN clients cl ON cl.id=c.client_id ORDER BY c.id DESC LIMIT 8
        """).fetchall()
        return {"clients": clients, "boats": boats, "charges": charges,
                "payments": payments, "due": due, "recent": [dict(x) for x in recent]}

@app.get("/api/clients")
def list_clients():
    with connect() as con:
        rows = con.execute("""
          SELECT c.*,
          (SELECT COUNT(*) FROM boats b WHERE b.client_id=c.id) boat_count,
          (SELECT COALESCE(SUM(amount),0) FROM charges ch WHERE ch.client_id=c.id) total_charges,
          (SELECT COALESCE(SUM(amount),0) FROM payments p WHERE p.client_id=c.id) total_payments
          FROM clients c ORDER BY c.name
        """).fetchall()
        return [dict(r) for r in rows]

@app.post("/api/clients")
def create_client(item: ClientIn):
    with connect() as con:
        cur = con.execute("INSERT INTO clients(name,phone,email,notes) VALUES(?,?,?,?)",
                          (item.name, item.phone, item.email, item.notes))
        return {"id": cur.lastrowid, "message": "Cliente creado"}

@app.delete("/api/clients/{client_id}")
def delete_client(client_id: int):
    with connect() as con:
        cur = con.execute("DELETE FROM clients WHERE id=?", (client_id,))
        if not cur.rowcount: raise HTTPException(404, "Cliente no encontrado")
        return {"message": "Cliente eliminado"}

@app.get("/api/boats")
def list_boats():
    with connect() as con:
        rows = con.execute("""
          SELECT b.*, c.name client_name FROM boats b
          JOIN clients c ON c.id=b.client_id ORDER BY c.name,b.name
        """).fetchall()
        return [dict(r) for r in rows]

@app.post("/api/boats")
def create_boat(item: BoatIn):
    with connect() as con:
        if not con.execute("SELECT id FROM clients WHERE id=?", (item.client_id,)).fetchone():
            raise HTTPException(404, "Cliente no encontrado")
        cur = con.execute("""INSERT INTO boats
          (client_id,name,registration,brand_model,length_m,storage_location,monthly_fee,active)
          VALUES(?,?,?,?,?,?,?,?)""",
          (item.client_id,item.name,item.registration,item.brand_model,item.length_m,
           item.storage_location,item.monthly_fee,int(item.active)))
        return {"id": cur.lastrowid, "message": "Embarcación creada"}

@app.post("/api/charges")
def create_charge(item: ChargeIn):
    with connect() as con:
        if not con.execute("SELECT id FROM clients WHERE id=?", (item.client_id,)).fetchone():
            raise HTTPException(404, "Cliente no encontrado")
        if item.boat_id is not None:
            boat = con.execute("SELECT client_id FROM boats WHERE id=?", (item.boat_id,)).fetchone()
            if not boat:
                raise HTTPException(404, "Embarcación no encontrada")
            if boat["client_id"] != item.client_id:
                raise HTTPException(400, "La embarcación no pertenece al cliente seleccionado")
        cur = con.execute("""INSERT INTO charges
          (client_id,boat_id,concept,service_type,amount,charge_date,period,notes)
          VALUES(?,?,?,?,?,?,?,?)""",
          (item.client_id,item.boat_id,item.concept,item.service_type,item.amount,
           item.charge_date,item.period,item.notes))
        return {"id": cur.lastrowid, "message": "Cargo registrado"}

@app.post("/api/monthly-charges")
def generate_monthly_charges(period: str):
    # One monthly guardería charge for every active boat, per boat and period.
    with connect() as con:
        boats = con.execute("""
          SELECT b.*, c.id client_id FROM boats b JOIN clients c ON c.id=b.client_id
          WHERE b.active=1
        """).fetchall()
        created = 0
        for b in boats:
            exists = con.execute("""SELECT id FROM charges WHERE boat_id=? AND period=?
              AND service_type='Guardería'""", (b["id"], period)).fetchone()
            if not exists:
                con.execute("""INSERT INTO charges
                  (client_id,boat_id,concept,service_type,amount,charge_date,period,notes)
                  VALUES(?,?,?,?,?,?,?,?)""",
                  (b["client_id"],b["id"],f"Guardería mensual - {b['name']}",
                   "Guardería",b["monthly_fee"],date.today().isoformat(),period,"Cargo mensual generado"))
                created += 1
        return {"created": created, "message": f"Se generaron {created} cargos para {period}"}

@app.get("/api/charges")
def list_charges():
    with connect() as con:
        rows = con.execute("""
          SELECT ch.*, c.name client_name, b.name boat_name
          FROM charges ch JOIN clients c ON c.id=ch.client_id
          LEFT JOIN boats b ON b.id=ch.boat_id
          ORDER BY ch.charge_date DESC, ch.id DESC
        """).fetchall()
        return [dict(r) for r in rows]

@app.post("/api/payments")
def create_payment(item: PaymentIn):
    with connect() as con:
        if not con.execute("SELECT id FROM clients WHERE id=?", (item.client_id,)).fetchone():
            raise HTTPException(404, "Cliente no encontrado")
        cur = con.execute("""INSERT INTO payments
          (client_id,amount,payment_date,method,reference,notes)
          VALUES(?,?,?,?,?,?)""",
          (item.client_id,item.amount,item.payment_date,item.method,item.reference,item.notes))
        return {"id": cur.lastrowid, "message": "Pago registrado"}

@app.get("/api/payments")
def list_payments():
    with connect() as con:
        rows = con.execute("""
          SELECT p.*, c.name client_name FROM payments p
          JOIN clients c ON c.id=p.client_id ORDER BY p.payment_date DESC,p.id DESC
        """).fetchall()
        return [dict(r) for r in rows]

@app.get("/api/account/{client_id}")
def client_account(client_id: int):
    with connect() as con:
        client = con.execute("SELECT * FROM clients WHERE id=?", (client_id,)).fetchone()
        if not client: raise HTTPException(404, "Cliente no encontrado")
        charges = con.execute("SELECT * FROM charges WHERE client_id=? ORDER BY charge_date DESC", (client_id,)).fetchall()
        payments = con.execute("SELECT * FROM payments WHERE client_id=? ORDER BY payment_date DESC", (client_id,)).fetchall()
        total_charges = sum(x["amount"] for x in charges)
        total_payments = sum(x["amount"] for x in payments)
        return {"client": dict(client), "charges": [dict(x) for x in charges],
                "payments": [dict(x) for x in payments],
                "total_charges": total_charges, "total_payments": total_payments,
                "balance": total_charges-total_payments}


@app.get("/api/export/clients.csv")
def export_clients():
    with connect() as con:
        rows=con.execute("SELECT id,name,phone,email,notes FROM clients ORDER BY name").fetchall()
    out=io.StringIO(); w=csv.writer(out); w.writerow(["ID","Cliente","Teléfono","Email","Notas"])
    w.writerows([tuple(r) for r in rows])
    return StreamingResponse(iter(["\ufeff"+out.getvalue()]), media_type="text/csv; charset=utf-8", headers={"Content-Disposition":"attachment; filename=clientes_costa_brava.csv"})

@app.get("/api/export/transactions.csv")
def export_transactions():
    with connect() as con:
        charges=con.execute("SELECT charge_date fecha, client_id, 'Cargo' tipo, concept concepto, amount importe FROM charges").fetchall()
        payments=con.execute("SELECT payment_date fecha, client_id, 'Pago' tipo, method concepto, amount importe FROM payments").fetchall()
        names={r["id"]:r["name"] for r in con.execute("SELECT id,name FROM clients")}
    out=io.StringIO(); w=csv.writer(out); w.writerow(["Fecha","Cliente","Tipo","Concepto","Importe"])
    for r in sorted(list(charges)+list(payments), key=lambda x:x["fecha"]): w.writerow([r["fecha"],names.get(r["client_id"],""),r["tipo"],r["concepto"],r["importe"]])
    return StreamingResponse(iter(["\ufeff"+out.getvalue()]), media_type="text/csv; charset=utf-8", headers={"Content-Disposition":"attachment; filename=movimientos_costa_brava.csv"})

@app.get("/api/backup")
def backup_database():
    return FileResponse(DB, filename="respaldo_costa_brava.db", media_type="application/octet-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "8000")), reload=False)
