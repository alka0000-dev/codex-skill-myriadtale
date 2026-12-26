Python 3.10.11 の関連テストは回帰テスト追加後、実装変更の前後とも80件成功、1件はバージョン条件でスキップ。既存の zip_equal 非推奨警告あり。コンパイル、Ruff の検査・整形確認、git diff --check は成功。全テストは別担当。Flit と stubtest は未導入のため未実行。

1. chunked と sliced の長さ検査を _strict_chunks に集約。正常な先頭を返した後の例外と各メッセージ、chunked の n=None の即時拒否を既存の strict テストで確認した。
2. one と only の2件目の取得と例外生成を _check_no_more に集約し、指定した例外そのものを送出して3件目を残すことを test_custom_too_long_consumption で確認した。
3. split_after は追加直後の空判定を削り、残りの出力をループ後にまとめた。test_stop_at_limit で上限到達後に先読みや述語の再評価がないことを確認した。
4. is_sorted は前後の要素を示す名前を使い、厳密比較と逆順の検出を分けた。test_comparison_order で全4通りの比較方向と短絡を確認した。
5. filter_except と map_except は別ループを維持する。int と入力 ['1', '2'] で初回取得後に throw(ValueError()) を呼ぶと、前者は例外を伝播し、yield も捕捉範囲に含む後者は 2 を返した。
6. 既出判定の共有は見送る。str.lower を指定して ['A', 'a', 'a'] を渡すと unique_everseen は ['A']、duplicates_everseen は ['a', 'a'] を返した。判定を切り出すと全要素に呼び出しが増え、ハッシュ可能なキーで yield 中の TypeError を捕捉する範囲も変わり得る。
7. 4関数の負の整数インデックス補正と範囲検査を recipes._normalize_index に集約し、既存の依存方向と各関数の件数計算を維持した。NthIndexTests.test_boundaries で負の下限、末尾、両側の範囲外を確認した。
8. batched は独立を維持。3.10 では 'abc' を2件ずつ処理すると ('a', 'b') の次に固有の incomplete batch エラーが出た。3.13 以降の標準実装への委譲と、recipes から more への逆依存を避ける利点を優先した。
9. zip_equal と grouper の strict は既に _zip_equal を共有する。長さ2と1の列では zip_equal は呼び出し時に長さ付きの UnequalIterablesError、transpose は先頭取得後に標準の ValueError を送出した。grouper も端数で先頭組の後に UnequalIterablesError となり、統一すると例外や発生時点の維持が複雑になるため見送った。
