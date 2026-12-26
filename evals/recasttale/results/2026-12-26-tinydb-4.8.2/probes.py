import json
from pathlib import Path
from tempfile import TemporaryDirectory
from tinydb import TinyDB, Query
from tinydb.middlewares import CachingMiddleware
from tinydb.storages import MemoryStorage, JSONStorage

events = []


class Store(MemoryStorage):
    def read(self):
        events.append("read")
        return self.memory

    def write(self, data):
        events.append(["write", repr(data), data is self.memory])
        super().write(data)


class DB(TinyDB):
    @property
    def storage(self):
        events.append("storage")
        if events.count("storage") == 2:
            raise RuntimeError("second")
        return super().storage


class Named(TinyDB.table_class):
    @property
    def name(self):
        events.append("name")
        if events.count("name") == 2:
            raise RuntimeError("second")
        return super().name


class Empty(dict):
    def __bool__(self):
        return False


class Missing(dict):
    def __missing__(self, key):
        return {"9": {"n": 9}}


def sample(data, op, kind=TinyDB):
    db = kind(storage=Store)
    db._storage.memory = data
    if op == "name":
        db.table_class = Named
    t = db.table("x")
    events.clear()
    try:
        if op == "drop":
            result = db.drop_table("x")
        elif op == "list":
            result = sorted(db.tables())
        elif op == "read":
            result = t.all()
        else:
            result = t.update({"n": 2})
    except Exception as exc:
        result = [type(exc).__name__, str(exc)]
    return [result, events.copy(), repr(db._storage.memory), db.table("x") is t]


def disk():
    with TemporaryDirectory() as tmp:
        p = str(Path(tmp) / "db.json")
        with TinyDB(p, storage=CachingMiddleware(JSONStorage)) as db:
            db.insert({"root": True})
            x = db.table("x")
            i = x.insert({"n": 1})
            q = Query().n == 1
            before = x.search(q)
            x.update({"n": 2}, doc_ids=[i])
            after = x.search(q)
            db.drop_table("absent")
        with TinyDB(p) as db:
            doc = db.table("x").get(doc_id=i)
            db.drop_table("x")
        with TinyDB(p) as db:
            return before, after, doc, doc.doc_id, db.all(), sorted(db.tables())


def run():
    out = {"disk": disk()}
    for label, make in [
        ("none", lambda: None),
        ("empty", dict),
        ("named", lambda: {"x": {"1": {"n": 1}}}),
        ("false", lambda: Empty(x={})),
        ("missing", Missing),
    ]:
        for op in ["list", "drop", "read", "update", "name"]:
            out[label + "-" + op] = sample(make(), op)
    out["storage"] = sample({"x": {}}, "drop", DB)
    return out


print(json.dumps(run(), sort_keys=True))
