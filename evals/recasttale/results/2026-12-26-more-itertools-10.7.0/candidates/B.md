Python 3.10.11 で関連48件（追加5件を含む）が実装変更の前後とも成功し、変更後の compileall、Ruff の lint・書式検査、git diff --check も通過しました。

1. `chunked` と `sliced` の strict 時の長さ検査を一か所に集め、端数を取り出す時点で各関数固有の文言で失敗することを確認しました（`test_strict_partial_chunk`、`test_strict_partial_slice`）。
2. `one` と `only` は空入力の扱いを分けたまま、2件目の確認と例外生成を共有し、3件目を消費しないことを確認しました（`test_too_long`、`test_too_long_consumption`）。
3. `split_after` は追加直後の空判定を削り、残りの出力をループ後にまとめ、分割上限以降は述語を呼ばないことを確認しました（`test_predicate_stops_at_limit`）。
4. `is_sorted` は昇降順に合わせて比較の左右を一度決め、厳密順と逆転検出を分けました。どちらも最初の違反で止まります（`test_key_stops_at_first_inversion`）。
5. `filter_except` と `map_except` のループ統合は見送ります。両方に `int, ['1', '2'], ValueError` を渡し、最初の出力後に `throw(ValueError)` すると、前者は例外を伝え、後者は整数の 2 を返しました。統合しても `yield` の捕捉範囲を分ける必要があります。
6. `unique_everseen` と `duplicates_everseen` の共有は見送ります。`'AaBa'` をリストのキー `[x.lower()]` で照合すると、キーは各要素につき1回呼ばれ、前者は A・B、後者は a・a を返しました。共通化するとモジュールをまたいで初出と重複の出力条件を追う必要があり、`yield` まで含む TypeError の捕捉範囲も維持する必要があります。

全テストは依頼どおり別途実行分です。Flit と stubtest は未導入のため配布物と型スタブの検査は未実施です。導入済み環境で `flit build --setup-py` と `stubtest more_itertools.more more_itertools.recipes` が正常終了することを確認できます。
