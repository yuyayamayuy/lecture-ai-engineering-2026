# lambda/index.py
import json
import os
import boto3
import re
from datetime import datetime, timedelta, timezone
from botocore.config import Config
from botocore.exceptions import ClientError
import urllib.error
import urllib.parse
import urllib.request

LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "gemini")
MODEL_ID = os.environ.get("MODEL_ID", "gemini-3.5-flash-lite")
GEMINI_API_KEY_SECRET_ARN = os.environ.get("GEMINI_API_KEY_SECRET_ARN", "")
OPENAI_API_KEY_SECRET_ARN = os.environ.get("OPENAI_API_KEY_SECRET_ARN", "")
gemini_api_key = None
openai_api_key = None
bedrock_client = None
bedrock_region = None

SHARED_BEDROCK_ROLE_ARN = os.environ.get("SHARED_BEDROCK_ROLE_ARN", "")
use_shared_bedrock = False
shared_bedrock_client = None
shared_bedrock_expiration = None

# 1 回のリクエストで受け付ける量の上限
MAX_MESSAGE_CHARS = 4000     # 1 つのメッセージの文字数
MAX_HISTORY_MESSAGES = 20    # モデルに送る会話の履歴の数（古いものから捨てる）

# 画面に返す HTTP ヘッダー（CORS）
RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}


# リクエストの内容に誤りがあるときに使う例外（400 を返す）
class BadRequest(Exception):
    pass


def extract_region_from_arn(arn):
    match = re.search(r"arn:aws:lambda:([^:]+):", arn)
    if match:
        return match.group(1)
    return "us-east-1"


def cannot_use_own_bedrock(error):
    if not isinstance(error, ClientError):
        return False
    code = error.response.get("Error", {}).get("Code", "")
    message = error.response.get("Error", {}).get("Message", "")
    return ((code == "AccessDeniedException" and "being verified" in message)
            or (code == "ThrottlingException" and "tokens per day" in message))


def get_shared_bedrock_client():
    global shared_bedrock_client, shared_bedrock_expiration
    now = datetime.now(timezone.utc)
    if shared_bedrock_client is None or shared_bedrock_expiration - now < timedelta(minutes=5):
        credentials = boto3.client("sts", region_name=bedrock_region).assume_role(
            RoleArn=SHARED_BEDROCK_ROLE_ARN,
            RoleSessionName="simplechat-shared-bedrock",
        )["Credentials"]
        shared_bedrock_client = boto3.client(
            "bedrock-runtime",
            region_name=bedrock_region,
            aws_access_key_id=credentials["AccessKeyId"],
            aws_secret_access_key=credentials["SecretAccessKey"],
            aws_session_token=credentials["SessionToken"],
        )
        shared_bedrock_expiration = credentials["Expiration"]
    return shared_bedrock_client


def invoke_bedrock(**kwargs):
    global use_shared_bedrock
    if not use_shared_bedrock:
        try:
            return bedrock_client.invoke_model(**kwargs)
        except ClientError as error:
            if not SHARED_BEDROCK_ROLE_ARN or not cannot_use_own_bedrock(error):
                raise
            print("This account cannot use Bedrock yet:", error.response["Error"]["Code"])
            print("Switching to the shared Bedrock role:", SHARED_BEDROCK_ROLE_ARN)
            use_shared_bedrock = True
    return get_shared_bedrock_client().invoke_model(**kwargs)


def make_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": RESPONSE_HEADERS,
        "body": json.dumps(body)
    }


def parse_api_key_secret(secret_string, name):
    """SecretString がプレーンテキストでも {"key": "sk-..."} 形式の JSON でもキーを取り出す"""
    if not isinstance(secret_string, str) or not secret_string.strip():
        raise RuntimeError(f"{name} API key secret is empty")
    value = secret_string.strip()
    if value.startswith("{"):
        try:
            data = json.loads(value)
        except json.JSONDecodeError:
            return value
        if isinstance(data, dict):
            strings = [v.strip() for v in data.values() if isinstance(v, str) and v.strip()]
            if len(strings) == 1:
                return strings[0]
            raise RuntimeError(f"{name} API key secret is JSON with {len(strings)} string values; expected 1")
    return value


def get_gemini_api_key():
    global gemini_api_key
    if gemini_api_key is None:
        if not GEMINI_API_KEY_SECRET_ARN:
            raise RuntimeError("GEMINI_API_KEY_SECRET_ARN is not configured")
        secret = boto3.client("secretsmanager").get_secret_value(
            SecretId=GEMINI_API_KEY_SECRET_ARN
        )
        gemini_api_key = parse_api_key_secret(secret.get("SecretString"), "Gemini")
        if not isinstance(gemini_api_key, str) or not gemini_api_key:
            raise RuntimeError("Gemini API key secret is empty")
    return gemini_api_key


def invoke_gemini(messages):
    global gemini_api_key
    contents = [
        {
            "role": "model" if msg["role"] == "assistant" else "user",
            "parts": [{"text": msg["content"]}],
        }
        for msg in messages
    ]
    request_payload = {
        "contents": contents,
        "generationConfig": {
            "maxOutputTokens": 512,
            "temperature": 0.7,
            "topP": 0.9,
        },
    }
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{urllib.parse.quote(MODEL_ID, safe='')}:generateContent"
    )
    response_body = {}
    for attempt in range(2):
        request = urllib.request.Request(
            url,
            data=json.dumps(request_payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": get_gemini_api_key(),
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                response_body = json.loads(response.read())
            break
        except urllib.error.HTTPError as error:
            try:
                error_body = json.loads(error.read(4096))
            except (UnicodeDecodeError, json.JSONDecodeError):
                error_body = {}
            api_error = error_body.get("error") if isinstance(error_body, dict) else None
            api_status = api_error.get("status") if isinstance(api_error, dict) else None
            api_message = api_error.get("message") if isinstance(api_error, dict) else None
            invalid_api_key = (
                api_status == "API_KEY_INVALID"
                or (
                    isinstance(api_message, str)
                    and "api key not valid" in api_message.lower()
                )
            )
            if attempt == 0 and invalid_api_key:
                print("Gemini rejected the cached API key; refreshing the secret and retrying once.")
                gemini_api_key = None
                continue

            details = []
            if isinstance(api_error, dict):
                for key in ("status", "message"):
                    value = api_error.get(key)
                    if isinstance(value, str) and value:
                        details.append(value)
            diagnostic = " ".join(" ".join(details).split())[:500]
            suffix = f": {diagnostic}" if diagnostic else ""
            raise RuntimeError(
                f"Gemini API returned HTTP {error.code}{suffix}"
            ) from error

    candidates = response_body.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise RuntimeError("Gemini API returned no candidates")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(
        part["text"]
        for part in parts
        if (isinstance(part, dict)
            and isinstance(part.get("text"), str)
            and not part.get("thought"))
    )
    if not text:
        raise RuntimeError("Gemini API returned no response text")
    return text


def get_openai_api_key():
    global openai_api_key
    if openai_api_key is None:
        if not OPENAI_API_KEY_SECRET_ARN:
            raise RuntimeError("OPENAI_API_KEY_SECRET_ARN is not configured")
        secret = boto3.client("secretsmanager").get_secret_value(
            SecretId=OPENAI_API_KEY_SECRET_ARN
        )
        openai_api_key = parse_api_key_secret(secret.get("SecretString"), "OpenAI")
        if not isinstance(openai_api_key, str) or not openai_api_key:
            raise RuntimeError("OpenAI API key secret is empty")
    return openai_api_key


def invoke_openai(messages):
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps({
            "model": MODEL_ID,
            "messages": messages,
            "max_completion_tokens": 512,
            "temperature": 0.7,
        }).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {get_openai_api_key()}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            response_body = json.loads(response.read())
    except urllib.error.HTTPError as error:
        try:
            error_body = json.loads(error.read(4096))
        except (UnicodeDecodeError, json.JSONDecodeError):
            error_body = {}
        api_error = error_body.get("error") if isinstance(error_body, dict) else None
        detail = api_error.get("message") if isinstance(api_error, dict) else None
        suffix = f": {detail[:500]}" if isinstance(detail, str) and detail else ""
        raise RuntimeError(f"OpenAI API returned HTTP {error.code}{suffix}") from error

    choices = response_body.get("choices")
    if not isinstance(choices, list) or not choices:
        raise RuntimeError("OpenAI API returned no choices")
    message = choices[0].get("message")
    text = message.get("content") if isinstance(message, dict) else None
    if not isinstance(text, str) or not text:
        raise RuntimeError("OpenAI API returned no response text")
    return text


def invoke_bedrock_model(messages, context):
    global bedrock_client, bedrock_region
    if bedrock_client is None:
        bedrock_region = extract_region_from_arn(context.invoked_function_arn)
        bedrock_client = boto3.client(
            "bedrock-runtime",
            region_name=bedrock_region,
            config=Config(retries={"mode": "standard", "max_attempts": 2}),
        )
        print(f"Initialized Bedrock client in region: {bedrock_region}")

    bedrock_messages = [
        {
            "role": "assistant" if msg["role"] == "assistant" else "user",
            "content": [{"text": msg["content"]}],
        }
        for msg in messages
    ]
    request_payload = {
        "messages": bedrock_messages,
        "inferenceConfig": {
            "maxTokens": 512,
            "stopSequences": [],
            "temperature": 0.7,
            "topP": 0.9,
        },
    }
    response = invoke_bedrock(
        modelId=MODEL_ID,
        body=json.dumps(request_payload),
        contentType="application/json",
    )
    response_body = json.loads(response["body"].read())
    content = (
        response_body.get("output", {})
        .get("message", {})
        .get("content", [])
    )
    if not content or not isinstance(content[0].get("text"), str):
        raise RuntimeError("Bedrock returned no response text")
    return content[0]["text"]


# リクエストボディを確かめ、メッセージと会話履歴を取り出す
def parse_request(event):
    try:
        body = json.loads(event.get('body') or '')
    except json.JSONDecodeError:
        raise BadRequest("request body must be JSON")
    if not isinstance(body, dict):
        raise BadRequest("request body must be a JSON object")

    message = body.get('message')
    if not isinstance(message, str) or not message.strip():
        raise BadRequest("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise BadRequest(f"message must be at most {MAX_MESSAGE_CHARS} characters")

    conversation_history = body.get('conversationHistory', [])
    if not isinstance(conversation_history, list):
        raise BadRequest("conversationHistory must be a list")
    for msg in conversation_history:
        if (not isinstance(msg, dict)
                or msg.get("role") not in ("user", "assistant")
                or not isinstance(msg.get("content"), str)
                or len(msg["content"]) > MAX_MESSAGE_CHARS):
            raise BadRequest("conversationHistory has an invalid message")

    # 新しいほうから MAX_HISTORY_MESSAGES 件だけ使う。
    # 会話はユーザーの発言から始める必要があるので、先頭の assistant は捨てる
    history = conversation_history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]

    return message, history


def lambda_handler(event, context):
    try:
        # event には、ログインのトークン（Authorization ヘッダー）やメールアドレスが
        # 含まれるため、ログにはそのまま書かない

        # リクエストボディの解析
        message, conversation_history = parse_request(event)

        print("Using provider and model:", LLM_PROVIDER, MODEL_ID)

        messages = conversation_history.copy()
        messages.append({"role": "user", "content": message})
        if LLM_PROVIDER == "gemini":
            assistant_response = invoke_gemini(messages)
        elif LLM_PROVIDER == "openai":
            assistant_response = invoke_openai(messages)
        elif LLM_PROVIDER == "bedrock":
            assistant_response = invoke_bedrock_model(messages, context)
        else:
            raise RuntimeError(f"Unsupported LLM_PROVIDER: {LLM_PROVIDER}")

        # アシスタントの応答を会話履歴に追加
        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        # 成功レスポンスの返却
        return make_response(200, {
            "success": True,
            "response": assistant_response,
            "conversationHistory": messages
        })

    except BadRequest as error:
        print("Bad request:", str(error))
        return make_response(400, {
            "success": False,
            "error": str(error)
        })

    except Exception as error:
        # 詳しい内容はログにだけ書く
        print("Error:", str(error))
        return make_response(500, {
            "success": False,
            "error": "Internal server error"
        })
