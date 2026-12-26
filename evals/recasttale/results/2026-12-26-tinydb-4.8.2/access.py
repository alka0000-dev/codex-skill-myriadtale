"""Additional check of table name lookup before storage initialization."""

import json
from tinydb import TinyDB
from tinydb.storages import MemoryStorage


class Table(TinyDB.table_class):
    @property
    def name(self):
        raise RuntimeError("name accessed")


db = TinyDB(storage=MemoryStorage)
db.table_class = Table
t = db.table("x")
try:
    print(json.dumps(t.all()))
except RuntimeError as e:
    print(json.dumps(str(e)))
