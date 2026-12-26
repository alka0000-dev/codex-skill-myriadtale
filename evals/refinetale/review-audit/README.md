# PR #10 の評価資料の点検と再採点

2026-12-26 に、移行時点の [過去6回の評価](../results/) を点検した。元の回答、採点資料、採点結果、集計値は当時の記録として残した。過去の採点資料には以下の4件で条件名が含まれるため、再採点には生成し直した資料を使う。

## 影響範囲

- 実装型forwardの48件にタイムアウトはなく、検証記録と空でない差分がすべて揃っていた。各課題の初期状態に保存済みパッチを適用し、Python 3.10で `python -B -m unittest discover -s tests` を実行した。48件すべてで当時と同じ終了コード0を確認した。保存されていない実行や、テストが検出できない差分の欠落までは判定できない。
- 公開リポジトリ評価36件を含む差分84件と採点資料36件に `<USER>` はなかった。置換記号が残っていたのはイベントログ57ファイルのみ。公開リポジトリ評価の採点資料6件にRefineTaleの名前もなかったため、実装の生成や外部ビルドは再実行していない。
- 回答を含む採点資料30件を当時のseedで再生成した。候補の対応表はすべて一致し、本文の変更は下表の4件で条件名を含む導入句を取り除いた箇所だけだった。未知の形式で条件名が残る場合、生成処理はエラーで停止する。
- 元データのコピーで全6回を再集計し、保存済みの `metrics.json`、`scores.csv`、存在する場合は `routing.json` と一致した。

## 再採点

条件名を除いた課題文・候補・採点基準とJSONスキーマだけを独立した採点者に渡した。対応表と過去の得点は渡していない。各課題の全6候補を採点し、forwardは当時と同じく2名で採点した。リンク先には補正前の採点結果を収録した。

| 評価 | 課題 | 条件名のあった候補 | 再採点 | 合否の変化 |
| --- | --- | --- | --- | --- |
| evidence-contract | 04 | C | [A](contract-04-a.json) | なし |
| independent-holdout | 02 | F | [A](independent-holdout-02-a.json) | なし |
| independent-holdout | 04 | C | [A](independent-holdout-04-a.json) | なし |
| independent-implementation-forward | 06 | B | [A](forward-06-a.json)・[B](forward-06-b.json) | 両者ともなし |

独立holdoutの課題02で候補FのS5が2点から1点になった。再採点ではトークンが画面に表示されないことの直接的な検証が不足すると判断された。候補Dには当時と同じ接尾辞の解釈による減点があったため、当時の [補正](../results/2026-09-02-gpt-5.6-sol-medium-independent-holdout/review/manual-overrides.json) を維持した。

| 評価 | Skillなしの合格数 | Skillありの合格数 | 総得点への影響 |
| --- | --- | --- | --- |
| evidence-contract | 5/15 | 13/15 | 合否で集計 |
| independent-holdout | 17/18 | 18/18 | なしは169/180のまま、ありは171/180から170/180 |
| independent-implementation-forward | 24/24 | 24/24 | なし237/240、あり238/240のまま |

当時の採点者と今回の採点者が異なるため、1点差を匿名化の効果とは断定できない。再集計する場合は結果ディレクトリを複製し、該当する `review/fixture-NN/scores.blind.json` を表のAに差し替える。forwardではAを `scores.blind.judge-1.json`、Bを `scores.blind.judge-2.json` に対応させる。各評価の集計スクリプトを複製先に対して実行する。forwardの主集計には従来どおり1人目を使う。

回帰テストはリポジトリのルートで `python -B -m unittest discover -s evals/refinetale/tests` を実行する。
