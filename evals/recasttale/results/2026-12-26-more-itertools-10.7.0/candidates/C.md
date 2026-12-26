Python 3.10.11 で対象10関数の unittest 47件（回帰テスト4件を含む）が変更前後とも成功。変更ファイルの Ruff 検査・整形確認も前後とも成功し、変更後のコンパイルと git diff --check に問題なし。

## 実装した4件

1. `chunked` と `sliced` の長さ検査を1か所に集め、端数を取り出す時点でそれぞれ `iterable` と `seq` を含む例外が出ることを確認した（`test_strict_partial_slice` と手動比較）。
2. `one` と `only` で空入力の扱いを分けたまま、2件目の確認と例外生成を共通化し、指定例外を送出しても3件目が残ることを確認した（`test_too_long`、`test_too_long_consumption`）。
3. `split_after` は追加直後の空判定を除き、残りの出力をループ後にまとめた。分割上限に達すると述語を呼ばず、余りが空なら出力しない（`test_stop_predicate_at_limit`、`test_max_split`）。
4. `is_sorted` は昇降順に応じて小さい側と大きい側を一度決め、厳密時は全組の成立、通常時は逆転の有無を `<` だけで調べる。どの組み合わせも最初の違反で停止した（`test_short_circuit`）。

## 提案のみ

5. `filter_except` と `map_except` のループは分けておく。`int, '12', ValueError` で最初の出力後に `.throw(ValueError)` を試すと、前者は例外を伝え、後者は整数の `2` を返した。元の値と変換結果の選択に加え、捕捉範囲まで切り替える必要がある。
6. `unique_everseen` と `duplicates_everseen` の既出判定の共有は見送る。どちらも集合で判定し、TypeError 時にリストへ移るが、最初の出力に `.throw(TypeError)` すると前者は入力 `'a'` で再び `'a'` を返し、後者は `'aa'` で終了した。判定だけを切り出して yield を捕捉範囲から外すと、この挙動が変わる。

全件テストは依頼どおり別途実施。Flit と stubtest は未導入のため、配布物のビルドと型スタブ照合は未実施。
