# youtube-batch-reader

YouTubeプレイリスト/単体動画の字幕を取得し、単一のMarkdownファイルに出力するCLIツール。
NotebookLMへのインポートに最適化された見出し構造で出力します。

## インストール

```bash
uv sync
```

## 使い方

```bash
# プレイリストの字幕を一括取得
uv run youtube-batch-reader "https://www.youtube.com/playlist?list=PLxxxxx"

# 単体動画の字幕を取得
uv run youtube-batch-reader "https://www.youtube.com/watch?v=xxxxx"

# 出力ファイルを指定
uv run youtube-batch-reader "https://www.youtube.com/playlist?list=PLxxxxx" -o output.md
```

`-o` を省略した場合、`YYYY-MM-DD_プレイリスト名.md` の形式で出力されます。

## Web UI

ブラウザから操作できるWebインターフェースも用意しています。

```bash
uv run youtube-batch-reader-server
```

`http://localhost:8000` にアクセスすると、URLを入力して字幕取得の進捗をリアルタイムで確認しながらMarkdownをダウンロードできます。

### API エンドポイント

| メソッド | パス | 説明 |
|---------|------|------|
| `GET` | `/` | Web UI画面 |
| `POST` | `/api/jobs` | ジョブ作成。`{"url": "..."}` を送信 |
| `GET` | `/api/jobs/{job_id}` | SSEで進捗をストリーミング |
| `GET` | `/api/jobs/{job_id}/download` | 完成したMarkdownをダウンロード |

#### 使用例 (curl)

```bash
# ジョブ作成
curl -X POST http://localhost:8000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=xxxxx"}'
# => {"job_id": "xxxx-xxxx-xxxx"}

# 進捗確認 (SSE)
curl -N http://localhost:8000/api/jobs/{job_id}

# ダウンロード
curl -o output.md http://localhost:8000/api/jobs/{job_id}/download
```

## 出力フォーマット

```markdown
# プレイリスト: AWS入門講座

## 1. Lambdaの基本概念 (https://youtu.be/...)
(動画1の全文テキスト...)

---

## 2. API Gatewayの設定方法 (https://youtu.be/...)
(動画2の全文テキスト...)
```

## テスト

```bash
uv run pytest tests/ -v
```
