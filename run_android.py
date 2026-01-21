#!/usr/bin/env python3
"""
Android UI自动化测试入口脚本

用法:
    python run_android.py [OPTIONS]

该脚本会自动读取testcase目录下的所有YAML测试用例文件，并逐一执行。
每个测试用例都会启动一个新的对话（任务）。

环境变量:
    PHONE_AGENT_BASE_URL: 模型API基础URL (默认: https://open.bigmodel.cn/api/paas/v4)
    PHONE_AGENT_MODEL: 模型名称 (默认: autoglm-phone)
    PHONE_AGENT_API_KEY: API密钥 (默认: b4aec4c5521d40c49ea39b5d1defd579.Qqlh8joyrE2awzbe)
    PHONE_AGENT_MAX_STEPS: 每个任务的最大步数 (默认: 100)
    PHONE_AGENT_DEVICE_ID: ADB设备ID
"""

import argparse
import os
import sys
from pathlib import Path

from phone_agent import PhoneAgent
from phone_agent.agent import AgentConfig
from phone_agent.device_factory import DeviceType, set_device_type
from phone_agent.model import ModelConfig
from phone_agent.testcase_runner import TestCaseRunner

# 导入main.py中的检查函数
from main import check_model_api, check_system_requirements


def parse_args() -> argparse.Namespace:
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="Android UI自动化测试 - 批量执行YAML测试用例",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    # 使用默认设置执行所有测试用例
    python run_android.py

    # 指定模型端点
    python run_android.py --base-url https://open.bigmodel.cn/api/paas/v4

    # 执行指定的测试用例文件
    python run_android.py --testcase test_01_enter_myhome.yaml

    # 指定设备ID
    python run_android.py --device-id emulator-5554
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
        "--apikey",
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

    # 设备选项
    parser.add_argument(
        "--device-id",
        "-d",
        type=str,
        default=os.getenv("PHONE_AGENT_DEVICE_ID"),
        help="ADB设备ID",
    )

    parser.add_argument(
        "--device-type",
        type=str,
        choices=["adb", "hdc"],
        default=os.getenv("PHONE_AGENT_DEVICE_TYPE", "adb"),
        help="设备类型: adb为Android, hdc为HarmonyOS (默认: adb)",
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

    # 设置设备类型
    device_type = DeviceType.ADB if args.device_type == "adb" else DeviceType.HDC
    set_device_type(device_type)

    # 启用HDC详细模式（如果使用HDC）
    if device_type == DeviceType.HDC:
        from phone_agent.hdc import set_hdc_verbose

        set_hdc_verbose(True)

    # 运行系统要求检查
    if not args.skip_checks:
        print("🔍 检查系统要求...")
        if not check_system_requirements(device_type):
            print("❌ 系统检查失败，请修复上述问题")
            sys.exit(1)

        # 检查模型API连接性
        print("\n🔍 检查模型API...")
        if not check_model_api(args.base_url, args.model, args.apikey):
            print("❌ 模型API检查失败，请修复上述问题")
            sys.exit(1)

    # 创建配置和Agent
    model_config = ModelConfig(
        base_url=args.base_url,
        model_name=args.model,
        api_key=args.apikey,
        lang=args.lang,
    )

    agent_config = AgentConfig(
        max_steps=args.max_steps,
        device_id=args.device_id,
        verbose=not args.quiet,
        lang=args.lang,
    )

    agent = PhoneAgent(
        model_config=model_config,
        agent_config=agent_config,
    )

    # 打印头部信息
    print("\n" + "=" * 70)
    print("Android UI自动化测试 - 批量执行测试用例")
    print("=" * 70)
    print(f"模型: {model_config.model_name}")
    print(f"基础URL: {model_config.base_url}")
    print(f"最大步数: {agent_config.max_steps}")
    print(f"语言: {agent_config.lang}")
    print(f"设备类型: {args.device_type.upper()}")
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
