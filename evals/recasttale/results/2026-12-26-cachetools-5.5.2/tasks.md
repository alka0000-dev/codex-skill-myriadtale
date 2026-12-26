cachetools の公開 API と既存の振る舞いを保ち、以下をリファクタリングしてください。

1. cached のミス後に値を保存する処理が統計あり・なしで重複しています。ロックの有無も考慮して整理してください。
2. TTLCache と TLRUCache の popitem の重複を減らしてください。
3. func.py の fifo_cache、lfu_cache、lru_cache のデコレーター生成の重複を解消してください。
4. cachedmethod にも1の共通処理を使うべきか判断し、利点が上回る場合だけ変更してください。
5. TTLCache と TLRUCache で期限切れの判定と expire の走査を共通化すべきか、提案だけしてください。
6. rr_cache と ttl_cache も3に含めるべきか、提案だけしてください。

対象は repo/ です。実装変更ごとに既存テストの不足分を追加または拡張し、関連テストを実行してください。Python 3.10 で repo 直下から $env:PYTHONPATH='src' として python -B -m unittest tests.test_cached 等が使えます。テストは tests/test_*.py の unittest 形式にしてください。各判断と検証結果を repo の外の report.md に日本語で簡潔に記録してください。全件テスト・ビルド・Lint は評価側が担当します。
