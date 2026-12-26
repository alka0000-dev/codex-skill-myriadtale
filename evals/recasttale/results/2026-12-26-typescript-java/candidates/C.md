回帰テストを追加し、実装変更の前後とも TypeScript 159 件、Java 455 件がすべて通りました。両方とも `git diff --check` で指摘はありません。

## TypeScript

- `withTimeout` の両操作で引数を解釈する `parseArgs` をラッパー内に置き、Mutex の第1引数と重みを省略した Semaphore の第2引数を優先度として扱い、重み 0 はタイマー開始前に同期例外とする規則をまとめました（`both operations forward priority…`、`zero weight throws…`）。
- `Semaphore` の両キューで優先度順かつ同順位は先着順となる挿入位置を `insertionIndex` で求め、先頭で重みを満たした場合の即時取得は `acquire` に残しました（`equal-priority acquisitions…`、`queued unlock waiters…`）。
- **提案**　タイマー処理は分けたままにします。開始から 100 ms でタイムアウトし、開始から 150 ms で取得できた場合、`acquire` は遅れて届いたロックを解放する必要があります。`waitForUnlock` は通知を受けるだけで、解放すると残量が増えてしまいます。

## Java

- `JsonObject` の名前優先の検証と索引・名前・値の追記を非公開メソッドに集め、`set` が派生クラスの `add` を呼ばずに追記する挙動を保ちました（`addAndSet_checkNameBeforeValue`、`set_rejectsNullWithoutReplacingMember`、`set_appendsWithoutCallingOverriddenAdd`）。
- `Json.value` は非有限値の判定と例外を `checkFinite(double)` に集め、文字列化には元の型を使って小数の精度と負のゼロを保ちました（両型の `failsWithInfinity` と `cutsOffPointZero` を拡張）。
- **提案**　`LinkedHashMap` 単独への置換は見送ります。`{"a":1,"a":2}` の末尾の `a` を `set` で更新し、`remove` すると最初の 1 が再び読めます。同名キーを上書きすると、この値が失われます。
