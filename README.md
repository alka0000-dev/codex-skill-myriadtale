# myriadtale

*Countless tales, endless possibilities.*

myriadtaleは、AIを利用した開発と文章作成のためのSkills、Hooks、テンプレート、ワークフローを管理するプロジェクトです。要件整理、Issue・ADR・シーケンス図の作成、実装、レビューまでを、人間とAIが共通の手順で進められるようにします。

## はじめ方

1. GitHubでこのリポジトリにアクセスできるアカウントを使い、cloneします。

   ```bash
   git clone https://github.com/alka0000-dev/codex-skill-myriadtale.git
   cd codex-skill-myriadtale
   ```

2. 開発を始める前に、人間とAIの両方が [開発プロセス](docs/workflow.md) を確認します。

## 目的に合わせてSkillを選ぶ

| やりたいこと | 使うSkill |
| --- | --- |
| 要件に合わせて機能を追加・修正する、または実装をレビューする | [`$refinetale`](skills/refinetale/README.md) |
| 既存の振る舞いを保ちながら、コードの改善案を調べる、または変更して検証する | [`$recasttale`](skills/recasttale/README.md) |
| 書き手の事実や語り口を保って日本語の文章を作成・推敲する | [`$referytale`](skills/referytale/README.md) |
| UIを設計・改善する、または画面をレビューする | [`$designtale`](skills/designtale/README.md) |

## UIを設計・改善する

[DesignTale](skills/designtale/README.md) は、利用者の作業に合わせて画面を設計し、10原則に沿って文言、配置、操作時の表示を整えます。

```text
$designtale 予約一覧から空き時間を選べる画面を、PCとスマホ向けに設計してください。
```

[DesignTale 1.0.0 の評価方法と結果](evals/designtale/README.md)も参照できます。

## 機能を実装・レビューする

[RefineTale](skills/refinetale/README.md) は、要件と既存の設計を確認し、変更する挙動と維持する挙動を分けて実装します。実装後の差分レビューにも使えます。

```text
$refinetale 注文のキャンセル機能を追加してください。既存の在庫更新処理を活用し、注文確定時の挙動は維持してください。
```

## 既存コードをリファクタリングする

RecastTaleは、重複や複雑な分岐を整理し、変更前後の結果と副作用を確認します。改善案だけが必要な場合は、ファイルを変更せずに調査を依頼できます。

```text
$recasttale 注文を保存する関数のネストを浅くしてください。保存に失敗した場合に通知されるかどうかも変更前後で確認してください。
```

[RecastTaleの使い方](skills/recasttale/README.md) では、調査と変更の依頼例、検証結果の読み方、RefineTaleとの使い分けを紹介しています。

## 日本語の文章を作成・推敲する

[ReferyTale](skills/referytale/README.md) は、メモや原稿にない経験や意見を足さず、書き手の語彙や視点を保ちながら文章を整えます。

```text
$referytale この原稿の語り口を残しながら、重複した説明を整理してください。
```

[評価方法と結果](evals/referytale/README.md)も参照できます。

## 開発プロセスとSkillの更新

開発プロセスの正本は `docs/workflow.md` です。

- `docs/workflow.md` を変更したときは、影響するSkillの手順も更新します。
- Skillを変更したときは、開発プロセスへの影響を確認し、共通ルールが変わる場合は `docs/workflow.md` に反映します。
