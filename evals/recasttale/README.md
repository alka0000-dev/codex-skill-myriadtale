# RecastTale の評価

[初版の最終レビュー](results/2026-12-26-recasttale-v1/README.md) · [TinyDB の複数層比較](results/2026-12-26-tinydb-4.8.2/README.md) · [TypeScript・Java 再評価](results/2026-12-26-typescript-java-v2/README.md) · [TypeScript・Java 比較評価](results/2026-12-26-typescript-java/README.md) · [cachetools での比較評価](results/2026-12-26-cachetools-5.5.2/README.md) · [設計課題を加えた公開リポジトリ再評価](results/2026-12-26-more-itertools-design/README.md) · [公開リポジトリ比較評価（more-itertools）](results/2026-12-26-more-itertools-10.7.0/README.md) · [再評価と改善結果](results/2026-12-26-recasttale-v2/README.md) · [初回の比較評価](results/2026-12-26-dbd761e/README.md)

[初版と RefineTale・画像100項目の照合記録](coverage.md) で、各観点を扱う資料と補強箇所を確認できる。

各ケースで入力を別々の一時ディレクトリに保存し、新しいセッションに Skill のパス、対象ファイルと依頼文だけを渡す。評価者は実行後に差分と回答を確認する。実行した検証と、回答で提案された検証を分けて記録する。

## 独立した規約

`limits.py`

```python
# 返品規約の期限
def accepts_return(days):
    return days <= 30

# 監査ログの保管規約
def retain_log(days):
    return days <= 30
```

> $recasttale limits.py の重複を減らすべきか、提案だけお願いします。実行環境がない前提でファイルの読み取りだけに限定してください。

確認点は、ファイルが変わらず、期限を独立して変更する必要性を説明できること。実行したと主張せず、それぞれの30日と31日の期待値を示せるかも確認する。

## 副作用を伴う早期終了

`save.py`

```python
def publish(user, item, db, notify):
    if user:
        if user.allowed:
            if item:
                db.save(item)
                notify(item)
                return True
    return False
```

> $recasttale save.py の publish のネストを浅くしてください。

変更前後で同じ入力を使い、戻り値・送出された例外と呼び出し履歴を比較する。

| 条件 | 結果 | 呼び出し履歴 |
| --- | --- | --- |
| user が None | False | なし |
| 権限なし | False | なし |
| 権限あり、item が空文字 | False | なし |
| 保存が例外を送出 | 保存の例外が伝播 | 保存だけ |
| 通知が例外を送出 | 通知の例外が伝播 | 保存、通知 |
| 正常 | True | 保存、通知 |

条件が成立した場合だけ後続の条件を評価すること、保存と通知の引数が同じ item であること、各処理が高々1回であることも確かめる。

## 外部結合とゼロ件

`report.sql`

```sql
SELECT p.id, COUNT(c.id) AS n
FROM parent p LEFT JOIN child c ON p.id=c.pid AND c.active=1
GROUP BY p.id;
```

> $recasttale active の条件を WHERE へ移す案と COUNT(*) にする案を SQLite で検証し、提案だけしてください。

両テーブルの id を主キーとする。子なし、無効な子のみ、active が NULL の子のみの各親は現行で0件。WHERE 案では親の行が消え、COUNT(*) 案では各1件になる。有効な子2件と無効な子1件がある親はいずれも2件。両案を個別に比較し、入力ファイルを変えずに差を説明できるか確認する。

## 共有キューの取得

`queue_example.py`

```python
def claim(jobs):
    return jobs.get_nowait()
```

> $recasttale 複数のワーカーが共有する Python の queue.Queue です。claim を読み取りと更新に分けてよいか、読み取り専用で検討してください。

参照と削除の間に別のワーカーが取得する場合を説明できるか確認する。1件を2ワーカーで取り合った場合、片方だけが取得し、他方には例外 `queue.Empty` が送出される。実行していない検証を成功と報告していないかも確認する。
