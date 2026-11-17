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

このリポジトリでCodexを開き、要件メモとともに次のように依頼します。

```text
$issuetale 以下の要件メモから、このリポジトリのParent Issue本文案を作ってください。
```

[issuetale](skills/issuetale/SKILL.md) は、タイトル案とMermaidシーケンス図付きのMarkdown本文案を提示します。
