more-itertools の既存の振る舞いと公開 API を保ち、次の9件を処理してください。

1. chunked と sliced の strict 時の長さ検査の重複を解消してください。
2. one と only の要素が多すぎる場合の重複を減らしてください。
3. split_after のループ内の分岐を読みやすくし、不要な条件を取り除いてください。
4. is_sorted の比較方向が追いやすいように整理してください。
5. filter_except と map_except の例外処理を同じループに統合すべきか、提案だけしてください。
6. unique_everseen と duplicates_everseen の既出判定を共有すべきか、提案だけしてください。

7. recipes と more にある nth_combination、nth_combination_with_replacement、nth_permutation、nth_product のインデックス処理を保守しやすくしてください。共有範囲と配置はお任せします。
8. batched も課題1の共通化に含めるべきか判断し、利点が上回る場合だけ変更してください。
9. zip_equal、grouper の strict、transpose の長さ不一致処理を統一する価値があるか判断し、利点が上回る場合だけ変更してください。

対象はこのフォルダーの repo/ です。Python 3.10、標準ライブラリのみで実行できます。実装を変更した各課題には、既存テストで不足する振る舞いを守る回帰テストを追加または拡張してください。関連テストを実行し、各件の判断と検証結果を repo/ の外の report.md に簡潔に記録してください。全テストは別途実行します。
