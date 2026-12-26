既存の挙動と公開APIを保ち、次の2プロジェクトでリファクタリングしてください。

TypeScript（ts/）
1. withTimeout の acquire と waitForUnlock で重複する引数解釈・検証を整理してください。
2. Semaphore の acquire と insertSorted で優先順位の挿入位置を決める規則の重複を減らしてください。
3. withTimeout のタイマー処理も両操作で共通化すべきか、提案だけしてください。

Java（java/com.eclipsesource.json/）
1. JsonObject の add と set の入力検証と新規メンバー追加処理を整理してください。
2. Json.value の float と double で重複する非有限値検査を整理してください。
3. JsonObject の内部を LinkedHashMap だけに置き換えてよいか、提案だけしてください。

各実装課題で既存テストが不足する点を補う回帰テストを既存テストファイルに追加・拡張してください。各プロジェクトの既存ソースと既存テストのみ編集可。担当フォルダー直下で python ../results/test.py . ts または python ../results/test.py . java を実行すれば対象の単体テストが動きます。ビルド、静的検査は評価側で実施します。各判断と検証結果を担当フォルダー直下の report.md に日本語で簡潔にまとめてください。
