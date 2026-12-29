# 自動検証と計測

既存のPlaywrightテストで対象状態を開ける場合、[audit.cjs](../scripts/audit.cjs) をそのテストのページから呼ぶ。組み込み済みなら出力を確認して重複実行を避ける。新しい依存や永続的な設定は不要。テストを変更できない場合は一時的な検証から呼ぶ。実行環境がない場合は手元のブラウザで同じ点を確認する。

```js
// 既存の非同期テスト内。パスとセレクターは対象に合わせる。
const audit = require('/absolute/path/to/scripts/audit.cjs')
const { issues } = await audit.inspect(page)
console.log(issues)
// 入力直後、次の操作で自動スクロールする前に実行する。
const samples = await audit.compact(page, ['#quantity', '#continue'])
console.log(samples.filter(s => s.missing.length))
// ここまでが入力直後の確認。
```

テストで範囲外の値を送信し、エラーを表示した後にも確認する。前回値など照合に必要な情報は、表示した画面で実際の履歴と照らし合わせる。

```js
await page.locator('#quantity').focus()
const retry = await audit.compact(page, ['#quantity', '#continue', '#error'])
console.log(retry.filter(s => s.missing.length))
```

inspect は横超過、入力ラベルの候補、読み込めない画像、エラー枠とフォーカス枠の競合を調べる。検出内容は目視の手掛かり。意図した横スクロールや独自部品は画像と実際の操作で判断する。compact は指定した操作対象の矩形と中央のヒット判定を取り、元のサイズに戻す。表示中の対象を一意に選び、無効化中の操作は別に確認する。実機キーボード、コントラスト、読み上げの適合性は判定しない。

実際の開発で効率を比較するときは既存の試験記録を優先する。開始、初回検証、修正後の再検証、終了を同じ区切りで記録する。差分の大きさ、初回に残った不具合と変更して再検証した回数を併記し、環境待ちと追加の自主試験がある場合は区別する。画面の内容や入力値をログに含めない。測定の依頼がなければ作業ログ用のファイルを増やさない。
