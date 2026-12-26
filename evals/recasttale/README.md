# RecastTale の評価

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
