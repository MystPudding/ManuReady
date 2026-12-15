"""Opt-in SQLite snapshots scoped to the local account. No uploaded files stored."""
from contextlib import closing
import json
from pathlib import Path
from datetime import datetime
import sqlite3
import os


def root():
    return Path(os.getenv('LOCALAPPDATA', Path.home())) / 'ManuReady' / '0.2.0'


def archive(payload, folder=None):
    path = Path(folder or root())/'projects.sqlite3'
    kind, action = payload.get('kind','report'), payload.get('action','list')
    if kind not in ('report','guide'):
        raise ValueError('记录类型无效')
    if action == 'list' and not path.exists():
        return []
    path.parent.mkdir(exist_ok=True,parents=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('PRAGMA secure_delete=ON')
        db.execute('CREATE TABLE IF NOT EXISTS snapshots(id INTEGER PRIMARY KEY AUTOINCREMENT,kind TEXT,project TEXT,stamp TEXT,summary TEXT,data TEXT)')
        if action == 'list':
            return [dict(id=i, project=project, stamp=stamp, summary=summary) for i,project,stamp,summary in
                    db.execute('SELECT id,project,stamp,summary FROM snapshots WHERE kind=? ORDER BY id DESC',(kind,))]
        key = payload.get('id')
        name = str(payload.get('project','')).strip()
        if action in ('save','rename') and not 0 < len(name) <= (2048 if kind == 'guide' else 100):
            raise ValueError('请输入 1 至 100 字的名称')
        if action == 'save':
            data = payload['data']
            if kind == 'report':
                summary = f"{data['main'] or '附件'} · {len(data['issues'])} 项发现"
            else:
                from .guide import confirmed
                from .online import SOURCES
                confirmed(data)
                if data.get('url') not in SOURCES:
                    raise ValueError('请选择已收录的官网来源')
                summary = f"{len(data['limits'])} 项上限 · {data['url']}"
            raw = json.dumps(data, ensure_ascii=False)
            if len(raw.encode()) > 12582912:
                raise ValueError('报告过大，请单独导出')
            cur = db.execute('INSERT INTO snapshots(kind,project,stamp,summary,data) VALUES(?,?,?,?,?)',
                             (kind,name,datetime.now().isoformat(timespec='seconds'),summary,raw))
            return {'id':cur.lastrowid}
        if type(key) is not int:
            raise ValueError('请选择记录')
        row = db.execute('SELECT project,data FROM snapshots WHERE id=? AND kind=?',(key,kind)).fetchone()
        if not row:
            raise ValueError('未找到记录，请刷新')
        if action == 'read':
            return {'project':row[0], 'data':json.loads(row[1])}
        if action == 'delete':
            db.execute('DELETE FROM snapshots WHERE id=? AND kind=?',(key,kind))
        elif action == 'rename':
            db.execute('UPDATE snapshots SET project=? WHERE project=? AND kind=?',(name,row[0],kind))
        else:
            raise ValueError('操作无效')
        return {'ok':True}
