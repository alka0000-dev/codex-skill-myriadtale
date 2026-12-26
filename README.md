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

## Parent Issueの本文案を作る

日常のParent Issue起草には [accordtale](skills/accordtale/SKILL.md) を使います。開発フロー全体やルールの確認には [開発プロセス](docs/workflow.md) を参照します。

このリポジトリでCodexを開き、要件メモとともに次のように依頼します。

```text
$accordtale 以下の要件メモから、このリポジトリのParent Issue本文案を作ってください。
```

`accordtale` は、タイトル案とMermaidシーケンス図付きのMarkdown本文案を提示します。起草に必要な手順はSkill内に記載しています。

## 既存コードをリファクタリングする

[RecastTale](skills/recasttale/SKILL.md) は、既存の振る舞いを保ちながら、コードを理解したり変更したりするときの負担を減らします。[RefineTale](https://github.com/alka0000-dev/codex-skill-refinetale) の設計方針を取り入れ、単独で使えます。

既存の挙動を保って構造を整理する依頼や、その採否を調べる依頼には RecastTale を使います。機能追加や不具合修正を含めて要件に合う実装を選ぶ場合や、実装全体をレビューする場合は RefineTale が適しています。

Codex で `$recasttale` が候補に出ない場合は、依頼に `skills/recasttale/SKILL.md` のパスを指定してください。

調査だけを依頼すると、ファイルを編集せずに改善案や現状を維持する理由を返します。

```text
$recasttale 注文処理の重複を調べて、共通化すべき箇所を提案してください。
```

変更を依頼すると、対象を絞って編集し、変更前後の検証結果と未確認の点を報告します。

```text
$recasttale 注文を保存する関数のネストを浅くしてください。保存に失敗した場合の通知の有無も確認してください。
```

## 開発プロセスとSkillの更新

開発プロセスの正本は `docs/workflow.md` です。

- `docs/workflow.md` を変更したときは、影響するSkillの手順も更新します。
- Skillを変更したときは、開発プロセスへの影響を確認し、共通ルールが変わる場合は `docs/workflow.md` に反映します。
