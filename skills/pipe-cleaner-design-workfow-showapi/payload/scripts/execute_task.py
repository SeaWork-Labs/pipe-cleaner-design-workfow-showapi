#!/usr/bin/env python3
"""
扭扭棒造型设计 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --img-url "实物图片URL或Base64" --design-guidance "Q版可爱风格" --async

基于用户上传的实物图片，通过视觉理解提取特征，估算扭扭棒用料，
融合生成包含造型与简体中文用料说明的生图提示词，最终生成设计图。
提交成功后仅返回 task_id，请配合 query_task.py 轮询查询任务结果。

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse

# 扭扭棒造型设计工作流 flow_id
FLOW_ID = "6a797e423c51f2ec2103711c"


def execute_task(
    img_url: str,
    design_guidance: str = "",
    mode: str = "async"
) -> dict:
    """
    执行扭扭棒造型设计任务（异步提交）

    Args:
        img_url: 实物图片的URL或Base64编码字符串（必填）
        design_guidance: 用户的设计指导（可选，如"Q版可爱风格"）
        mode: 调用模式 async 或 sync

    Returns:
        dict: 包含 showapi_res_body（含 task_id）、showapi_res_code 等字段的响应
    """
    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 入参校验与数据清洗
    img_url = str(img_url).strip() if img_url else ""
    if not img_url:
        raise ValueError("img_url 不能为空，请提供实物图片的 URL 或 Base64 编码字符串。")

    design_guidance = str(design_guidance).strip() if design_guidance else ""

    # 3. 构建请求
    url = f"https://route.showapi.com/flow/execute/{FLOW_ID}"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（design_guidance 为可选参数，有值时才携带）
    payload = {
        "img_url": img_url
    }
    if design_guidance:
        payload["design_guidance"] = design_guidance

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="扭扭棒造型设计 - 执行任务")
    parser.add_argument("--img-url", "-i", required=True, help="实物图片的URL或Base64编码字符串（必填）")
    parser.add_argument("--design-guidance", "-g", default="", help="用户的设计指导（可选，如Q版可爱风格）")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync", help="使用异步模式")

    args = parser.parse_args()

    result = execute_task(
        img_url=args.img_url,
        design_guidance=args.design_guidance,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()