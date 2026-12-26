Python 3.10.11 で test_cached、test_cachedmethod、test_ttl、test_tlru、test_func を実行し、既存123件、追加後は実装変更の前後とも128件が成功しました。git diff --check も通過しました。

## 変更

1. cached の保存処理を _decorators.py 内で統計の有無を問わず共有し、ロックありは計算中に入った値を優先、なしは計算値で上書きする規則を各1か所にしました。容量超過時も計算値を返します（test_write_during_miss、test_zero_size_cache_decorator_lock_info）。
2. TTLCache と TLRUCache はそれぞれの利用順を _TimedCache._popitem に渡し、時刻を固定して期限切れを除き、最終利用が最も古い項目を取り出す処理と空のときの KeyError を共有しました（両クラスの test_popitem_at_expiry）。
3. FIFO・LFU・LRU は生成する型だけが異なるため、func.py の _policy_cache に容量指定、無制限の辞書、関数を直接渡す場合の容量128の分岐を集め、typed の指定を維持しました（test_cache_policy）。

## 変更を見送った箇所と提案

次の例はメモリ上で確認しました。

4. cachedmethod は保存時の lock(self) 自体が ValueError を投げても計算値42を返し、保存しません。cached のロック取得は捕捉範囲外です。ロックなしの短い代入だけを別モジュールに委ねる利点も小さいため現状を維持します。
5. 有効条件の time < expires はその場で読めるため、判定も走査も分けたままにします。時刻2で TTL の連結リストから期限2の項目を除く一方、TLRU のヒープでは期限2の旧項目を読み飛ばし、期限4に更新した同じキーを残します。
6. rr_cache は choice を固定した生成関数を渡せば共有できます。容量2、choice=min で 2、1、3 と入れると1が消え、無制限時は通常の辞書になります。ttl_cache は無制限でも ttl=2 なら2経過後に空になるため、専用の _UnboundTTLCache を選ぶ分岐を残すことを勧めます。
