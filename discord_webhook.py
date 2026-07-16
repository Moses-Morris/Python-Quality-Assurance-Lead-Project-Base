import argparse
import json
import mimetypes
import os
import sys
import urllib.request
import urllib.error


def send_webhook(webhook_url, content=None, username=None, avatar_url=None, embeds=None, file_path=None, tts=False, mentions=None):
    payload = {}
    if content is not None:
        payload["content"] = content
    if username is not None:
        payload["username"] = username
    if avatar_url is not None:
        payload["avatar_url"] = avatar_url
    if embeds is not None:
        payload["embeds"] = embeds
    if tts:
        payload["tts"] = True
    if mentions is not None:
        # Discord has special mention formatting; the user can pass raw mention strings.
        payload["content"] = payload.get("content", "") + " " + " ".join(mentions)

    if file_path:
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        boundary = "----WebHookBoundary7MA4YWxkTrZu0gW"
        data = []
        data.append(f"--{boundary}")
        data.append('Content-Disposition: form-data; name="payload_json"')
        data.append("")
        data.append(json.dumps(payload))
        filename = os.path.basename(file_path)
        mimetype = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
        data.append(f"--{boundary}")
        data.append(f'Content-Disposition: form-data; name="file"; filename="{filename}"')
        data.append(f"Content-Type: {mimetype}")
        data.append("")
        body = "\r\n".join(data).encode("utf-8") + b"\r\n"
        with open(file_path, "rb") as f:
            body += f.read() + b"\r\n"
        body += f"--{boundary}--\r\n".encode("utf-8")
        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    else:
        body = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}

    request = urllib.request.Request(webhook_url, data=body, headers=headers, method="POST")

    try:
        with urllib.request.urlopen(request) as response:
            response_body = response.read().decode("utf-8")
            return response.getcode(), response_body
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        raise RuntimeError(f"Webhook request failed ({e.code}): {error_body}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error: {e.reason}")


def parse_embed(embed_str):
    try:
        return json.loads(embed_str)
    except json.JSONDecodeError as exc:
        raise argparse.ArgumentTypeError(f"Invalid embed JSON: {exc}")


def parse_mentions(mentions_str):
    return [mention.strip() for mention in mentions_str.split(",") if mention.strip()]


def main():
    parser = argparse.ArgumentParser(description="Send a Discord webhook message.")
    parser.add_argument("--webhook", required=True, help="Discord webhook URL")
    parser.add_argument("--content", help="Message content to send")
    parser.add_argument("--username", help="Webhook display username")
    parser.add_argument("--avatar-url", help="Webhook avatar URL")
    parser.add_argument("--embed", type=parse_embed, help="Embed JSON string")
    parser.add_argument("--file", dest="file_path", help="Path to local file to upload")
    parser.add_argument("--tts", action="store_true", help="Send as TTS message")
    parser.add_argument("--mentions", type=parse_mentions, help="Comma-separated mention strings, e.g. @everyone,<@123456789>")
    args = parser.parse_args()

    embeds = [args.embed] if args.embed else None

    try:
        status_code, response_body = send_webhook(
            args.webhook,
            content=args.content,
            username=args.username,
            avatar_url=args.avatar_url,
            embeds=embeds,
            file_path=args.file_path,
            tts=args.tts,
            mentions=args.mentions,
        )
        print(f"Webhook sent successfully: HTTP {status_code}")
        if response_body:
            print(response_body)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
