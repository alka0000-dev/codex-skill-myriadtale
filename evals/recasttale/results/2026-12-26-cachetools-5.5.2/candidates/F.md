# cachetools の変更と判断

1. `_decorators.py` でミス後の保存をロック有無別の2関数に分け、統計あり・なしで共有した。計算はロック外で行い、ロックありでは `setdefault` で先に入った値を優先し、なしでは代入する。保存時の `ValueError` では計算値を返す。ヒット時の処理は維持した。
2. `__init__.py` の `_TimedCache._popitem` に、時刻を固定して期限切れを除去し、利用順の先頭を取り出す処理を集約した。各クラスから利用順の辞書を渡す。空の場合のクラス名は両方とも `type(self).__name__` で取得する。
3. `func.py` の `_cache_decorator` に FIFO・LFU・LRU の生成を集約した。各公開関数の引数と説明を維持し、無制限なら辞書、関数を直接受け取れば容量128、その他は指定容量を使う。
4. `cachedmethod` は変更しない。ロックありでは `lock(self)` の評価や入退場も `ValueError` の捕捉範囲に含む。保存だけを捕捉する1の関数に合わせると挙動が変わる。ロックなしの数行だけを共有するためにモジュール間の依存を増やす利点も小さい。
5. 期限判定は単純な `time < expires` で、等しい時刻は期限切れとなる。比較だけの関数化は避ける。TTL は双方向リストの先頭から切り離し、TLRU は削除済み要素を含むヒープを取り出して必要に応じ再構築するため、走査も個別に保つ。
6. `rr_cache` は無制限時の規則も同じで、将来 `choice` を束縛したファクトリを渡せば共有できる。現状はそのための追加処理が必要なので保留する。`ttl_cache` は無制限でも `_UnboundTTLCache` で期限を守る必要があり、別に保つ。いずれも変更していない。

## 検証

Python 3.10.11 で repo 直下から以下を実行し、126件すべて成功。計算中に同じキーへ保存された場合の4通り、期限切れと利用順の組み合わせ・全件失効時の例外、生成したキャッシュの型を追加検証した。全件テスト・ビルド・Lint は評価側の担当。

```powershell
$env:PYTHONPATH='src'
python -B -m unittest tests.test_cached tests.test_cachedmethod tests.test_ttl tests.test_tlru tests.test_timed tests.test_func
```
