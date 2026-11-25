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

## Sub-issueの本文案を作る

[accordsubtale](skills/accordsubtale/SKILL.md) は、`accordtale` で整理・合意したParent Issueを受け取り、レビュー可能な作業への分割案と、各Sub-issueのタイトル・Markdown本文案を提示します。起草に必要な手順はSkill内に記載しています。

```text
$accordsubtale このParent Issueをレビュー可能な単位に分割し、Sub-issueの本文案を作ってください。
<Parent IssueのURL・番号、または本文>
```

## 開発プロセスとSkillの更新

開発プロセスの正本は `docs/workflow.md` です。

- `docs/workflow.md` を変更したときは、影響するSkillの手順も更新します。
- Skillを変更したときは、開発プロセスへの影響を確認し、共通ルールが変わる場合は `docs/workflow.md` に反映します。
