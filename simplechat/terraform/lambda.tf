# ------------------------------------------------------------
# アプリの処理：AWS Lambda（lambda/index.py）
# ------------------------------------------------------------
locals {
  chat_function_name = "${var.project_name}-chat"
  gemini_api_key_secret_name = (
    var.gemini_api_key_secret_name != ""
    ? var.gemini_api_key_secret_name
    : "${var.project_name}/gemini-api-key"
  )
  openai_api_key_secret_name = (
    var.openai_api_key_secret_name != ""
    ? var.openai_api_key_secret_name
    : "${var.project_name}/openai-api-key"
  )
}

# Lambda が引き受ける実行ロール
data "aws_iam_policy_document" "lambda_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "chat_lambda" {
  name               = "${var.project_name}-chat-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

# CloudWatch Logs へログを書き込む権限（AWS 管理ポリシー）
resource "aws_iam_role_policy_attachment" "chat_lambda_basic" {
  role       = aws_iam_role.chat_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# Gemini API キーを読む権限（Bedrock を選ぶ場合は作成しない）
data "aws_secretsmanager_secret" "gemini_api_key" {
  count = var.llm_provider == "gemini" ? 1 : 0
  name  = local.gemini_api_key_secret_name
}

data "aws_iam_policy_document" "chat_lambda_gemini_secret" {
  count = var.llm_provider == "gemini" ? 1 : 0
  statement {
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [data.aws_secretsmanager_secret.gemini_api_key[0].arn]
  }
}

resource "aws_iam_role_policy" "chat_lambda_gemini_secret" {
  count  = var.llm_provider == "gemini" ? 1 : 0
  name   = "gemini-api-key-read"
  role   = aws_iam_role.chat_lambda.id
  policy = data.aws_iam_policy_document.chat_lambda_gemini_secret[0].json
}

# OpenAI API キーを読む権限（OpenAI を選ぶ場合のみ作成）
data "aws_secretsmanager_secret" "openai_api_key" {
  count = var.llm_provider == "openai" ? 1 : 0
  name  = local.openai_api_key_secret_name
}

data "aws_iam_policy_document" "chat_lambda_openai_secret" {
  count = var.llm_provider == "openai" ? 1 : 0
  statement {
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [data.aws_secretsmanager_secret.openai_api_key[0].arn]
  }
}

resource "aws_iam_role_policy" "chat_lambda_openai_secret" {
  count  = var.llm_provider == "openai" ? 1 : 0
  name   = "openai-api-key-read"
  role   = aws_iam_role.chat_lambda.id
  policy = data.aws_iam_policy_document.chat_lambda_openai_secret[0].json
}

# Bedrock を選ぶ場合だけ、モデル呼び出し権限と共有ロールへの切り替え権限を付与
data "aws_iam_policy_document" "chat_lambda_bedrock" {
  count = var.llm_provider == "bedrock" ? 1 : 0

  statement {
    actions = [
      "bedrock:InvokeModel",
      "bedrock:InvokeModelWithResponseStream",
    ]
    resources = ["*"]
  }

  dynamic "statement" {
    for_each = var.shared_bedrock_role_arn == "" ? [] : [var.shared_bedrock_role_arn]
    content {
      actions   = ["sts:AssumeRole"]
      resources = [statement.value]
    }
  }
}

resource "aws_iam_role_policy" "chat_lambda_bedrock" {
  count  = var.llm_provider == "bedrock" ? 1 : 0
  name   = "bedrock-invoke"
  role   = aws_iam_role.chat_lambda.id
  policy = data.aws_iam_policy_document.chat_lambda_bedrock[0].json
}

# ロググループを Terraform で管理し、保持期間を設定する。
# （Lambda 任せで自動作成させると、terraform destroy 後もログが残る）
resource "aws_cloudwatch_log_group" "chat_lambda" {
  name              = "/aws/lambda/${local.chat_function_name}"
  retention_in_days = var.log_retention_days
}

# lambda/ ディレクトリを zip にまとめる
data "archive_file" "chat_lambda" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda"
  output_path = "${path.module}/.build/chat_lambda.zip"
  excludes    = ["__pycache__"]
}

resource "aws_lambda_function" "chat" {
  function_name = local.chat_function_name
  role          = aws_iam_role.chat_lambda.arn

  runtime     = "python3.14"
  handler     = "index.lambda_handler"
  timeout     = var.lambda_timeout_seconds
  memory_size = 128

  filename         = data.archive_file.chat_lambda.output_path
  source_code_hash = data.archive_file.chat_lambda.output_base64sha256

  environment {
    variables = {
      LLM_PROVIDER              = var.llm_provider
      MODEL_ID                  = var.model_id
      GEMINI_API_KEY_SECRET_ARN = var.llm_provider == "gemini" ? data.aws_secretsmanager_secret.gemini_api_key[0].arn : ""
      OPENAI_API_KEY_SECRET_ARN = var.llm_provider == "openai" ? data.aws_secretsmanager_secret.openai_api_key[0].arn : ""
      SHARED_BEDROCK_ROLE_ARN   = var.shared_bedrock_role_arn
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.chat_lambda_basic,
    aws_iam_role_policy.chat_lambda_gemini_secret,
    aws_iam_role_policy.chat_lambda_openai_secret,
    aws_iam_role_policy.chat_lambda_bedrock,
    aws_cloudwatch_log_group.chat_lambda,
  ]
}
