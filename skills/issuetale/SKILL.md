---
name: issuetale
description: 要件メモや合意済みの仕様から、Mermaidシーケンス図を含むGitHub Parent Issueのタイトル案と本文案を作成する。Parent Issueの起草や既存メモからのParent Issue化を依頼されたときに使う。
---

# issuetale

1. 要件メモと対象リポジトリを確認する。対象リポジトリは依頼や作業ツリーから一意に分かる場合はその情報を使う。候補が複数ある場合は確認する。
2. myriadtaleの [開発プロセス](https://github.com/alka0000-dev/codex-skill-myriadtale/blob/main/docs/workflow.md) を読む。myriadtaleのチェックアウトが手元にある場合は、リポジトリルートの `docs/workflow.md` を使う。別リポジトリの同名ファイルを参照しない。
3. 対象リポジトリで指定されたIssueテンプレートを確認する。指定がなければリポジトリの案内、`.github/ISSUE_TEMPLATE/` 内のMarkdownやIssue Form、および単一の `ISSUE_TEMPLATE.md`（`.github/`、`docs/`、ルート）からParent Issueに適用できるものを探す。ローカルのチェックアウトがなければ、GitHubのデフォルトブランチを読み取る。テンプレートがある場合は見出しや必須項目を反映し、不足する項目を開発プロセスに沿って補う。適用できるものがなければ、開発プロセスのParent Issueテンプレート例を使う。
4. 確定仕様と、処理フロー・責務・分岐を図にするための情報を整理する。必要な情報の不足や矛盾があれば、確定が必要な点をまとめて尋ね、回答を反映する。開発プロセスやテンプレートの有無をアクセス制限で確認できない場合は、参照できない資料を示し、必要な内容の提示を依頼する。
5. タイトル案と、GitHubへそのまま貼り付けられるMarkdownの本文案を提示する。目的、確定仕様、対象範囲、必要な場合の対象外を含め、処理フローを `sequenceDiagram` のMermaidコードブロックとして本文へ直接入れる。提示する前に、本文だけで現在仕様と範囲が分かり、図と本文が一致することを確認する。

このSkillの成果物は本文案までとする。GitHubへの書き込み、ADR作成、Sub-issueへの分割、実装はそれぞれの作業として扱う。
