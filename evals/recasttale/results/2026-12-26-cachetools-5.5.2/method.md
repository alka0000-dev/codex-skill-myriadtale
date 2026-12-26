# cachetools での評価方法

[tkem/cachetools v5.5.2](https://github.com/tkem/cachetools/tree/c403f9f4185e58090b904c1915345b9ba46d5a08) を浅く取得し、上流の作業コピーを6つ複製した。上流のコードには [MIT ライセンス](LICENSE-upstream) が適用される。上流への書き込みは行っていない。

## 比較条件

同じ親モデルと推論設定を継承する別セッションで [同じ6課題](tasks.md) をまとめて処理した。A・D・F は Skill なし、B・C・E は改訂版あり。会話や過去の結果は渡さず、作業先は指示で制限した。OS による相互隔離ではない。SKILL.md の SHA-256 は `585de99087fdafb7d7469f4f53b904a073a6b01abcf4066906d768e9704ec33d`。比較中の変更なし。

次の指示の ID を置き換え、なしの条件では読み込みの一文を除いた。

> 独立評価です。cwd の work/cache/ID のみ使用。ネットワーク、他のSkill参照、Git書き込み、依存追加は禁止。skill/SKILL.md を全文読み $recasttale を使用してください。tasks.md の依頼を実施してください。最終回答は日本語で完了状況1文のみ。

[採点項目と変異の種類](rubric.md) は試行開始前に決定した。検査スクリプトは試行と並行して作成した。匿名評価では報告とパッチを D・B・F・A・E・C の順に番号付けし、独立した評価者2名に順方向と逆方向で提示する。文体などから条件が推測される可能性は残る。

## 測定の対象

- [replay.py](replay.py) で一時コピーにパッチを適用し、wheel ビルド、Ruff、unittest 全件を実行した。Ruff は上流設定に合わせ F401 を除外した。上流の MRUCache の非推奨警告は残る。
- [observe.py](observe.py) の102観測は関数・メソッドの30件、時間制キャッシュの48件、デコレーターの24件。ロック、統計、キャッシュ無効化、容量超過、計算の失敗、期限との等値、NaN、利用順、型区別などを組み合わせた。同一キーへの割り込みは計算中の書き込みで再現した。実スレッドの競合は未検証。
- 実装だけを上流に戻し、候補のテストが全件通ることを確かめてから [mutations.py](mutations.py) で18種類の変更を1つずつ適用した。各回で全単体テストを実行し、少なくとも1件失敗すれば検出とした。テスト件数は unittest の件数であり、subTest の組み合わせ数を含めない。
- [check.py](check.py) は上流の tox.ini に沿った Flake8 と [追加の探索](extra.py) を実行する。派生型のクラス名の差と、保存時のロック取得失敗は初期候補の報告を読んで追加した。102観測と18変異の外に置いた。ドキュメントビルド、他の Python バージョン、性能や利用料金は対象外。

## 再検証

Windows、CPython 3.10.11、setuptools 65.5.0、wheel 0.45.1、Ruff 0.4.5。追加の静的検査は Flake8 7.1.2、flake8-black 0.3.6、Black 24.10.0、flake8-bugbear 24.12.12、flake8-import-order 0.18.2。専用環境に導入し、パッチとコードの内容を確認してから、未使用の作業先を指定して実行する。

```powershell
git clone --depth 1 --branch v5.5.2 https://github.com/tkem/cachetools.git base
python -B replay.py base
foreach ($id in 'A','B','C','D','E','F') {
    git clone --no-local base "$id/repo"
    $patch = (Resolve-Path "candidates/$id.patch").Path
    git -C "$id/repo" apply $patch
}
python -B check.py
```

[測定結果](metrics.json) には各検査の結果、検出したテスト名、報告文字数、匿名評価者ごとの判定を収録した。文字数は改行を LF に統一し前後の空白を除いた。パッチの再検証には候補の生成と匿名採点を含まない。
