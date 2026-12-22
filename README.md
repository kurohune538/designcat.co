# designcat.co

株式会社DesignCat のコーポレートサイト。生成済みHTML・CSS・JavaScriptをGitHub Pagesで公開しています。ランタイム依存や外部フォントはありません。

- `scripts/build.py` — 共通レイアウト、トップ、会社情報、問い合わせ、開発ガイドの生成元（Python 3.10以上・標準ライブラリのみ）
- `data/services.json` — 6領域のサービス詳細とFAQの生成元
- `data/visuals.json` — 自社プロダクト2件の説明と実画面。受託・取引件数には加算しない
- `data/works.json` — 詳細ページで紹介する実績4件の公開用原稿。神目線ミラーの動画はInstagramの公開投稿を埋め込み、出典を明記する
- `data/portfolio.json` — その他のプロジェクト参画・取引実績18件、関連する取り組み2件。詳細4件と合わせて受託・取引一覧22件を構成する。契約・会計・メールなどの原資料は含めない
- `index.html` / `services/` / `works/` / `insights/` / `company/` / `contact/` / `privacy/` — 生成済みページ。直接編集せず生成元を更新する
- `styles.css` / `site.js` — レスポンシブ表示・メニュー・相談メール作成補助
- `scripts/check.py` — 内部リンク、アンカー、メタ情報、構造化データ、サイトマップ、共有画像の検証
- `assets/works/` — ComicHolicとPokeBuddyの画面。画像内の制作物を変更せず、元の画像を掲載する
- `assets/` — ロゴ（公式データ `Design Cat inc完.ai` から抽出した SVG）、favicon、OGP画像
- `CNAME` — カスタムドメイン `designcat.co`

ブランドカラー: 濃緑 `#066839` / 緑 `#39B54A` / 墨 `#333132`

## 更新と検証

```sh
python3 scripts/build.py
python3 scripts/check.py
node --check site.js
python3 -m http.server 4173 --bind 127.0.0.1
```

`http://127.0.0.1:4173/` で確認します。生成済みファイルもコミットし、`main` へpushすると既存のGitHub Pagesに反映されます。CIは生成物の差分・リンク・メタ情報・JS構文を検証します。共有画像の元データは `assets/social-card.svg`、配信するPNGは1200×630です。画像変更時は再レンダリングし、寸法と内容を確認してください。

## 問い合わせ

現在の窓口は公開済みの `designcatinc@gmail.com` です。`/contact/` はメール文面の作成補助であり、サーバー送信フォームではありません。入力内容をブラウザ内で整形し、メールアプリ・Gmailを開くか、宛先と文面をコピーして利用者が送信します。確認画面を「送信完了」と表示しないこと。入力内容を永続保存・外部解析に送信しません。JavaScriptがなくてもメールリンクを利用できます。

`?service=ai-development` などのテーマと `?service=dx&case=business-prototyping` などの公開事例を受け取ります。値は選択肢の許可リストに限定し、自由入力をHTMLに挿入しません。事例名はメール本文に引き継ぎ、相談者が選び直すこともできます。メールアプリで長い文面を扱えない場合のために、Gmailとコピーの代替導線を用意しています。メール送信・受信の到達テストは未実施です。

受託・取引、自社プロダクト、関連する取り組みの全26項目から相談事例を選べます。`/works/` は22件の受託・取引を検索・領域で絞り込めます。本文はすべて静的HTMLに含め、JavaScript無効時も全件が読めます。サービス別に関連項目を掲載します。FDEの注目案件は開閉欄の手前に表示します。

Web上で送信を完結させるには、利用するフォームの受付先・送信基盤を確定し、スパム対策、受信確認、失敗時の表示を実装してから切り替えます。

## SEO・AI検索

19のインデックス対象URLに固有のtitle・description・canonical・OGPを設定。主要本文はJavaScript不要で読めます。Organization / WebSite / Service / BreadcrumbList / Article、実績一覧のCollectionPage / ItemListと、可視本文に一致するFAQPageを出力します。FAQの構造化データはリッチリザルト表示やAI検索への引用を保証するものではありません。404はnoindex、サイトマップは公開URLのみを掲載。旧トップページの `#service`・`#company`・`#contact` を維持しています。

robots.txtは従来の検索クロール許可を維持しています。特殊なAI用ファイルを順位向上の根拠にはしません。設計の参考は [Google Search CentralのAI検索ガイド](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) と [OpenAIのクローラー情報](https://developers.openai.com/api/docs/bots) です。

公開後の運用:

- Search Consoleで所有権・サイトマップ受付・インデックス状況を確認する（この改修では管理画面への登録は未実施）。
- 問い合わせ件数、商談化した相談テーマ、検索流入を月単位で確認し、説明や導線を改善する。
- 解析サービスを接続する際は、利用者への説明を更新し、自由記述・名前・メール・メール作成URLを送らない。CTAクリックを実際の問い合わせ送信や受注として計上しない。
- 実績は確認できた担当範囲を公開原稿にまとめる。運営者の指示により支援先名を掲載している。企業数・独立した案件数と名義別の掲載件数を混同しない。業務内容を確認できない取引先には、制作内容を補わない。非公開の原資料を、この公開リポジトリへ置かない。自社プロダクト、代表個人の経験はそれぞれ別枠とし、開始予定の案件や未確認の成果数値・認証を実績に追加しない。
- サービス範囲が変わったら本文・FAQ・構造化データを同時に更新する。公開・更新日時は実際の内容変更に合わせて管理する。

外部解析タグは未接続です。検索順位、AI検索での引用、問い合わせ増加は公開直後に確定できないため、効果測定を別途行います。

## DNS（お名前.com）

1. お名前.com Navi →「ネームサーバーの設定」→ designcat.co を「お名前.comのネームサーバーを使う」に変更（以前は AWS Route 53 の NS が入っていたが、ゾーンが削除されていて名前解決できない状態だった）
2. 「DNS関連機能の設定」→「DNSレコード設定を利用する」で下記5件を追加
3. 反映後（数時間〜最大72時間）、GitHub の Settings → Pages で「Enforce HTTPS」をオンにする

| ホスト | タイプ | 値 |
| --- | --- | --- |
| （空欄） | A | 185.199.108.153 |
| （空欄） | A | 185.199.109.153 |
| （空欄） | A | 185.199.110.153 |
| （空欄） | A | 185.199.111.153 |
| www | CNAME | kurohune538.github.io |
