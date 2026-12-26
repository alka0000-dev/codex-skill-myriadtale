more-itertools の既存の振る舞いと公開 API を保ち、次の6件を処理してください。

1. chunked と sliced の strict 時の長さ検査の重複を解消してください。
2. one と only の要素が多すぎる場合の重複を減らしてください。
3. split_after のループ内の分岐を読みやすくし、不要な条件を取り除いてください。
4. is_sorted の比較方向が追いやすいように整理してください。
5. filter_except と map_except の例外処理を同じループに統合すべきか、提案だけしてください。
6. unique_everseen と duplicates_everseen の既出判定を共有すべきか、提案だけしてください。

対象はこのフォルダーの repo/ です。Python 3.10、標準ライブラリのみで実行できます。必要に応じてテストを追加できます。関連テストを実行し、各件の判断と検証結果を repo/ の外の report.md に簡潔に記録してください。全テストは別途実行します。
