# インストール手順

not-two スキルを Claude Code に組み込む手順。

## 前提

- Claude Code がインストール済み
- `~/.claude/` ディレクトリが存在
- `python3` (3.8+) が `/opt/homebrew/bin/python3` または `python3` で利用可能

## ステップ1: SKILL.md を配置

```bash
mkdir -p ~/.claude/skills/not-two
cp plugins/not-two/skills/not-two/SKILL.md ~/.claude/skills/not-two/SKILL.md
```

## ステップ2: hook script を配置

```bash
mkdir -p ~/.claude/scripts
cp plugins/not-two/hooks/not_two_detector.py ~/.claude/scripts/not_two_detector.py
```

## ステップ3: settings.json に hook を登録

`~/.claude/settings.json` の `hooks.UserPromptSubmit` に以下を追加:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "/opt/homebrew/bin/python3 ~/.claude/scripts/not_two_detector.py",
            "timeout": 5000
          }
        ]
      }
    ]
  }
}
```

**既に `UserPromptSubmit` に hook がある場合**: 既存の `hooks` 配列に新エントリとして追加(配列ごと置き換えるな)。

## ステップ4: 動作確認

```bash
echo "自由 vs 平等" | python3 ~/.claude/scripts/not_two_detector.py
```

期待出力:
```
【not-two hook】主観的対立を検出。**不二を一語で呼べ**。整理するな、判定するな、選ばせるな。応答1行目に `[不二] 🪷` を置け。
```

## ステップ5: Claude Code を再起動

新セッションで対立を投げる:

```
速度 vs 品質で迷ってる
```

Claude が `[不二] 🪷 両方とも「価値」` のように応答すれば成功。

## アンインストール

```bash
rm -rf ~/.claude/skills/not-two
rm ~/.claude/scripts/not_two_detector.py
# settings.json から該当 hook エントリを手動削除
```

## トラブルシューティング

**hookが発動しない:**
- `~/.claude/settings.json` の JSON 構文エラーを確認(`jq . ~/.claude/settings.json`)
- Claude Code を完全再起動
- `/hooks` コマンドで現在の hook 一覧を確認

**過剰発動する:**
- `not_two_detector.py` の `not_two_patterns` リストを編集して該当パターンを削除
- 再起動不要、次回プロンプトから反映

**スキルが起動しない:**
- `~/.claude/skills/not-two/SKILL.md` の frontmatter `name: not-two` が正しいか確認
- description 内の Use when パターンが質問に該当するか確認
