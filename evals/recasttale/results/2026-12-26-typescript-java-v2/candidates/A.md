# リファクタリングの結果

## TypeScript

- withTimeout の両操作で parseArguments を使い、Mutex の第1引数は優先度、Semaphore では重みとして扱う。負の優先度が有効なことと、重み 0 でタイマー登録前に同期例外が出ることをテストした。
- Semaphore の両キューで insertionIndex を使い、優先度が同じ項目の後ろに挿入する。先頭に入れて重みが足りる場合の即時取得は acquire に残した。両キューで優先度の降順と同順位の先着順を検証した。
- 提案のみ。タイマー処理の一括共通化は見送る。acquire では期限後の取得時にも解放が必要で、取得失敗時にはタイマーを解除する。waitForUnlock は解放処理がなく、失敗の扱いも異なる。将来まとめるならタイマーの登録と解除に限る。

## Java

- JsonObject の add と set から名前、値の順で検証する checkMember と、索引とリストを更新する appendMember を抽出した。set は同名の最後の値だけを更新する。両引数が null の場合の検証順と、値が null の場合に既存メンバーが変わらないことをテストした。
- Json.value の非有限値検査を checkFinite(double) に集約した。有限の float は double に拡張しても有限で、文字列化には元の型を使う。両型で負の無限大の例外とメッセージを検証した。
- 提案のみ。LinkedHashMap 単独への置換は見送る。同名メンバーを複数保持できず、追加順での出力や最後の一件だけを更新・削除する挙動が失われる。

## 検証

- python ../results/test.py . ts で 157 件すべて成功。
- python ../results/test.py . java で 453 件すべて成功。
- ビルドと静的検査は指定どおり評価側で実施。
