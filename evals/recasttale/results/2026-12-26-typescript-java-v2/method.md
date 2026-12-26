# TypeScript・Java 再比較の手順

## 固定した対象

- [DirtyHairy/async-mutex v0.5.0](https://github.com/DirtyHairy/async-mutex/tree/ca071fca1a72e00bc9bb02626c88393eefe63695) のライブラリと全テスト。[ライセンス](LICENSE-TS)
- [ralfstx/minimal-json 0.9.5](https://github.com/ralfstx/minimal-json/tree/5518c876226ae07f8291d6b41209bc3c979f4a55) の com.eclipsesource.json モジュールと全単体テスト。別モジュールの性能試験は含めない。[ライセンス](LICENSE-Java)

同じ親モデルと推論設定を継承する新規セッションを6つ起動した。各セッションに両言語のコピーを渡し、[同じ依頼](tasks.md) を一括実行した。A・D・F はなし、B・C・E は改訂版あり。SKILL.md の SHA-256 は `8ed83530cfa94efb5ed67524b46ea0ac2570a3427afaeb7982dce7befc7f7277`。作業範囲は指示で分けた。依存とテストコマンドは共通。以下の ID を置換し、なしでは Skill の読み込み文を除いた。

> 独立評価。cwd の work/cross/v2/ID 内のみ使用（指定の共通テストコマンドとその依存は利用可）。ネットワーク・他のSkill参照・Git書き込み・依存追加は禁止。skill/SKILL.md を全文読み $recasttale を使用してください。tasks.md を実施してください。完了状況のみ日本語1文で返してください。

[採点基準と変異の種類](rubric.md)、課題文、比較入力、変異試験、再実行コードを初回から固定した。初回の実測値はコミット d6ec2d4、改訂した Skill は 21468e2。独立した評価者2名に依頼文、基準、匿名の報告・差分を提示した。番号順は D・B・F・A・E・C。読む順番は一方を正順、他方を逆順にした。文体から条件が推測される可能性はある。

## 検証

- [replay.py](replay.py) は一時コピーにパッチを適用し、変更ファイルの改行を LF に揃えた SHA-256 を生成時の記録と照合する。今回も上流版を再実行し、初回と同じ観測値であることを確認した。
- TypeScript は ESLint、tsc の3構成、Rollup、Mocha と ts-node による全件実行。[68件の比較](observe.cjs) は Mutex と Semaphore の引数転送、負値、重み省略、例外発生時点、解放後の状態など60件、キュー順8件。タイムアウト処理の検証は上流のテストも利用した。
- Java は JDK 17 の javac --release 8 -Xlint:all で本体とテストをコンパイルし、JAR 作成と JUnit 4 の全件実行を行った。POM の Java 5 ターゲットはこの環境では使えない。Maven の配布工程、Java 5 での動作は未確認。古い Mockito 向けにテスト JVM だけで java.lang と java.io を開いた。[116件の比較](Observe.java) は入力検証、重複、衝突、派生型、更新後の出力など96件と、負のゼロ、NaN、無限大や精度を含む数値20件。
- [変異試験](variants.py) は候補のテストと上流実装の組み合わせで無変異時の成功を確認した後、1種類ずつ変更して全テストを実行した。TS はこの段階のみ transpile-only を使い、Java は変更したクラスを再コンパイルしてクラスパスの先頭に置いた。変異によってテストが失敗すれば検出と数えた。測定値に失敗箇所の先頭最大4件を記録した。
- テスト追加行は git diff --numstat のテストファイルの追加行数を集計し、削除行を差し引かない。報告は両言語合算で改行を LF に統一し前後の空白を除いた文字数。実行費用と生成時間は測っていない。

## 再実行

Windows、Python 3.10.11、Node.js 25.6.1、Temurin 17.0.21.1、TypeScript 5.4.5。信頼できるコードとパッチを確認し、この評価フォルダーを作業用に複製してからルートで実行する。JDK は jdk/bin、JUnit 4.12、hamcrest-core 1.3、mockito-core 1.10.19、objenesis 2.1 の JAR は jars/ に配置する。npm 依存は [固定ファイル](env/package-lock.json) を使用する。上流の開発依存には非推奨のパッケージが含まれる。

```powershell
git clone --depth 1 --branch v0.5.0 https://github.com/DirtyHairy/async-mutex.git ts
git clone --depth 1 --branch 0.9.5 https://github.com/ralfstx/minimal-json.git java
Copy-Item env/package*.json .
npm.cmd ci --ignore-scripts --no-audit --no-fund
python -B replay.py
```

base の実行は観測用の JSON を再生成する。生成・採点は再実行に含まれない。[test.py](test.py) は候補生成時の共通ランナーで、単独利用時は BENCH_TOOLS に jdk、jars、node_modules を含むディレクトリを指定する。

## 初回との比較と補足検証

初回と今回でセッションを共有していない。比較単位は各条件3セッション。候補記号が同じでも初回と今回の対応関係はない。変更前の Skill を今回の試行に加えていないため、前回との差には生成時のばらつきが含まれる。

[集計用スクリプト](compare.py) は測定値の検出数を失敗記録から照合し、パッチからテストの追加・削除行を別々に集計する。初回と今回の評価ディレクトリを順に引数に渡す。引数を省くと今回だけを表示する。

[追加の観測](getter.cjs) は候補 B の報告を読んでから選んだ。上流または候補のパッチ適用後の ts/ 直下で、依存を親ディレクトリに置き、次のコマンドを使う。ファイルのパスは実際の保存先を指定する。

```powershell
node --no-experimental-strip-types ../getter.cjs
```

各操作ごとに新しい Semaphore を作り、getValue が同じ関数を返す場合と2回目の読み取りだけ例外を投げる場合を観測する。前者と後者の順に、読み取り回数と結果を [今回](getter.json) と [初回パッチへの事後適用](getter-initial.json) に記録した。上流での観測は今回の base に含む。これは API が読み取り回数を保証しているという判定ではない。事前の挙動比較、変異検出、匿名採点には含めていない。
