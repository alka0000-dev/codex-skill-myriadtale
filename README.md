# myriadtale

*Countless tales, endless possibilities.*

myriadtaleは、AIを利用した開発のためのSkills、Hooks、テンプレート、ワークフローを管理するプロジェクトです。要件整理、Issue・ADR・シーケンス図の作成、実装、レビューまでを、人間とAIが共通の手順で進められるようにします。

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
| 要件メモからParent Issueの本文案とシーケンス図を作る | [`$accordtale`](skills/accordtale/SKILL.md) |
| 要件に合わせて機能を追加・修正する、または実装をレビューする | [`$refinetale`](skills/refinetale/README.md) |
| 既存の振る舞いを保ちながら、コードの改善案を調べる、または変更して検証する | [`$recasttale`](skills/recasttale/README.md) |

## Parent Issueの本文案を作る

このリポジトリでCodexを開き、要件メモとともに次のように依頼します。

```text
$accordtale 以下の要件メモから、このリポジトリのParent Issue本文案を作ってください。
```

`accordtale` は、タイトル案とMermaidシーケンス図付きのMarkdown本文案を提示します。起草に必要な手順はSkill内に記載しています。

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

## 開発プロセスとSkillの更新

開発プロセスの正本は `docs/workflow.md` です。

- `docs/workflow.md` を変更したときは、影響するSkillの手順も更新します。
- Skillを変更したときは、開発プロセスへの影響を確認し、共通ルールが変わる場合は `docs/workflow.md` に反映します。
