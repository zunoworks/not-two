#!/usr/bin/env python3
"""
not-two / fact-check prompt classifier hook.

UserPromptSubmit hook で起動。ユーザープロンプトを分類して、Claude に適切な
振る舞いを注入する。GateGuard / CORREX と同じ UserPromptSubmit フックの上に乗る。

分類:
  A. 客観比較(技術・性能等、答えがある分野)
     → 「推測で答えるな、調べて事実で返せ」と注入
  B. 主観的対立(価値・戦略・認識のジレンマ)
     → 「不二を一語で呼べ」と注入(not-two スキル発動忘れ防止)
  C. それ以外
     → 何も出力せず終了
"""
import sys
import re

prompt = sys.stdin.read()

# 客観比較は「技術名 AND 比較/性能ワード」の両方ヒット時のみ
# (技術名単独は学習質問の可能性、性能ワード単独は曖昧 → AND で精度を上げる)
tech_pattern = (
    r"(?:Python|Go(?:lang)?|Rust|Java(?:Script)?|TypeScript|TS|JS|C\+\+|C#|"
    r"Ruby|Swift|Kotlin|Scala|PHP|Perl|Julia|Elixir|Erlang|Haskell|Clojure|"
    r"Dart|Lua|F#|OCaml|Zig|"
    r"Node(?:js)?|Deno|Bun|"
    r"React|Vue|Svelte|Next|Nuxt|Astro|Solid|Qwik|Remix|"
    r"Django|Flask|FastAPI|Rails|Laravel|Spring|Express|"
    r"Postgres|MySQL|MongoDB|Redis|SQLite|DuckDB|Cassandra|ClickHouse|"
    r"Snowflake|DynamoDB|"
    r"Kafka|RabbitMQ|gRPC|GraphQL|REST|"
    r"Docker|Kubernetes|K8s|"
    r"AWS|GCP|Azure|Vercel|Netlify|Cloudflare|Heroku|Render|Fly|"
    r"Linux|macOS|Windows)"
)
compare_pattern = (
    r"(?:速い|遅い|早い|軽い|重い|高速|低速|"
    r"スループット|レイテンシ|メモリ使用|CPU使用|ベンチマーク|"
    r"パフォーマンス|性能|処理速度|"
    r"[vV][sS]|対比|比較|どっち)"
)

# 技術名 AND 比較ワード の両方ヒット → 「調べて事実で答えろ」注入
if (re.search(tech_pattern, prompt, re.IGNORECASE) and
    re.search(compare_pattern, prompt, re.IGNORECASE)):
    print("【fact-check hook】客観比較・性能比較を検出。推測で答えるな、最新ベンチマーク・公式ドキュメント・一次情報を WebSearch で確認してから根拠付きで答えろ。古い知識で断言するな。")
    sys.exit(0)

# 主観的対立パターン(価値・戦略・認識のジレンマ — 不二スキル領域)
not_two_patterns = [
    # 直接的対立記号
    r"\S+\s*[vV][sS]\.?\s*\S+",                 # A vs B
    r"\S+\s*対\s*\S+",                           # A 対 B
    r"\w+か\w+か",                                # AかBか
    # ジレンマ表現
    r"両立(?:でき|したい|する)",
    r"ジレンマ",
    r"どっち(?:が|を|か)",
    r"どちらか",                                   # AとB、どちらか
    r"板挟み",
    r"どちらも(?:捨て|諦め|選び)",
    # 揺れ・迷い表現
    r"(?:迷|揺れ)(?:って|てる|っている|ってる)",
    r"(?:悩|決められ|困っ)(?:んで|てる|っている|ってる|ない)",
    # バランス・選択(両立志向)
    r"\S+(?:と|や)\S+(?:のバランス|の選択)",
    # 口語形「すべき?」「すべきか」「した方がいい」等
    r"(?:すべき|した方が|する方が|やるべき|やめるべき)\s*[?？]",
    r"(?:すべき|した方が|する方が|やるべき|やめるべき)(?:か|だろうか)\s*[?？]?",
    # 英語パターン(国際対応)
    r"torn between",
    r"dilemma\s+between",
    r"should\s+I\s+\S+\s+or\s+\S+\??",
]

# 主観的対立ヒット → 「不二を呼べ」注入
if any(re.search(p, prompt, re.IGNORECASE) for p in not_two_patterns):
    print("【not-two hook】主観的対立を検出。**不二を一語で呼べ**。整理するな、判定するな、選ばせるな。応答1行目に `[不二] 🪷` を置け。")

sys.exit(0)
