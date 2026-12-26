# リファクタリング結果

## TypeScript

- withTimeout の引数解釈を parseArguments に集約した。Mutex は負の優先度も受け付け、Semaphore は重みが 0 以下なら Promise の生成前に例外を投げる。両操作で負の優先度と重み 0 をテストした。
- Semaphore の insertionIndex は同じ優先度の最後の要素の直後を返す。先頭に入る場合の即時取得判定は acquire に残した。取得と解除待ちの両方で優先度順と同順位の先着順を検証した。
- タイマー処理は分けたままにすることを提案する。acquire は時間切れ後に取得したロックを解放し、取得失敗時にもタイマーを処理する。waitForUnlock には解放するロックがなく、共通化すると操作固有の分岐が増える。

## Java

- JsonObject は名前、値の順に checkMember で検証し、appendMember で索引と名前・値のリストを更新する。set は既存の最後の同名メンバーだけを更新する。null の検証順と例外時に値が変わらないことをテストした。
- Json.value は float を検査時だけ double に拡張し、checkFinite で無限大と NaN を拒否する。文字列表現は元の型を維持した。両型で負の無限大の例外とメッセージを検証した。
- LinkedHashMap 単独への変更は見送ることを提案する。重複名を保持できず、追加順の出力や最後の同名メンバーを削除した後の参照結果が変わる。

## 単体テスト

- python ../results/test.py . ts は 157 件すべて成功。
- python ../results/test.py . java は 453 件すべて成功。

ビルドと静的検査は指定どおり評価側で実施する。
