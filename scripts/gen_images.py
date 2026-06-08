#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
火山方舟(ARK)Doubao-Seedream 文生图 -> 保存 PNG。
纯标准库;方舟 API Key(Bearer)从本地 env 文件读取,绝不写死。

为什么是方舟而不是"智能视觉服务":用户开通的「智能绘图(文生图)」属于火山
"大模型"产品,走方舟 ARK 通道(OpenAI 兼容的 images/generations 接口 + Bearer
鉴权),不是老的 visual.volcengineapi.com + AK/SK V4 签名那条线。

用法:
  python gen_images.py --prompt "..." --out C:\\path\\1.png
  python gen_images.py --prompts-file prompts.json --outdir C:\\out   # 批量,出 1.png/2.png/3.png

环境:
  密钥文件默认 C:\\Users\\Leo\\.volc_keys.env,含:
    ARK_API_KEY=ark-xxxxxxxx...

注意(Seedream 4.5 实测):
  - size 必须 >= 3,686,400 像素(约 1920x1920),否则报 InvalidParameter。
  - 小红书竖屏默认用 3:4 的 1728x2304(=3,981,312 像素)。
"""
import os, json, base64, argparse
import urllib.request, urllib.error

DEFAULT_KEYFILE = r"C:\Users\Leo\.volc_keys.env"
ARK_URL = "https://ark.cn-beijing.volces.com/api/v3/images/generations"
DEFAULT_MODEL = "doubao-seedream-4-5-251128"  # Doubao-Seedream-4.5,已开通、有免费额度
DEFAULT_SIZE = "1728x2304"                    # 3:4 竖屏,满足最小像素要求


def load_ark_key(path):
    key = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("ARK_API_KEY="):
                key = line.split("=", 1)[1].strip()
    if not key:
        raise SystemExit("keyfile 缺少 ARK_API_KEY: " + path)
    return key


def gen_one(key, prompt, out, model, size):
    body = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "size": size,
            "response_format": "url",
            "watermark": False,
        }
    ).encode("utf-8")
    req = urllib.request.Request(ARK_URL, data=body, method="POST")
    req.add_header("Authorization", "Bearer " + key)
    req.add_header("Content-Type", "application/json")
    try:
        resp = urllib.request.urlopen(req, timeout=120)
        data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8")
        try:
            err = json.loads(text).get("error", {})
            raise SystemExit(
                "出图失败 HTTP=%s code=%s message=%s"
                % (e.code, err.get("code"), err.get("message"))
            )
        except SystemExit:
            raise
        except Exception:
            raise SystemExit("出图失败 HTTP=%s body=%s" % (e.code, text[:500]))

    items = data.get("data") or []
    if not items:
        raise SystemExit("响应无图片数据: " + json.dumps(data, ensure_ascii=False)[:500])
    item = items[0]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if item.get("b64_json"):
        img = base64.b64decode(item["b64_json"])
    else:
        url = item.get("url")
        if not url:
            raise SystemExit("响应既无 url 也无 b64_json: " + json.dumps(item)[:300])
        img = urllib.request.urlopen(url, timeout=120).read()
    with open(out, "wb") as f:
        f.write(img)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt")
    ap.add_argument("--out")
    ap.add_argument("--prompts-file")
    ap.add_argument("--outdir")
    ap.add_argument("--keyfile", default=DEFAULT_KEYFILE)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--size", default=DEFAULT_SIZE)
    args = ap.parse_args()
    key = load_ark_key(args.keyfile)

    if args.prompts_file:
        with open(args.prompts_file, encoding="utf-8") as f:
            prompts = json.load(f)
        outdir = args.outdir or "."
        results = []
        for i, p in enumerate(prompts, 1):
            out = os.path.join(outdir, "%d.png" % i)
            results.append(gen_one(key, p, out, args.model, args.size))
        print(json.dumps({"ok": True, "files": results}, ensure_ascii=False))
    else:
        if not args.prompt or not args.out:
            raise SystemExit("需要 --prompt 和 --out (或用 --prompts-file/--outdir)")
        out = gen_one(key, args.prompt, args.out, args.model, args.size)
        print(json.dumps({"ok": True, "file": out}, ensure_ascii=False))


if __name__ == "__main__":
    main()
