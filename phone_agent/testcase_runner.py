"""测试用例执行器 - 解析YAML测试用例并执行"""

import os
import time
from pathlib import Path
from typing import Any

import yaml


class TestCaseRunner:
    """测试用例执行器，负责解析YAML文件并返回YAML内容作为任务输入"""

    def __init__(self, testcase_dir: str = "testcase"):
        """
        初始化测试用例执行器

        Args:
            testcase_dir: 测试用例目录路径
        """
        self.testcase_dir = Path(testcase_dir)

    def load_testcase(self, yaml_file: str) -> dict[str, Any]:
        """
        加载YAML测试用例文件

        Args:
            yaml_file: YAML文件路径

        Returns:
            解析后的测试用例字典
        """
        yaml_path = self.testcase_dir / yaml_file
        if not yaml_path.exists():
            raise FileNotFoundError(f"测试用例文件不存在: {yaml_path}")

        with open(yaml_path, "r", encoding="utf-8") as f:
            testcase = yaml.safe_load(f)

        return testcase

    def load_testcase_yaml_content(self, yaml_file: str) -> str:
        """
        加载YAML测试用例文件的原始内容

        Args:
            yaml_file: YAML文件路径

        Returns:
            YAML文件的原始内容字符串
        """
        yaml_path = self.testcase_dir / yaml_file
        if not yaml_path.exists():
            raise FileNotFoundError(f"测试用例文件不存在: {yaml_path}")

        with open(yaml_path, "r", encoding="utf-8") as f:
            content = f.read()

        return content

    def list_testcases(self) -> list[str]:
        """
        列出所有测试用例文件

        Returns:
            测试用例文件名列表
        """
        if not self.testcase_dir.exists():
            return []

        yaml_files = sorted(self.testcase_dir.glob("*.yaml"))
        return [f.name for f in yaml_files]

    def convert_to_task(self, yaml_file: str) -> str:
        """
        将YAML测试用例文件内容作为任务输入

        Args:
            yaml_file: YAML文件名

        Returns:
            YAML文件内容字符串
        """
        return self.load_testcase_yaml_content(yaml_file)

    def execute_step_wait(self, wait_config: dict[str, Any]) -> None:
        """
        执行步骤中的等待操作

        Args:
            wait_config: 等待配置
        """
        seconds = wait_config.get("seconds", 0)
        if seconds > 0:
            time.sleep(seconds)
