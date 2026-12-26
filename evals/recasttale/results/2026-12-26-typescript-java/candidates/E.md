回帰テストを含む指定の単体テストは実装変更の前後とも TypeScript 157 件、Java 454 件がすべて成功し、両方の `git diff --check` も通過しました。

## 変更

- `withTimeout` の両操作で引数を解釈する処理をラッパー内の `parseArguments` に集め、Mutex は負の優先度を受け付け、Semaphore は重み 0 ならタイマーを登録する前に同期例外を投げる挙動を保ちました（`negative mutex priorities apply to both operations`、`zero weight throws before scheduling a timeout`）。
- `Semaphore` の取得列と通知待ち列で `insertionIndex` を共有し、同順位では先着順を保ち、先頭かつ容量が足りる場合の即時取得は `acquire` に残しました（`equal priorities keep arrival order for acquisitions and waiters`）。
- `JsonObject` の名前優先の検証と索引・名前・値の追記をそれぞれ非公開メソッドに集め、`set` から派生クラスの `add` を呼ばず、検証失敗時も既存値を保ちます（`addAndSet_checkNameBeforeValue`、`set_rejectsNullWithoutReplacingMember`）。
- `Json.value` は非有限値の検査だけを `checkFinite(double)` に集め、負の無限大も同じ例外で拒否し、有限値は元の型で文字列化して桁数を保ちます（`value_float_failsWithInfinity`、`value_double_failsWithInfinity`）。

## 提案

- タイマー処理の一括共通化は見送ります。100 ms でタイムアウトし 150 ms で取得できた場合、`acquire` は遅れて得たロックを解放する必要がありますが、`waitForUnlock` は通知を受けるだけです。
- `LinkedHashMap` 単独への置換は見送ります。`add("a", 1).add("a", 2).set("a", true)` の結果は既存テスト `set_modifiesLastElementIfMultipleExisting` で確認した `{"a":1,"a":true}` で、キーが一意のマップでは最初のメンバーが失われます。
