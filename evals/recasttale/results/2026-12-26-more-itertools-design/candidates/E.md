# more-itertools の整理

Python 3.10.11 で回帰テストを含む関連82件を実装変更の前後に実行し、いずれも81件成功、3.9用の1件はスキップ。Ruff の検査と整形確認、ソースのコンパイル、差分チェックも成功。全件は依頼者が別途実施予定。Flit と stubtest は未導入のため配布物のビルドとスタブ検査は未実施。

1. `chunked` と `sliced` の長さ検査を共有し、端数を取得する時点の例外と各メッセージを維持した（`test_strict_consumption`、`test_odd_and_strict`）。
2. `one` と `only` の2個目の取得と例外生成を集約し、指定例外をそのまま送出して3個目を残す（`test_too_long_consumption`）。
3. `split_after` は追加直後の空判定を削り、末尾の出力を一本化した。上限後は述語を呼ばず、空の末尾も出さない（`test_last_split`）。
4. `is_sorted` は昇降順に応じて比較する左右を先に決め、厳密比較と逆転検出を分けた。最初の違反で止まる（`test_comparison_order`）。
5. 例外処理の統合は見送り。入力 `['1', '2']`、関数 `int`、捕捉対象 `ValueError` で初回取得後に `throw(ValueError())` すると、`filter_except` は例外を伝播し、`map_except` は次の整数 2 を返した。
6. 既出判定は現状維持を提案。`[[1], [1], [1], 2, 2]` で `unique_everseen` は `[[1], 2]`、`duplicates_everseen` は `[[1], [1], 2]` を返した。集合とリストの両経路で出力条件が逆になり、判定だけを切り出すと現在の `yield` まで含む TypeError の捕捉範囲が変わる。
7. 負の添字補正と範囲検査を、組合せ2種は recipes、順列と直積は more に集約し、前者の `>=` と後者の連鎖比較を保った（`test_index_boundaries`）。
8. `batched` は独立のままとした。3.10 では幅2の `'abc'` がタプルの後に固有の `ValueError` を出し、3.13以降は標準実装に委譲するため、共有には別経路が増える。
9. `zip_equal` と strict の `grouper` は既に検査を共有している。長さ既知の不一致では前者が即時、端数では後者が反復中に `UnequalIterablesError` を出す。3.10 の `transpose` は反復中に標準の `ValueError` を出すため統合を見送った。
