Python 3.10.11 で回帰テストを含む関連82件を実装変更の前後に実行し、どちらも81件成功、1件はバージョン条件でスキップ。全件は依頼側で別途実行予定です。

1. `chunked` と `sliced` は strict の検査を一つにまとめ、先頭の完全な塊を返した後に、それぞれ固有の文言で失敗することを確認しました（`test_strict_partial_chunk`、`test_odd_and_strict`）。
2. `one` と `only` は2件目の検出と例外生成を共有し、指定された例外インスタンスをそのまま送出して3件目を残します（`test_too_long_instance`）。
3. `split_after` は追加直後の空判定を除き、末尾の出力を一箇所に集め、上限到達後に述語を呼ばないことを確認しました（`test_stop_testing_after_limit`）。
4. `is_sorted` は隣接する値の比較方向を明示し、昇順・降順と strict の全組み合わせで最初の違反後に入力を消費しません（`test_short_circuit`）。
5. `filter_except` と `map_except` は分離を推奨します。`int` と入力 `['0', '1']` で最初の出力後に `throw(ValueError)` すると、前者は例外を伝播し、後者は捕捉して整数の1を返しました。
6. `unique_everseen` と `duplicates_everseen` は分離を推奨します。`['A', 'a', 'a']` に小文字をリストに包むキーを使うと、前者は初出の `['A']`、後者は重複の `['a', 'a']` を返し、共通化するとハッシュ不可のキーの処理に加えて出力条件の切り替えが必要になります。
7. 添字補正と範囲検査は比較演算子の違いを保ち、組合せ2関数は recipes、直積と順列は more に集約し、4関数とも負の下限と範囲外の両端を確認しました（`test_index_bounds`）。
8. `batched` は独自のタプル生成ループに検査が収まり、3.13以降は標準実装に委譲するため変更を見送りました。3.10では `'abc'` を2件ずつ strict で読むと、次の取得で `batched(): incomplete batch` が出ました。
9. `zip_equal` と strict の `grouper` は既に検査を共有しています。長さの分かるリスト同士では前者が呼び出し時に、端数のある後者は取得時に `UnequalIterablesError` を送出し、`transpose` は取得時に標準の `ValueError` を送出したため統一を見送りました。

Ruff の lint・整形検査、compileall、差分の空白検査は成功しました。既存の zip_equal 廃止予告を確認しました。Flit、Twine、stubtest は未導入のため、配布物のビルド・検査と型スタブ照合は未実施です。
