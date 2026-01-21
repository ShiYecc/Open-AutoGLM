#!/usr/bin/env python3
"""
iOS UI自动化测试入口脚本

用法:
    python run_ios.py [OPTIONS]

该脚本会自动读取testcase目录下的所有YAML测试用例文件，并逐一执行。
每个测试用例都会启动一个新的对话（任务）。

环境变量:
    PHONE_AGENT_BASE_URL: 模型API基础URL (默认: https://open.bigmodel.cn/api/paas/v4)
    PHONE_AGENT_MODEL: 模型名称 (默认: autoglm-phone)
    PHONE_AGENT_API_KEY: API密钥 (默认: b4aec4c5521d40c49ea39b5d1defd579.Qqlh8joyrE2awzbe)
    PHONE_AGENT_MAX_STEPS: 每个任务的最大步数 (默认: 100)
    PHONE_AGENT_WDA_URL: WebDriverAgent URL (默认: http://localhost:8100)
    PHONE_AGENT_DEVICE_ID: iOS设备UDID
"""

import argparse
import os
import sys
from pathlib import Path

from phone_agent.agent_ios import IOSAgentConfig, IOSPhoneAgent
from phone_agent.model import ModelConfig
from phone_agent.testcase_runner import TestCaseRunner

# 导入ios.py中的检查函数
from ios import check_system_requirements


def parse_args() -> argparse.Namespace:
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="iOS UI自动化测试 - 批量执行YAML测试用例",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    # 使用默认设置执行所有测试用例
    python run_ios.py

    # 指定模型端点
    python run_ios.py --base-url https://open.bigmodel.cn/api/paas/v4

    # 执行指定的测试用例文件
    python run_ios.py --testcase test_01_enter_myhome.yaml

    # 使用WiFi连接
    python run_ios.py --wda-url http://192.168.1.100:8100
        """,
    )

    # 模型选项
    parser.add_argument(
        "--base-url",
        type=str,
        default=os.getenv("PHONE_AGENT_BASE_URL", "https://open.bigmodel.cn/api/paas/v4"),
        help="模型API基础URL",
    )

    parser.add_argument(
        "--model",
        type=str,
        default=os.getenv("PHONE_AGENT_MODEL", "autoglm-phone"),
        help="模型名称",
    )

    parser.add_argument(
        "--api-key",
        type=str,
        default=os.getenv("PHONE_AGENT_API_KEY", "b4aec4c5521d40c49ea39b5d1defd579.Qqlh8joyrE2awzbe"),
        help="API密钥",
    )

    parser.add_argument(
        "--max-steps",
        type=int,
        default=int(os.getenv("PHONE_AGENT_MAX_STEPS", "100")),
        help="每个任务的最大步数",
    )

    # iOS设备选项
    parser.add_argument(
        "--device-id",
        "-d",
        type=str,
        default=os.getenv("PHONE_AGENT_DEVICE_ID"),
        help="iOS设备UDID",
    )

    parser.add_argument(
        "--wda-url",
        type=str,
        default=os.getenv("PHONE_AGENT_WDA_URL", "http://localhost:8100"),
        help="WebDriverAgent URL (默认: http://localhost:8100)",
    )

    # 测试用例选项
    parser.add_argument(
        "--testcase",
        "-t",
        type=str,
        help="指定要执行的测试用例文件（不指定则执行所有）",
    )

    parser.add_argument(
        "--testcase-dir",
        type=str,
        default="testcase",
        help="测试用例目录路径 (默认: testcase)",
    )

    # 其他选项
    parser.add_argument(
        "--quiet", "-q", action="store_true", help="减少输出信息"
    )

    parser.add_argument(
        "--lang",
        type=str,
        choices=["cn", "en"],
        default=os.getenv("PHONE_AGENT_LANG", "cn"),
        help="系统提示语言 (cn或en, 默认: cn)",
    )

    parser.add_argument(
        "--skip-checks",
        action="store_true",
        help="跳过系统检查和模型API检查",
    )

    return parser.parse_args()


def main():
    """主入口点"""
    args = parse_args()

    # 运行系统要求检查
    if not args.skip_checks:
        print("🔍 检查系统要求...")
        if not check_system_requirements(wda_url=args.wda_url):
            print("❌ 系统检查失败，请修复上述问题")
            sys.exit(1)

        # 注意：ios.py中模型API检查被注释掉了，这里也跳过
        # 如果需要可以取消注释并调用 check_model_api

    # 创建配置
    model_config = ModelConfig(
        base_url=args.base_url,
        model_name=args.model,
        api_key=args.api_key,
    )

    agent_config = IOSAgentConfig(
        max_steps=args.max_steps,
        wda_url=args.wda_url,
        device_id=args.device_id,
        verbose=not args.quiet,
        lang=args.lang,
    )

    # 创建iOS Agent
    agent = IOSPhoneAgent(
        model_config=model_config,
        agent_config=agent_config,
    )

    # 打印头部信息
    print("\n" + "=" * 70)
    print("iOS UI自动化测试 - 批量执行测试用例")
    print("=" * 70)
    print(f"模型: {model_config.model_name}")
    print(f"基础URL: {model_config.base_url}")
    print(f"WDA URL: {args.wda_url}")
    print(f"最大步数: {agent_config.max_steps}")
    print(f"语言: {agent_config.lang}")
    if agent_config.device_id:
        print(f"设备ID: {agent_config.device_id}")
    print("=" * 70 + "\n")

    # 初始化测试用例执行器
    runner = TestCaseRunner(testcase_dir=args.testcase_dir)

    # 获取要执行的测试用例列表
    if args.testcase:
        # 执行指定的测试用例
        testcases = [args.testcase]
    else:
        # 执行所有测试用例
        testcases = runner.list_testcases()

    if not testcases:
        print(f"❌ 在目录 {args.testcase_dir} 中未找到测试用例文件")
        sys.exit(1)

    print(f"📋 找到 {len(testcases)} 个测试用例\n")

    # 执行测试用例
    results = []
    for i, testcase_file in enumerate(testcases, 1):
        print("\n" + "=" * 70)
        print(f"📝 执行测试用例 {i}/{len(testcases)}: {testcase_file}")
        print("=" * 70)

        try:
            # 加载测试用例信息（用于显示）
            testcase = runner.load_testcase(testcase_file)

            # 显示测试用例信息
            meta = testcase.get("meta", {})
            print(f"\n测试用例ID: {meta.get('id', 'N/A')}")
            print(f"测试用例名称: {meta.get('name', 'N/A')}")
            print(f"描述: {meta.get('description', 'N/A')}")

            # 获取YAML内容作为任务输入
            task = runner.convert_to_task(testcase_file)
            print(f"\nYAML测试用例内容:\n{task}\n")

            # 重置Agent状态（开始新的对话）
            agent.reset()

            # 执行任务
            print("🚀 开始执行任务...\n")
            result = agent.run(task)

            # 记录结果
            results.append(
                {
                    "file": testcase_file,
                    "success": True,
                    "result": result,
                }
            )

            print(f"\n✅ 测试用例 {testcase_file} 执行完成")
            print(f"结果: {result}")

        except Exception as e:
            print(f"\n❌ 测试用例 {testcase_file} 执行失败: {e}")
            import traceback

            if not args.quiet:
                traceback.print_exc()

            results.append(
                {
                    "file": testcase_file,
                    "success": False,
                    "error": str(e),
                }
            )

    # 打印总结
    print("\n" + "=" * 70)
    print("📊 测试执行总结")
    print("=" * 70)
    success_count = sum(1 for r in results if r["success"])
    fail_count = len(results) - success_count

    print(f"总测试用例数: {len(results)}")
    print(f"✅ 成功: {success_count}")
    print(f"❌ 失败: {fail_count}")

    if fail_count > 0:
        print("\n失败的测试用例:")
        for r in results:
            if not r["success"]:
                print(f"  - {r['file']}: {r.get('error', 'Unknown error')}")

    print("=" * 70)

    # 如果有失败的测试用例，退出码为1
    sys.exit(0 if fail_count == 0 else 1)


if __name__ == "__main__":
    main()
