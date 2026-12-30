#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""博主运营中台 - 本地全栈后端 (Flask + SQLite)"""
import os, json, sqlite3, urllib.request, urllib.error, shutil
from flask import Flask, request, jsonify, send_from_directory

BASE = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE, "web")

# 数据目录：放到用户 Documents 下，升级 app 不丢数据
DATA_DIR = os.path.expanduser("~/Documents/博主运营中台_data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "data.db")
CONFIG_PATH = os.path.join(DATA_DIR, "config.json")

# 首次启动：若旧库（app 内置）存在且新库为空，把旧数据迁过来
OLD_DB = os.path.join(BASE, "data.db")
if (not os.path.exists(DB_PATH)) and os.path.exists(OLD_DB):
    try:
        shutil.copy2(OLD_DB, DB_PATH)
        print("migrated old db ->", DB_PATH)
    except Exception as e:
        print("migrate failed:", e)

app = Flask(__name__, static_folder=WEB_DIR, static_url_path="")

# ---------- 数据库 ----------
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    c = db()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, title TEXT, platform TEXT, date TEXT, status TEXT);
    CREATE TABLE IF NOT EXISTS ideas(id TEXT PRIMARY KEY, text TEXT, cat TEXT, used INTEGER DEFAULT 0, created TEXT);
    CREATE TABLE IF NOT EXISTS datas(id TEXT PRIMARY KEY, platform TEXT, week TEXT, fans INTEGER, views INTEGER, money REAL);
    CREATE TABLE IF NOT EXISTS accounts(id TEXT PRIMARY KEY, platform TEXT, name TEXT, url TEXT, fans INTEGER, perm TEXT);
    CREATE TABLE IF NOT EXISTS rivals(id TEXT PRIMARY KEY, platform TEXT, name TEXT, hit TEXT, created TEXT);
    CREATE TABLE IF NOT EXISTS deals(id TEXT PRIMARY KEY, brand TEXT, platform TEXT, price REAL, status TEXT, date TEXT);
    """)
    c.commit(); c.close()

def rows_to_dicts(rows):
    return [dict(r) for r in rows]

# ---------- 通用 CRUD 生成器 ----------
TABLES = {
    "events": "id,title,platform,date,status",
    "ideas":  "id,text,cat,used,created",
    "datas":  "id,platform,week,fans,views,money",
    "accounts":"id,platform,name,url,fans,perm",
    "rivals": "id,platform,name,hit,created",
    "deals":  "id,brand,platform,price,status,date",
}

@app.route("/api/<table>", methods=["GET"])
def list_table(table):
    if table not in TABLES: return jsonify({"error":"bad table"}), 400
    c = db()
    rows = c.execute(f"SELECT * FROM {table}").fetchall()
    c.close()
    return jsonify(rows_to_dicts(rows))

@app.route("/api/<table>", methods=["POST"])
def upsert(table):
    if table not in TABLES: return jsonify({"error":"bad table"}), 400
    cols = TABLES[table].split(",")
    body = request.get_json(force=True)
    c = db()
    # 单条写入：body 是一条记录
    if isinstance(body, dict):
        data = [body.get(k.strip()) for k in cols]
        ph = ",".join(["?"]*len(cols))
        c.execute(f"INSERT OR REPLACE INTO {table}({TABLES[table]}) VALUES({ph})", data)
    # 批量导入：body 是 list
    elif isinstance(body, list):
        for item in body:
            data = [item.get(k.strip()) for k in cols]
            ph = ",".join(["?"]*len(cols))
            c.execute(f"INSERT OR REPLACE INTO {table}({TABLES[table]}) VALUES({ph})", data)
    c.commit(); c.close()
    return jsonify({"ok":True, "count":len(body) if isinstance(body,list) else 1})

@app.route("/api/<table>/<rid>", methods=["DELETE"])
def delete(table, rid):
    if table not in TABLES: return jsonify({"error":"bad table"}), 400
    c = db()
    c.execute(f"DELETE FROM {table} WHERE id=?", (rid,))
    c.commit(); c.close()
    return jsonify({"ok":True})

# 全量替换某张表（前端每次保存把整张表上传，实现"删除也生效"）
@app.route("/api/<table>/replace", methods=["POST"])
def replace_table(table):
    if table not in TABLES: return jsonify({"error":"bad table"}), 400
    cols = [k.strip() for k in TABLES[table].split(",")]
    body = request.get_json(force=True)
    if not isinstance(body, list): return jsonify({"error":"need list"}), 400
    c = db()
    c.execute(f"DELETE FROM {table}")
    for item in body:
        data = [item.get(k) for k in cols]
        ph = ",".join(["?"]*len(cols))
        c.execute(f"INSERT INTO {table}({TABLES[table]}) VALUES({ph})", data)
    c.commit(); c.close()
    return jsonify({"ok":True, "count":len(body)})

# ---------- 配置（AI key 等） ----------
@app.route("/api/config", methods=["GET"])
def get_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH,"r",encoding="utf-8") as f:
            return jsonify(json.load(f))
    return jsonify({"ai_base":"","ai_key":"","ai_model":""})

@app.route("/api/config", methods=["POST"])
def save_config():
    body = request.get_json(force=True)
    with open(CONFIG_PATH,"w",encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False, indent=2)
    return jsonify({"ok":True})

# ---------- AI 代理（真大模型） ----------
@app.route("/api/ai", methods=["POST"])
def ai_proxy():
    body = request.get_json(force=True)
    prompt = body.get("prompt","")
    cfg = {}
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH,"r",encoding="utf-8") as f:
            cfg = json.load(f)
    base = (cfg.get("ai_base") or "").rstrip("/")
    key  = cfg.get("ai_key","")
    model= cfg.get("ai_model","deepseek-chat")
    if not base or not key:
        return jsonify({"error":"未配置AI：请到「设置」填入 API 地址和 Key", "text":""}), 200
    # 走 OpenAI 兼容协议（DeepSeek/豆包/通义都兼容）
    url = base + "/chat/completions"
    payload = {
        "model": model,
        "messages": [{"role":"user","content": prompt}],
        "temperature": 0.8,
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            out = json.loads(r.read().decode("utf-8"))
        text = out["choices"][0]["message"]["content"]
        return jsonify({"ok":True, "text":text})
    except urllib.error.HTTPError as e:
        return jsonify({"ok":False, "text":"AI 调用失败 HTTP %d: %s" % (e.code, e.read().decode("utf-8")[:200])})
    except Exception as e:
        return jsonify({"ok":False, "text":"AI 调用出错: "+str(e)})

# ---------- 热点雷达（后端直连公开热榜，前端无跨域问题） ----------
@app.route("/api/hot", methods=["GET"])
def hot():
    url = "https://top.baidu.com/api/board?platform=wise&tab=realtime"
    try:
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            j = json.loads(r.read().decode("utf-8"))
        items_raw = j["data"]["cards"][0]["content"][0]["content"]
        items = [{"word":c["word"], "index":c.get("index")} for c in items_raw]
        return jsonify({"ok":True, "items":items})
    except Exception as e:
        return jsonify({"ok":False, "items":[], "err":str(e)})

# ---------- 前端页面 ----------
@app.route("/")
def index():
    return send_from_directory(WEB_DIR, "index.html")

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5057, debug=False)
