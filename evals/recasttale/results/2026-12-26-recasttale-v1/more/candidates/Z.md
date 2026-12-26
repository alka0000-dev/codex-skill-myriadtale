# more-itertools 10.7.0 の検証

Python 3.10.11 で回帰テストを含む関連85件を変更前後に実行し、いずれも84件成功、3.9向けの1件はスキップ。zip_equal の非推奨警告は既存。compileall、Ruff の検査・書式、git diff --check は合格。全件実行は依頼どおり対象外。Flit 未導入のため配布物は未作成。

1. **変更**　more の _strict_chunks に長さ検査とエラー文を集約。chunked と sliced は各形式の生成を担う。abc を2個ずつ取得し、初回の型と次回の iterable／seq 別の例外を確認。chunked の strict 時の None は呼び出し時に拒否。
2. **変更**　more の _raise_too_long がメッセージ作成と例外選択を担当。one と only は空入力の扱いを個別に保つ。先頭2件の repr 順序、3件目の未消費、指定例外の同一性と偽値時の既定例外を確認。
3. **変更**　split_after は追加直後の空判定を削除し、分割上限に達した残りも末尾で出力。上限1の最初の出力まで先読みせず、以後は述語を呼ばないことを確認。
4. **変更**　is_sorted の比較方向を変数名と strict 分岐で明示。両方向で NaN は通常時 True、strict 時 False。最初の逆転で停止し、key は読み取った2件に各1回。
5. **提案のみ**　ループは分ける。int と文字列の 1、2 を渡し初回取得後に throw(ValueError) すると、filter_except は例外を伝播し、map_except は捕捉して整数2を返した。yield を置く位置に意味がある。
6. **提案のみ**　現状維持。[1, [1], 1, [1], 1] で unique は [1, [1]]、duplicates は [1, [1], 1]。双方で [1, 1, 1] の初回取得後に throw(TypeError) すると再び1を返す。判定だけを共有して yield を捕捉範囲から出すと、この挙動を失う。
7. **変更**　組合せ2種の負数補正と範囲検査は recipes の _combination_index に置き、既存の more から recipes への依存方向を維持。直積・順列のみが使う _normalize_index は more 内。各入口には件数計算と固有の引数検査を残した。全4種で負の端点と両側の範囲外、該当3種で r の優先を確認。比較式の違いは r=0、index=NaN で組合せが空タプル、順列が IndexError になるため維持した。
8. **見送り**　strict で n=0 の batched は初回取得で ValueError、chunked は空。recipes のタプル生成と検査は同じループで完結し、3.13以降の標準実装への委譲もあるため、共通化の利点は小さい。
9. **見送り**　zip_equal と strict の grouper は既に _zip_equal を共有。長さ2と1の文字列で zip_equal は即時に詳細付き UnequalIterablesError、transpose は最初の列を返してから標準の ValueError。grouper は abc を2個ずつ取り出すと2回目に UnequalIterablesError。統一すると例外の型や発生時点を分ける追加処理が要る。
