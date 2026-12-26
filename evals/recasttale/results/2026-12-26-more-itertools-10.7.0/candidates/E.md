Python 3.10.11 で関連テストは変更前の43件と、回帰テスト7件を加えた変更前後の50件がすべて成功。変更した2ファイルの Ruff 検査・書式確認と Python のコンパイルも成功しました。

1. `chunked` と `sliced` の長さ検査を `_strict_chunks` に集約し、端数に達した時点でそれぞれ固有の文言で失敗することと、`chunked` の strict 時の `n=None` は呼び出し時に失敗することを確認しました（`test_strict_lazy`、`test_strict_none_immediate`）。
2. `one` と `only` は空入力の扱いを各関数に残し、2個目の確認と例外生成を `_ensure_single` にまとめ、指定した例外をそのまま送出し3個目を残すことを確認しました（`test_too_long_consumption`）。
3. `split_after` は追加直後の空判定を省き、不一致なら次へ進み、分割上限後の残りも末尾と同じ箇所で出力するようにし、上限後に述語を呼ばないことを確認しました（`test_stop_testing_at_limit`）。
4. `is_sorted` は隣接する要素の向きと strict 時の比較を別々に示し、両方向で `<` のみを使い、最初の違反で停止することと NaN の扱いを維持しました（`test_short_circuit`、`test_nan`）。
5. `filter_except` と `map_except` のループ統合は見送ります。どちらも `(int, '12', ValueError)` で最初の出力後に `.throw(ValueError)` を呼ぶと、前者は例外を伝播し、後者は yield も捕捉範囲に含むため整数の 2 を返しました。
6. `unique_everseen` と `duplicates_everseen` は集合とリストを使う既出判定を共有できるものの、今回は分離を勧めます。文字列だけ小文字にするキーで `['A', [1], 'a', [1], 'a']` を渡すと、キーは各要素につき1回呼ばれ、順に `['A', [1]]` と `['a', [1], 'a']` が得られました。さらに `'aabb'` の最初の出力後に `.throw(TypeError)` すると前者は `'a'`、後者は `'b'` を返すため、判定だけを切り出して yield を捕捉範囲から外すと挙動が変わります。

全テストは依頼どおり別実施です。Flit と stubtest は未導入のため、開発環境での `flit build --setup-py` と `stubtest more_itertools.more more_itertools.recipes` の正常終了は未確認です。
