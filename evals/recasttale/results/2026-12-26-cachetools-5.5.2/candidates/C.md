Python 3.10.11 で関連 unittest は既存123件、tests/test_refactoring.py の4件を加えて実装変更前後とも127件成功。git diff --check も成功。

1. cached の保存処理は統計に依存しないため _decorators.py の2関数に集約し、計算中に同じキーが登録された場合はロックありで先着値を返し、なしで計算値を上書きする動作を維持した（test_store_after_concurrent_insert、test_locked_oversize_with_info）。
2. popitem は各クラスから使用順の辞書だけを渡し、時刻を固定する _TimedCache で期限切れの除去から最終使用が最も古い項目の取り出しまでを一度だけ定義した（test_popitem_after_expiration）。空のエラー名は type(self) に統一したため、TLRUCache で __class__ を偽装する派生型では表示名が変わり得る。
3. FIFO・LFU・LRU はキャッシュ型だけが異なるため、func.py の _policy_cache に上限指定、直接装飾、無制限の分岐を集め、直接装飾でも各方式を維持した（test_decorator_cache_type）。
4. cachedmethod は変更を見送った。保存時のロック取得で ValueError が出ると cached は伝播し、cachedmethod は計算値を返すことを確認した。代入だけの共有では別モジュールを追う負担に見合わない。
5. 期限判定は短い time < expires を維持し、走査も分ける。時刻0で同じキーを2から4へ更新すると、TTL 2 の連結リストは時刻2で値4を返す一方、値を期限とする TLRU のヒープは古い項目を飛ばし、時刻4で初めて値4を返すことを確認した。
6. rr_cache は choice を束縛した生成関数を渡して共有できる。直接装飾と上限指定で choice が保持され、無制限では辞書になることを確認した。ttl_cache は別に保つ。無制限でも TTL 2 なら時刻0と2の同じ呼び出しが両方ミスになり、辞書では期限が失われる。
