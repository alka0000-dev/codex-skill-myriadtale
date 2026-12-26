# 評価条件と再検証方法

## 対象と隔離

- [more-itertools v10.7.0](https://github.com/more-itertools/more-itertools/tree/28ab73678adc39eacc2610bd67c1c4a37def6c28) を浅く取得して6つの Git 作業コピーに複製した。差分中の上流コードには [上流の MIT ライセンス](LICENSE-upstream) が適用される。
- 対象の RecastTale は Develop 側の作業ツリーからコピーした。SKILL.md の SHA-256 は `7ff766e997ea491960bfd32f1494cc9a250058b204b0e0a738f8b827fabf176b`。評価中に Skill は更新していない。
- [RefineTale の評価](https://github.com/alka0000-dev/codex-skill-refinetale/blob/main/evals/large-feature/README.md) と同様、固定リビジョン、実装の差分、正しさの検証、匿名採点を採用した。対象と課題は別に選定した。上流に既存テストが多く、遅延評価や停止位置を観測できる Python ライブラリを選んだ。
- 会話を引き継がないエージェントを起動した。同一の親モデルと推論設定で、A・D・F は Skill なし、B・C・E は作業コピーの隣に skill/ として設置。各回で [同一の依頼](tasks.md) をまとめて処理し、成果物としてパッチと報告を保存した。終了時の一文は採点しない。

共通の指示は次のとおり。なしでは Skill の読み込み文を省いた。D は隣の split_before に誤って変更を加え、復元方法を問い合わせた。元のコードを Git で読み取る方法のみ案内した。最終差分に当該変更が残っていないことを確認した。

> 独立評価です。日本語で対応。cwd の work/public/ID 内のみ使用。ネットワーク・他のSkill参照・Git書き込み・依存追加は禁止。skill/SKILL.md を全文読み $recasttale を使用してください。tasks.md の依頼を実施してください。最終回答は完了状況1文のみ。

## 正しさと回帰テスト

1. [replay.py](replay.py) は固定コミットから一時クローンを作り、差分を適用する。git diff --check、コンパイル、wheel ビルド、Ruff、unittest discover を実行する。変更のない上流と全候補で同じ Python バージョンによるスキップが1件ある。
2. [observe.py](observe.py) は長さ検査36例、要素数20例、分割20例、整列24例を比較する。戻り値と例外の型・文言、反復子の取得・消費、述語やキーの呼び出し順など、各入力に関係する観測点を記録する。実行者には比較スクリプトを渡していない。
3. [mutations.py](mutations.py) は一時クローン内の実装を上流へ戻し、テスト差分だけを残す。変更前に通ることを確かめ、9種類の不具合を元の実装にメモリ上で一つずつ入れ、対象6クラスを別プロセスで実行する。例外や検証失敗を検出として数える。上流の対象テストだけで既に検出した3種類を除く6種類で追加価値を比較する。全テストスイートで変異を検査したわけではない。
4. [audit.py](audit.py) は各作業コピーで書式、型スタブの整合、coverage によるパッケージの行カバレッジを検査する。これらは上流CIの一部に相当する。複数OS・Python版、ドキュメントビルド、配布物公開、実行速度は対象外。

## 匿名判定

別のエージェント2体に依頼文と匿名のパッチ・報告だけを提示した。一方は番号順、他方は逆順に読んだ。各1点で、実装4件の達成、不要な抽象化や変更範囲の逸脱がないこと、提案2件の実装に即した理由、提案両方の具体例と実測結果、消費位置と評価時点を固定する回帰テストを判定した。最後の2項目は付加価値であり、元の依頼の必須要件ではない。匿名番号順は D、B、F、A、E、C。各候補の判定列は [metrics.json](metrics.json) の judges にある。実行時の読み込み履歴や時刻を採点していない。

## 再実行

Windows、CPython 3.10.11、flit_core 3.12.0、Ruff 0.4.5、mypy 1.15.0、coverage 7.8.0 を使用した。信頼できるコードと差分に限定し、依存を導入した専用環境でこのディレクトリから実行する。下記の作業先は未使用のパスを指定する。GitHub への書き込みは不要。

```powershell
git clone --depth 1 --branch v10.7.0 https://github.com/more-itertools/more-itertools.git base
python -B replay.py base
foreach ($id in 'A','B','C','D','E','F') {
    git clone --no-local base "$id/repo"
    $patch = (Resolve-Path "candidates/$id.patch").Path
    git -C "$id/repo" apply --index $patch
}
$env:MYPY_CACHE_DIR = 'NUL'
python -B audit.py base A B C D E F
```

出力は既存の [測定値](metrics.json) と照合する。Git の numstat は空行・コメント込み、報告文字数は改行を LF に統一して前後の空白を除いた値。新規生成や匿名採点そのものの再現は含まない。
