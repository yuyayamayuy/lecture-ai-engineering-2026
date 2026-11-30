# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：glossary_search_glossary
- STEP 2 の [tool call]：glossary_search_glossary
- STEP 3 の [tool call]：fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
- STEP 4 の [tool call]：aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Amazon S3 versioning overview'})
- 気づき・疑問：

## 宿題
### 基礎
- 取り組んだレベル：基礎
- やったこと：get_lecture_summaryツールを追加して公開
- 結果：
  - glossary_get_lecture_summaryが追加されたことを確認できた
  ```
  @yuyayamayuy ➜ /workspaces/lecture-ai-engineering-2026 (lec06) $ uv run python -m app.mcp_agent --list-tools
  [server] glossary: コマンドで起動（uv run python -m app.mcp_server）
  [server] fetch: コマンドで起動（uvx mcp-server-fetch==2026.11.11 --no-readability-js）
  [server] aws: URL に接続（https://knowledge-mcp.global.api.aws）
  モデルに見えているツール: 8 個

  [glossary_search_glossary]
  講座の用語集から用語を検索し、定義と、どの回で扱うかを返す。

  AIエンジニアリングの用語や、この講座（AIE2026）に固有の言葉について
  答える前に使うこと。query には調べたい用語を1つだけ入れる（例: "LoRA"）。
  引数: {"query": {"title": "Query", "type": "string"}}

  [glossary_get_lecture_summary]
  指定した回（1始まりの整数）の講義の要点を返す。

  「第3回では何を学ぶ？」のように、回の内容や関係を聞かれたときに使う。
  引数: {"lecture": {"title": "Lecture", "type": "integer"}}
  ```
  - 「第2回では何を学びますか？」 という質問に対して、8個あるツールの中からglossary_get_lecture_summaryが呼ばれて回答されたことを確認できた。
- 気づき・疑問：

### 実装
- 取り組んだレベル：実装
- やったこと：make_quizツールを追加して公開
- 結果：
  make_quizについて、tool callとtool returnの2回呼ばれていることが見て取れる。
  ```
  @yuyayamayuy ➜ /workspaces/lecture-ai-engineering-2026 (lec06) $ uv run python -m app.mcp_agent --trace \
  "第99回のクイズを作って"
  [server] glossary: コマンドで起動（uv run python -m app.mcp_server）
  [server] fetch: コマンドで起動（uvx mcp-server-fetch==2026.11.11 --no-readability-js）
  [server] aws: URL に接続（https://knowledge-mcp.global.api.aws）
  [model] gemini-3.5-flash-lite
  [tools] MCP サーバー（app/mcp_servers.json）
  第99回の講義や用語は用語集に登録されていません。講座の他の回（例えば第1回〜第N回など）のクイズをご希望でしたら、お気軽にお申し付けください！

  --- trace ---
  [tool call]   glossary_make_quiz({'lecture': 99})
  [tool return] glossary_make_quiz -> 第99回の用語は用語集にありません。…
  [usage] 入力 5,647 tokens / 出力 64 tokens / モデル応答 2 回
  ```

### 発展
- 取り組んだレベル：発展
- やったこと：Claude CodeでのMCPサーバーの設定方法の調査
- 調査結果：
  - 設定を書く場所：
    - チームで共有する場合は、プロジェクトのルートに .mcp.json を作り、mcpServers の下にサーバー設定を書く。設定ファイルを Git に含めれば、他のメンバーにも共有できる。
    - claude mcp add コマンドでも登録できる。local と user は ~/.claude.json に保存される（それぞれプロジェクト単位・全プロジェクト共通の設定）。project はプロジェクトルートの .mcp.json に保存される。
  - コマンドで起動する書き方：ローカルで起動する stdio サーバーは、command と args を指定する。CLI では -- の後ろがサーバーを起動するコマンドになる。
    ```bash
    claude mcp add my-server -- npx -y <MCP_SERVER_PACKAGE>
    ```
    .mcp.json に直接書く場合：
    ```json
    {
      "mcpServers": {
        "my-server": {
          "type": "stdio",
          "command": "npx",
          "args": ["-y", "<MCP_SERVER_PACKAGE>"]
        }
      }
    }
    ```
  - URLで接続する書き方：リモートの HTTP サーバーは、CLI で --transport http と URL を指定する。JSON では type を http、接続先を url に書く（url だけで type を省略しない）。
    ```bash
    claude mcp add --transport http my-server https://example.com/mcp
    ```
    .mcp.json に直接書く場合：
    ```json
    {
      "mcpServers": {
        "my-server": {
          "type": "http",
          "url": "https://example.com/mcp"
        }
      }
    }
    ```
  - 有効になる範囲：local は自分だけが追加したプロジェクト内で利用、project はそのプロジェクトを使うメンバーと共有、user は自分の全プロジェクトで利用できる。CLI の既定は local。たとえば claude mcp add --scope project ...、claude mcp add --scope user ... のように指定する。.mcp.json のサーバーは初回に承認が必要。
  - 参考1：[MCP を使用して Claude Code をツールに接続する](https://code.claude.com/docs/ja/mcp)
  - 参考2：[MCPサーバーに接続する](https://code.claude.com/docs/ja/mcp-quickstart)