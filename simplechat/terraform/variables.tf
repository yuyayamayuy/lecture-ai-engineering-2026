variable "aws_region" {
  description = "デプロイ先の AWS リージョン"
  type        = string
  default     = "us-east-1"
}

variable "allowed_account_ids" {
  description = "適用を許可する AWS アカウント ID のリスト。null の場合は制限しない"
  type        = list(string)
  default     = null
}

variable "allowed_emails" {
  description = "ログインできるユーザーのメールアドレスのリスト。ここにないアドレスではサインアップもログインもできない"
  type        = list(string)

  validation {
    condition     = length(var.allowed_emails) > 0
    error_message = "allowed_emails に、ログインに使うメールアドレスを 1 つ以上書いてください。"
  }

  validation {
    condition     = alltrue([for e in var.allowed_emails : can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", e))])
    error_message = "allowed_emails には、メールアドレスの形（例：name@example.ac.jp）で書いてください。"
  }

  validation {
    condition     = alltrue([for e in var.allowed_emails : !endswith(lower(e), "@example.com")])
    error_message = "allowed_emails が例のまま（@example.com）です。自分のメールアドレスに書き換えてください。"
  }

  validation {
    condition     = length(distinct([for e in var.allowed_emails : lower(e)])) == length(var.allowed_emails)
    error_message = "allowed_emails に同じメールアドレスが重複しています。"
  }
}

variable "project_name" {
  description = "リソース名の接頭辞とタグに使うプロジェクト名（英小文字・数字・ハイフン）"
  type        = string
  default     = "simplechat"

  validation {
    condition     = can(regex("^[a-z0-9-]{3,20}$", var.project_name))
    error_message = "project_name は英小文字・数字・ハイフンで 3〜20 文字にしてください。"
  }
}

variable "gemini_api_key_secret_name" {
  description = "Gemini API キーを保存した Secrets Manager の名前。空の場合は project_name/gemini-api-key"
  type        = string
  default     = ""
}

variable "openai_api_key_secret_name" {
  description = "OpenAI API キーを保存した Secrets Manager の名前。空の場合は project_name/openai-api-key"
  type        = string
  default     = ""
}

variable "model_id" {
  description = "選択したプロバイダーから呼び出すモデル名またはモデル ID"
  type        = string
  default     = "gemini-3.5-flash-lite"
}

variable "llm_provider" {
  description = "Lambda が使用する LLM プロバイダー（gemini、openai、または bedrock）"
  type        = string
  default     = "gemini"

  validation {
    condition     = contains(["gemini", "openai", "bedrock"], var.llm_provider)
    error_message = "llm_provider は gemini、openai、または bedrock を指定してください。"
  }
}

# 第 7 回の授業のための一時的な仕組み。Bedrock を選んだ場合のみ使用。
variable "shared_bedrock_role_arn" {
  description = "Bedrock が利用できないときに切り替える共有ロール（空にすると無効）"
  type        = string
  default     = "arn:aws:iam::801829805030:role/simplechat-shared-bedrock"
}

variable "lambda_timeout_seconds" {
  description = "チャット用 Lambda のタイムアウト（秒）"
  type        = number
  default     = 30
}

variable "log_retention_days" {
  description = "Lambda のログ（CloudWatch Logs）の保持日数"
  type        = number
  default     = 7
}
