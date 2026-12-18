"""Transactional storage for local SQLite and optional MongoDB replica sets."""
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

KEYS = {
    "admins": ("username",), "students": ("roll_no",), "faculty": ("faculty_id",),
    "marks": ("roll_no", "subject"), "attendance": ("roll_no", "subject", "date"),
    "activity": ("event_id",),
}


class Local:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.open(True) as store:
            store.conn.executescript("""
                CREATE TABLE IF NOT EXISTS records (
                    kind TEXT NOT NULL, ident TEXT NOT NULL, data TEXT NOT NULL,
                    PRIMARY KEY (kind, ident));
                CREATE INDEX IF NOT EXISTS by_student ON records(kind, json_extract(data,'$.roll_no'));
                CREATE INDEX IF NOT EXISTS by_section ON records(kind, json_extract(data,'$.year'),
                    json_extract(data,'$.branch'));
            """)

    @contextmanager
    def open(self, write=False):
        conn = sqlite3.connect(self.path, timeout=10)
        try:
            with conn:
                conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield LocalRecords(conn)
        finally:
            conn.close()


class LocalRecords:
    def __init__(self, conn):
        self.conn = conn

    def _where(self, kind, query):
        # Field names come exclusively from the application.
        clauses, values = ["kind=?"], [kind]
        for field, value in query.items():
            if not field.isidentifier():
                raise ValueError("Invalid field")
            if isinstance(value, list):
                clauses.append(f"json_extract(data,'$.{field}') IN (SELECT value FROM json_each(?))")
                values.append(json.dumps(value))
            else:
                clauses.append(f"json_extract(data,'$.{field}')=?")
                values.append(value)
        return " AND ".join(clauses), values

    def find(self, kind, *, omit=(), limit=None, **query):
        where, args = self._where(kind, query)
        select = "data"
        if omit:
            select = "json_remove(data," + ",".join(f"'$.{key}'" for key in omit) + ")"
        sql = f"SELECT {select} FROM records WHERE {where}"
        if limit:
            sql += " ORDER BY ident DESC LIMIT ?"
            args.append(limit)
        return [json.loads(row[0]) for row in self.conn.execute(sql, args)]

    def one(self, kind, **query):
        return next(iter(self.find(kind, limit=1, **query)), None)

    def save(self, kind, doc):
        key = json.dumps([doc[k] for k in KEYS[kind]])
        self.conn.execute("INSERT INTO records VALUES(?,?,?) ON CONFLICT(kind,ident) "
                          "DO UPDATE SET data=excluded.data", (kind, key, json.dumps(doc, allow_nan=False)))

    def delete(self, kind, **query):
        where, args = self._where(kind, query)
        self.conn.execute(f"DELETE FROM records WHERE {where}", args)


class Mongo:
    def __init__(self, uri):
        from pymongo import MongoClient
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.db = self.client["smart_portal"]
        for kind, keys in KEYS.items():
            self.db[kind].create_index([(k, 1) for k in keys], unique=True)

    @contextmanager
    def open(self, write=False):
        if not write:
            yield MongoRecords(self.db, None)
            return
        with self.client.start_session() as session, session.start_transaction():
            yield MongoRecords(self.db, session)


class MongoRecords:
    def __init__(self, db, session):
        self.db, self.session = db, session

    def find(self, kind, *, omit=(), limit=None, **query):
        query = {k: {"$in": v} if isinstance(v, list) else v for k, v in query.items()}
        cursor = self.db[kind].find(query, {"_id": 0, **dict.fromkeys(omit, 0)}, session=self.session)
        if limit:
            cursor = cursor.sort(KEYS[kind][0], -1).limit(limit)
        return list(cursor)

    def one(self, kind, **query):
        return self.db[kind].find_one(query, {"_id": 0}, session=self.session)

    def save(self, kind, doc):
        query = {k: doc[k] for k in KEYS[kind]}
        self.db[kind].replace_one(query, doc, upsert=True, session=self.session)

    def delete(self, kind, **query):
        self.db[kind].delete_many(query, session=self.session)
