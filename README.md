# KidsTube Cloud Starter

毎日3本のオリジナル知育ショート動画を作成するクラウド用スターターです。現状は人気動画分析AIではなく、8ジャンルから日替わりで3つ選びます。映像は文字カード、音声は無音です。第三者の動画はダウンロード・学習しません。

## 設置
1. GitHubに新しいプライベートリポジトリを作り、このフォルダの中身をルートにアップロード。
2. `workflow.yml`を `.github/workflows/daily.yml` に配置。
3. Google CloudでYouTube Data API v3を有効化し、OAuth同意画面とデスクトップOAuthクライアントを設定。
4. `youtube.upload`スコープで本人のチャンネルへの許可を取得し、リフレッシュトークンを含む認証済みユーザーJSONをGitHub Actions Secret `YOUTUBE_TOKEN_JSON` に登録。トークンは公開しないこと。
5. Actionsの`KidsTube Daily`を手動実行。Artifactsから動画を確認。
6. `config.json`の`privacy`は初期値`private`。品質と権利を確認してから`public`へ変更。

毎日09:00 JSTに3本を一括作成・アップロードします。投稿時刻を3回に分散するにはworkflowのcronと実行本数の変更が必要です。

## 未実装
人気動画メタデータ分析、伸び率によるジャンル選択、AI台本、イラスト、ナレーション、BGM、サムネイル、安全性自動審査、予約公開、投稿後の再生分析。これらは外部APIと認証・予算設定が必要です。

※YouTubeの子ども向け指定は有効です。合成メディア開示は現在の非写実的文字カードに合わせてfalse。生成内容を写実的に変更する場合は再評価してください。
