# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：Plan: 36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }

  # aws_lambda_permission.api_gateway will be created
  + resource "aws_lambda_permission" "api_gateway" {
      + action              = "lambda:InvokeFunction"
      + function_name       = "simplechat-chat"
      + id                  = (known after apply)
      + principal           = "apigateway.amazonaws.com"
      + region              = "us-east-1"
      + source_arn          = (known after apply)
      + statement_id        = "AllowAPIGatewayInvoke"
      + statement_id_prefix = (known after apply)
    }
```

- STEP 4 の apply の最後の行：website_bucket_name = "simplechat-web-c179f3ad4da7b40a892c70e35e"
- STEP 4 の `cloudfront_distribution_id`：E1QK7LA0V8GJZJ
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：HTTP/2 401
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-06T05:55:48.702000+00:00 2026/12/06/[$LATEST]99598fd9d1494ad2be1fba9ac7e94ae5 Using model: us.amazon.nova-lite-v1:0
2026-12-06T05:55:51.519000+00:00 2026/12/06/[$LATEST]99598fd9d1494ad2be1fba9ac7e94ae5 Bedrock response: {"output": {"message": {"content": [{"text": "ドローンを自作する際に役立つウェブサイトやリソースは多数あります。以下に日本語と英語の両方で役立つウェブサイトをいくつか紹介します。\n\n### 日本語のウェブサイト\n\n1. **ドローンラボ**\n   - URL: [ドローンラボ](https://drone-lab.jp/)\n   - ドローンの設計、組み立て、飛行制御などのチュートリアルや情報が豊富です。\n\n2. **ドローンラボTV**\n   - URL: [ドローンラボTV](https://www.youtube.com/channel/UCQ3zQmXh1qvFp9t7NfYc-0A)\n   - YouTubeチャンネルでドローンの自作や飛行制御、改造の動画がアップされています。\n\n3. **ドローンスクールジャパン**\n   - URL: [ドローンスクールジャパン](https://drone-school.jp/)\n   - ドローンの基礎知識から自作、プログラミング、レースまで幅広く学べます。\n\n4. **ドローン総合サイト - ドローンラボ**\n   - URL: [ドローン総合サイト - ドローンラボ](https://www.drone-lab.jp/)\n   - 初心者向けから上級者向けまで、ドローンの自作に関する情報が豊富です。\n\n### 英語のウェブサイト\n\n1. **DroneZon**\n   - URL: [DroneZon](https://dronezon.com/)\n   - ドローンの購入ガイド、レビュー、チュートリアル、自作に関する情報が充実しています。\n\n2. **DIY Drones**\n   - URL: [DIY Drones](https://diydrones.com/)\n   - ドローンの設計、組み立て、飛行制御に関するチュートリアルやコミュニティ情報が豊富です。\n\n3. **Instructables - Drones**\n   - URL: [Instructables - Drones](https://www.instructables.com/howto/drones/)\n   - DIYプロジェクトのステップバイステップガイドがたくさんあります。\n\n4. **ArduPilot**\n   - URL: [ArduPilot](https://ardupilot.org/)\n   - ドローンの飛行制御ソフトウェア（APM, ArduCopterなど）に関する情報"}], "role": "assistant"}}, "stopReason": "max_tokens", "usage": {"inputTokens": 654, "outputTokens": 512, "totalTokens": 1166, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-06T05:55:51.523000+00:00 2026/12/06/[$LATEST]99598fd9d1494ad2be1fba9ac7e94ae5 REPORT RequestId: d6ae6fc8-2d27-493a-a9cc-f1f034a25b6aDuration: 2825.40 ms     Billed Duration: 2826 ms        Memory Size: 128 MB     Max Memory Used: 91 MB
```

- 気づき・疑問：

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：発展1
- やったこと：
  - 基礎：公開URLでの動作確認
  - 実装：AWS Lamdaに初回デプロイ
  - 発展1：Gemini APIに変更

### 基礎 の記録
  - 動作：プロンプトに対する応答およびログへの出力を確認できた。
  - 公開範囲：登録済みE-mail以外でログインできないことを確認した。Incorrect username or password.
  - 構成：Resource Exploreの出力結果
  ```
  識別子,ARN,リソースタイプ,リージョン,AWS アカウント,アプリケーション,CfnResourceType,LastReportedAt,サービス,タグ
  aws-service-role/ops.apigateway.amazonaws.com/AWSServiceRoleForAPIGateway,arn:aws:iam::789912494767:role/aws-service-role/ops.apigateway.amazonaws.com/AWSServiceRoleForAPIGateway,iam:role,global,789912494767,-,AWS::IAM::Role,Sun Dec 06 2026 14:46:42 GMT+0900 (日本標準時),iam,0
  simplechat-chat-lambda-role,arn:aws:iam::789912494767:role/simplechat-chat-lambda-role,iam:role,global,789912494767,-,AWS::IAM::Role,Sun Dec 06 2026 14:46:44 GMT+0900 (日本標準時),iam,0
  E5JW191SUDA1Q,arn:aws:cloudfront::789912494767:origin-access-control/E5JW191SUDA1Q,cloudfront:origin-access-control,global,789912494767,-,AWS::CloudFront::OriginAccessControl,Sun Dec 06 2026 14:46:42 GMT+0900 (日本標準時),cloudfront,0
  E1QK7LA0V8GJZJ,arn:aws:cloudfront::789912494767:distribution/E1QK7LA0V8GJZJ,cloudfront:distribution,global,789912494767,-,AWS::CloudFront::Distribution,Sun Dec 06 2026 14:46:48 GMT+0900 (日本標準時),cloudfront,0
  /aws/lambda/simplechat-chat,arn:aws:logs:us-east-1:789912494767:log-group:/aws/lambda/simplechat-chat,logs:log-group,us-east-1,789912494767,-,AWS::Logs::LogGroup,Sun Dec 06 2026 14:46:43 GMT+0900 (日本標準時),logs,0
  restapis/84dpa9uwg5/resources/juydrt/methods/POST,arn:aws:apigateway:us-east-1::/restapis/84dpa9uwg5/resources/juydrt/methods/POST,apigateway:restapis/resources/methods,us-east-1,789912494767,-,AWS::ApiGateway::Method,Sun Dec 06 2026 14:47:02 GMT+0900 (日本標準時),apigateway,0
  restapis/84dpa9uwg5/resources/juydrt,arn:aws:apigateway:us-east-1::/restapis/84dpa9uwg5/resources/juydrt,apigateway:restapis/resources,us-east-1,789912494767,-,AWS::ApiGateway::Resource,Sun Dec 06 2026 14:46:44 GMT+0900 (日本標準時),apigateway,0
  service-role/AWSLambdaBasicExecutionRole,arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole,iam:policy,global,789912494767,-,AWS::IAM::Policy,Sun Dec 06 2026 14:46:43 GMT+0900 (日本標準時),iam,0
  restapis/84dpa9uwg5/deployments/bngz7m,arn:aws:apigateway:us-east-1::/restapis/84dpa9uwg5/deployments/bngz7m,apigateway:restapis/deployments,us-east-1,789912494767,-,AWS::ApiGateway::Deployment,Sun Dec 06 2026 14:47:03 GMT+0900 (日本標準時),apigateway,0
  simplechat-chat,arn:aws:lambda:us-east-1:789912494767:function:simplechat-chat,lambda:function,us-east-1,789912494767,-,AWS::Lambda::Function,Sun Dec 06 2026 14:47:02 GMT+0900 (日本標準時),lambda,0
  restapis/84dpa9uwg5,arn:aws:apigateway:us-east-1::/restapis/84dpa9uwg5,apigateway:restapis,us-east-1,789912494767,-,AWS::ApiGateway::RestApi,Sun Dec 06 2026 14:46:43 GMT+0900 (日本標準時),apigateway,0
  restapis/84dpa9uwg5/resources/juydrt/methods/OPTIONS,arn:aws:apigateway:us-east-1::/restapis/84dpa9uwg5/resources/juydrt/methods/OPTIONS,apigateway:restapis/resources/methods,us-east-1,789912494767,-,AWS::ApiGateway::Method,Sun Dec 06 2026 14:46:45 GMT+0900 (日本標準時),apigateway,0
  AWSReservedSSO_Student_b1a6cf65d506c1d4,arn:aws:iam::789912494767:role/AWSReservedSSO_Student_b1a6cf65d506c1d4,iam:role,global,789912494767,-,AWS::IAM::Role,Sat Nov 28 2026 20:51:36 GMT+0900 (日本標準時),iam,0
  us-east-1_TQ8L2MbUN,arn:aws:cognito-idp:us-east-1:789912494767:userpool/us-east-1_TQ8L2MbUN,cognito-idp:userpool,us-east-1,789912494767,-,AWS::Cognito::UserPool,Sun Dec 06 2026 14:46:43 GMT+0900 (日本標準時),cognito-idp,0
  simplechat-web-c179f3ad4da7b40a892c70e35e,arn:aws:s3:::simplechat-web-c179f3ad4da7b40a892c70e35e,s3:bucket,us-east-1,789912494767,-,AWS::S3::Bucket,Sun Dec 06 2026 14:46:42 GMT+0900 (日本標準時),s3,0
  restapis/84dpa9uwg5/resources/f4kj1rubri,arn:aws:apigateway:us-east-1::/restapis/84dpa9uwg5/resources/f4kj1rubri,apigateway:restapis/resources,us-east-1,789912494767,-,AWS::ApiGateway::Resource,Sun Dec 06 2026 14:46:43 GMT+0900 (日本標準時),apigateway,0
  simplechat-tfstate-789912494767-us-east-1,arn:aws:s3:::simplechat-tfstate-789912494767-us-east-1,s3:bucket,us-east-1,789912494767,-,AWS::S3::Bucket,Sun Dec 06 2026 12:52:52 GMT+0900 (日本標準時),s3,0
  restapis/84dpa9uwg5/resources/f4kj1rubri/methods/OPTIONS,arn:aws:apigateway:us-east-1::/restapis/84dpa9uwg5/resources/f4kj1rubri/methods/OPTIONS,apigateway:restapis/resources/methods,us-east-1,789912494767,-,AWS::ApiGateway::Method,Sun Dec 06 2026 14:46:45 GMT+0900 (日本標準時),apigateway,0
  restapis/84dpa9uwg5/stages/prod,arn:aws:apigateway:us-east-1::/restapis/84dpa9uwg5/stages/prod,apigateway:restapis/stages,us-east-1,789912494767,-,AWS::ApiGateway::Stage,Sun Dec 06 2026 14:47:05 GMT+0900 (日本標準時),apigateway,0
  ```
  - 月額試算：
    - 公式情報：[AWS Amazon Bedrock 料金ページ](https://aws.amazon.com/jp/bedrock/pricing/)

    - 前提条件
      | 項目        | 設定値          |
      | --------- | ------------ |
      | 月間リクエスト数  | 20,000回      |
      | 1回あたりの入力  | 2,000 Tokens |
      | 1回あたりの出力  | 500 Tokens   |
      | 為替レート（仮定） | 1ドル＝150円     |

    - 月間トークン数と費用
      | 項目                | 入力         | 出力         |
      | ----------------- | ---------- | ---------- |
      | 月間トークン数           | 40,000,000 | 10,000,000 |
      | 100万 Tokensあたりの単価 | $0.06      | $0.24      |
      | 月額費用（USD）         | $2.40      | $2.40      |
      | 月額費用（JPY）         | 360円       | 360円       |

    - 計算式
      - 入力費用：20,000 × 2,000 ÷ 1,000 × $0.00006 ＝ $2.40
      - 出力費用：20,000 × 500 ÷ 1,000 × $0.00024 ＝ $2.40
      - 合計費用：$2.40 ＋ $2.40 ＝ **$4.80**

    - 推論費用の見積もり結果
      - 月間推論費用：$4.80（720円）
      - 入力費用（50%）：$2.40 / 360円
      - 出力費用（50%）：$2.40 / 360円
      - 1回あたりの推論費用：$0.00024（0.036円）
　　　 - 年間推論費用：$57.60（8,640円）


- AI ツールを使った箇所と、自分で確かめた範囲：
  - 推論費用の見積もり作成でChatGPTを利用
- 気づき・疑問：

### 実装 の記録

- 変更したところと理由：推論モデルを変更
- plan の差分（最後の行と、変わるリソース）：
  ```
  Changes to Outputs:
  ~ model_id                   = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-pro-v1:0"
  ```
- 変更の前後の結果（同じ質問での違い）：
  - us.amazon.nova-lite-v1
  ```
  ### 日本語のウェブサイト

  1. **ドローンラボ**

  - URL: [ドローンラボ](https://drone-lab.jp/)

  - ドローンの設計、組み立て、飛行制御などのチュートリアルや情報が豊富です。

  2. **ドローンラボTV**

  - URL: [ドローンラボTV](https://www.youtube.com/channel/UCQ3zQmXh1qvFp9t7NfYc-0A)

  - YouTubeチャンネルでドローンの自作や飛行制御、改造の動画がアップされています。

  3. **ドローンスクールジャパン**

  - URL: [ドローンスクールジャパン](https://drone-school.jp/)

  - ドローンの基礎知識から自作、プログラミング、レースまで幅広く学べます。

  4. **ドローン総合サイト - ドローンラボ**

  - URL: [ドローン総合サイト - ドローンラボ](https://www.drone-lab.jp/)

  - 初心者向けから上級者向けまで、ドローンの自作に関する情報が豊富です。

  ### 英語のウェブサイト

  1. **DroneZon**

  - URL: [DroneZon](https://dronezon.com/)

  - ドローンの購入ガイド、レビュー、チュートリアル、自作に関する情報が充実しています。

  2. **DIY Drones**

  - URL: [DIY Drones](https://diydrones.com/)

  - ドローンの設計、組み立て、飛行制御に関するチュートリアルやコミュニティ情報が豊富です。

  3. **Instructables - Drones**

  - URL: [Instructables - Drones](https://www.instructables.com/howto/drones/)

  - DIYプロジェクトのステップバイステップガイドがたくさんあります。

  4. **ArduPilot**

  - URL: [ArduPilot](https://ardupilot.org/)

  - ドローンの飛行制御ソフトウェア（APM, ArduCopterなど）に関する情報
  ```
  - us.amazon.nova-pro-v1
  ```
  ドローンを自作する際に役立つウェブサイトをいくつか紹介します。日本語と英語の両方のウェブサイトが含まれています。

  ### 日本語ウェブサイト

  #### 1. **ドローンラボ**

  - **URL**: [ドローンラボ](https://drone-lab.jp/)

  - **特徴**:

  - ドローンの自作や改造に関する記事が豊富です。

  - 初心者向けのガイドや、パーツの選び方など、基本的な情報から応用までカバーしています。

  - コミュニティフォーラムもあり、他のユーザーとの情報交換が可能です。

  #### 2. **Maker Faire Tokyo**

  - **URL**: [Maker Faire Tokyo](https://makerfaire.tokyo/)

  - **特徴**:

  - メイカームーブメントを支援するイベントや情報を提供しています。

  - ドローンの自作に関するワークショップや、関連するプロジェクトの紹介があります。

  ### 英語ウェブサイト

  #### 1. **DroneBuilds**

  - **URL**: [DroneBuilds](https://dronebuilds.co/)

  - **特徴**:

  - ドローンの設計図やパーツリストを提供しています。

  - コミュニティフォーラムがあり、他のドローン愛好家と情報交換ができます。

  - 初心者から上級者まで幅広いプロジェクトが紹介されています。

  #### 2. **MultiGP**

  - **URL**: [MultiGP](https://www.multigp.com/)

  - **特徴**:

  - レースドローンの設計や改造に関する情報が豊富です。

  - レースイベントの情報や、コミュニティによるサポートもあります。

  - ハウツーガイドやチュートリアルが充実しています。

  #### 3. **DroneDJ**

  - **URL**: [DroneDJ](https://dronedj.com/)

  - **特徴**:

  - ドローンに関する最新ニュースやレビューを提供しています。

  - 自作ドローンに関する記事や、役立つツールの紹介もあります。

  これらのウェブサイトは、ドローンの自作に必要な知識、パーツの選び方、組み立て方などについての情報が豊富です。初心者でも分かりやすいガイドが用意されているので、ぜひ参考にしてみてください。
  ```
- 戻し方と、戻した結果：
 - terraform.tfvarsを編集して保存
 - terraform plan
 - terraform apply
 - 同じプロンプトに対して、元のモデルでの応答と同じであることを確認できた

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
  - 接続先：Gemini API（`generativelanguage.googleapis.com`）
  - Lambda の設定：`gemini-3.5-flash-lite`
- API の仕様（認証・リクエストとレスポンスの形）：
  - `POST /v1beta/models/{model}:generateContent` に JSON の `contents` と `parts` を送る。認証には `x-goog-api-key` ヘッダーを使い、応答は `candidates` 内の `content.parts` から取得する。
- API キーの渡し方：
  - Google AI Studio で発行したキーを Secrets Manager の `simplechat/gemini-api-key-v2`（`us-east-1`）にプレーンテキストで保存する。Lambda は環境変数のシークレット ARN を使って値を取得し、`x-goog-api-key` ヘッダーに設定する。キーの値は記録しない。
- 観測した失敗と、その原因・修正の根拠：
  - ブラウザでは HTTP 500、Lambda ログでは Gemini API の HTTP 400 `INVALID_ARGUMENT: API key not valid` が発生した。
  - Lambda 環境変数のシークレット ARN と、Secrets Manager の v2 シークレットの ARN が一致することを確認した。ただし、ARN の一致だけではシークレット内のキー値が curl で使った値と同じかは確認できない。
  - PC からの curl では応答があったが、Lambda のエラーは解消していないため、根本原因は未特定。Lambda がキーを実行環境内にキャッシュする点を踏まえ、無効キー応答時に Secrets Manager から値を再取得して一度だけ再試行する処理を追加した。
- 動作の結果（Lambda のログなど）：
  - Seacrets Managerからのキーを取り出す実装に誤りがあった。修正して、Geminiを用いてチャットができることを確認できた。
  ```
  2026-12-07T11:09:01.477+09:00 Using provider and model: gemini gemini-3.5-flash-lite
  2026-12-07T11:09:06.376+09:00 REPORT RequestId: 58711c19-d658-4fa7-a562-99b3de3a3a78	Duration: 4898.92 ms	Billed Duration: 5259 ms	Memory Size: 128 MB	Max Memory Used: 91 MB	Init Duration: 359.42 ms		
  ```
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：
  - 未実施。

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：後で行う（予定の時期：2027年1月3日）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
