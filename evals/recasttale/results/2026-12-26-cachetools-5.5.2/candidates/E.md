Python 3.10.11 で関連テスト128件（test_cache_policies.py の追加5件を含む）が変更前後とも成功し、git diff --check も通りました。4〜6の例はメモリ上で確認しました。

1. `cached` の保存処理4か所を `_decorators.py` のロック別2関数に集約し、統計の有無にかかわらず計算中の先行書き込みをロックありなら優先し、なしなら上書きします（test_concurrent_insert、test_oversized_result、test_store_lock_failure）。
2. 両クラスの `popitem` は時刻を固定する `_TimedCache` に集約し、各クラスは固有の辞書から最後の利用が最も古いキーを選ぶだけにして、期限切れの除去から取り出しまで同じ時刻を使います（test_popitem_after_expiry）。
3. FIFO・LFU・LRU の生成分岐を既存の `_cache` と同じ func.py の `_size_cache` にまとめ、直接適用時は容量128で指定の方式を使い、上限なしでは辞書を使います（test_cache_policy）。
4. `cachedmethod` は現状を維持します。保存時のロック取得で ValueError が起きると `cached` は例外を伝え、`cachedmethod` は計算値42を返しました。ロックなしの代入だけを共有する利点も小さいと判断しました。
5. 期限判定は等号で失効する短い比較 `time < expires` を各所に残し、走査も分けます。時刻0に同じキーを2から4へ更新すると、TTL 2の連結リストは時刻2に新値を返し、値を寿命に使う TLRU のヒープは旧項目を飛ばして時刻4に新値を返しました。
6. `rr_cache` は容量1で追い出すときだけ指定の choice が呼ばれ、上限なしでは辞書を使うため、choice を固定した生成関数を渡して3に含めることを勧めます。`ttl_cache` は上限なしでも TTL 2で時刻0と2の同じ入力がともにミスとなるため、専用の生成処理を残すことを勧めます。
