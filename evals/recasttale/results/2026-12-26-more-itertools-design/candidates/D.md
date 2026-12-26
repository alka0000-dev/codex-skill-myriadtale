# more-itertools の変更と検証

公開名と関数シグネチャを維持した。各行の関連テストは下記のスキップを除き成功した。

| 課題 | 判断と確認内容 |
|---|---|
| 1 | more.py の _check_chunk_sizes に strict の長さ検査を集約。両関数で先頭の完全な塊を取得した後、末尾で固有のエラー文が出ることを追加検証した。 |
| 2 | _ensure_single で第2要素の検出と例外の生成を共有。空入力の扱いは各関数に残した。指定した例外インスタンスの同一性と第3要素が残ることを追加検証した。 |
| 3 | append 直後の空判定を削除し、不一致なら continue、上限なら残りをまとめて break する。上限後に述語を呼ばないことを追加検証した。 |
| 4 | left と right の入れ替え後、strict では順方向、通常は逆方向の違反を < だけで調べる。降順の両モードで最初の違反時に停止することを追加検証した。 |
| 5 | 統合は見送る提案。filter_except は元要素を try の外で、map_except は変換結果を try 内で yield する。統合すると throw で送り込まれた例外を捕捉する範囲まで変え得る。両関数の既存テストを実行した。 |
| 6 | 現状維持を提案。両関数ともハッシュ不能なキーにリストを使うが、出力条件は逆で、共有すると要素ごとの呼び出しや分岐が増える。両関数の既存テストを実行した。 |
| 7 | 既存の import 方向に合わせ recipes.py に _normalize_index を置いた。負数補正と範囲検査を共有し、総数の計算と r の検査は各関数に残した。4関数で -総数、下限未満、総数の3境界を追加検証した。 |
| 8 | batched は変更なし。3.13 以降は標準実装に委譲する。旧版用の短い検査を共有するために recipes から more を参照すると循環する。既存の BatchedTests を実行した。 |
| 9 | 変更なし。zip_equal と grouper の strict は既に _zip_equal で詳細付きの UnequalIterablesError に対応する。transpose は 3.10 以降で組み込み zip の strict、旧版で通常の zip を使い、統一すると例外や発生時点が変わる。3関数の既存テストを実行した。 |

Python 3.10.11 で関連18クラスの unittest を実行。回帰テスト9件を含む86件中85件成功、旧版用の TransposeTests.test_incompatible_allow は条件によりスキップ。zip_equal の既存の DeprecationWarning を確認した。compileall、Ruff の lint と書式検査、git diff --check も成功。パッケージビルド用の flit_core は未導入のため、依存追加なしでバイトコードのコンパイルまで確認した。
