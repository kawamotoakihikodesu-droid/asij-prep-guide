# A-JIS → ASIJ 転入パーフェクトガイド ✨

13歳（Grade 8）の娘さんが **Aoba-Japan International School (A-JIS)** から **American School in Japan (ASIJ)** の高校（Grade 9 / 翌年8月入学）へ転入するための、**解説ビデオ（約8分50秒）＋インタラクティブ出願カレンダー＋チェックリスト** をまとめた共有用ガイドです。

ガイドキャラクターの **ミライちゃん** と一緒に、楽しく・わかりやすく準備を進められます 🎨📅

---

## 📦 収録コンテンツ

| ファイル | 内容 |
| --- | --- |
| `index.html` | 動画プレイヤー・出願カレンダー（役割フィルター付き）・進捗チェックリスト・受験対策ガイドがひとつになったWebページ（GitHub Pages対応） |
| `video/asij_prep_guide.mp4` | 約8分50秒のHD解説ビデオ（日本語音声ナレーション・BGM・字幕・カレンダー解説つき） |
| `video/chapters.json` | 動画チャプター移動用タイムスタンプ |
| `calendar/asij_schedule.ics` | Googleカレンダー／Appleカレンダーに一括登録できる出願スケジュールファイル |
| `assets/` | ガイドキャラクター「ミライちゃん」のイラスト4種 |
| `build_scripts/` | 動画・音声を再生成するためのスクリプト（Python / Swift） |

---

## 🚀 GitHubへアップロードしてURLで共有する方法（GitHub Pages）

このフォルダはすでに Git リポジトリとして初期化済みです。以下の手順で3分ほどで公開・共有できます！

### 方法A：コマンドライン（ターミナル）でアップロードする
1. [GitHub](https://github.com/new) で新しいリポジトリを作成します（例：`asij-prep-guide`）。
   - ※家族だけで共有したい場合は **Private**、URLで気軽に共有したい場合は **Public**（GitHub Pages無料公開）を選びます。
2. ターミナルでこのフォルダを開き、以下を実行します：
   ```bash
   git remote add origin https://github.com/<あなたのGitHubユーザー名>/asij-prep-guide.git
   git branch -M main
   git push -u origin main
   ```
3. GitHubリポジトリの **Settings → Pages → Branch** で `main` / `/ (root)` を選んで **Save** をクリックすると、数分で共有URL（`https://<ユーザー名>.github.io/asij-prep-guide/`）が発行されます！

### 方法B：ブラウザだけでアップロードする（コマンド不要）
1. GitHubで新しいリポジトリを作成します。
2. 「uploading an existing file」をクリックし、このフォルダ内の `index.html`, `README.md`, `assets/`, `calendar/`, `video/` をドラッグ＆ドロップして **Commit changes** を押します。
3. **Settings → Pages** から `main` ブランチを公開設定にすれば完了です！

---

## 📅 Googleカレンダー／Appleカレンダーへの登録方法

`calendar/asij_schedule.ics` をダウンロードしてダブルクリック（またはGoogleカレンダーの「設定 → インポート」から読み込み）するだけで、11月〜翌年8月までの全マイルストーンが一括登録されます。

---

> ⚠️ 出願要件・日程・費用は年度により変更される場合があります。最新情報は必ず [ASIJ公式サイト](https://www.asij.ac.jp/) および Veracross ポータルをご確認ください。
