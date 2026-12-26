回帰テスト追加後、実装の変更前・変更後ともに指定の単体テストは TypeScript 156 件、Java 453 件がすべて成功しました。

## TypeScript

- `withTimeout` の両操作で引数を解釈する `parseArguments` をラッパー内のモジュールに置き、Mutex の負の優先度と Semaphore の重み省略時の優先度をそのまま渡し、重み 0 はタイマーを作る前に同期例外にします（`forwards priority alone…`、`rejects zero weight…`）。
- `Semaphore` の両キューで同順位の末尾を探す規則を `insertionIndex` に集め、先頭に入れて重みが足りるときの即時取得は `acquire` に残しました（`orders queued acquisitions and waiters by priority then arrival`）。

**提案**　タイマー処理の統合は見送ります。期限後に取得が成功すると `acquire` はロックを返却しますが、`waitForUnlock` は通知を受けるだけです。後者には元の Promise の拒否を転送する処理もなく、共通の例外処理を入れると失敗の伝わり方が変わります。

## Java

- `JsonObject` 内の `checkMember` で名前を先に検証し、`appendMember` に索引・名前・値の更新を集め、`set` だけが既存の同名メンバーの最後を更新する挙動を保ちました（`addAndSet_validateNameFirstAndPreserveMembersOnFailure`、`set_modifiesLastElementIfMultipleExisting`）。
- `Json.value` は float を正確に表せる double で非有限値を検査する `checkFinite` を共有し、文字列表現の精度を変えないよう変換は各型に残しました（`value_float_failsWithInfinity`、`value_double_failsWithInfinity` に負の無限大を追加）。

**提案**　`LinkedHashMap` 単独への置換は見送ります。`add("a", 1).add("a", 2).set("a", true)` の結果は `{"a":1,"a":true}` です。名前をキーにすると最初の値が失われます。
