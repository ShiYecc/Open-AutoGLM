# UI自动化测试使用说明

本项目已改造为UI自动化测试框架，支持通过YAML测试用例文件批量执行自动化测试。

## 功能特性

- ✅ 支持Android和iOS平台
- ✅ 通过YAML文件定义测试用例
- ✅ **直接将YAML内容作为输入传递给AI模型**（不进行自然语言转换）
- ✅ 自动批量执行测试用例
- ✅ 每个测试用例独立执行（新的对话/任务）
- ✅ 无需手动输入，完全自动化

## 安装依赖

首先确保安装了PyYAML依赖：

```bash
pip install PyYAML>=6.0
```

或者安装所有依赖：

```bash
pip install -r requirements.txt
```

## 测试用例格式

测试用例文件位于 `testcase/` 目录下，使用YAML格式。每个YAML文件代表一个测试用例。

### YAML文件结构

```yaml
meta:
  id: 01
  name: enter_Myhome
  description: >
    已登录状态下，启动 App，
    进入我的页面

config:
  platform: android | ios
  app: 希望学
  precondition:
    logged_in: true

steps:
  - step_id: 1
    action: launch_app
    params:
      app: 希望学
    wait:
      seconds: 4

  - step_id: 2
    action: find
    params:
      value:
        - 我的
    wait:
      seconds: 2

  - step_id: 3
    action: click
    params:
      value:
        - 我的
    wait:
      seconds: 2

assert:
  type: exist
  params:
    value:
      - 金币
      - 卡牌
      - 排行
      - IDOL 装扮
```

### 支持的Action类型

- `launch_app`: 启动应用
- `click`: 点击元素
- `find`: 查找元素
- `type`: 输入文本
- `swipe`: 滑动
- `scroll`: 滚动
- `wait`: 等待
- `back`: 返回
- `home`: 返回主页

## 使用方法

### Android平台

执行所有测试用例：

```bash
python run_android.py
```

执行指定的测试用例：

```bash
python run_android.py --testcase test_01_enter_myhome.yaml
```

指定设备ID：

```bash
python run_android.py --device-id emulator-5554
```

指定模型端点：

```bash
python run_android.py --base-url http://localhost:8000/v1 --model autoglm-phone-9b
```

### iOS平台

执行所有测试用例：

```bash
python run_ios.py
```

执行指定的测试用例：

```bash
python run_ios.py --testcase test_01_enter_myhome.yaml
```

使用WiFi连接（指定WDA URL）：

```bash
python run_ios.py --wda-url http://192.168.1.100:8100
```

指定设备UDID：

```bash
python run_ios.py --device-id <UDID>
```

## 命令行参数

### run_android.py 和 run_ios.py 通用参数

- `--base-url`: 模型API基础URL（默认: http://localhost:8000/v1）
- `--model`: 模型名称（默认: autoglm-phone-9b）
- `--apikey` / `--api-key`: API密钥（默认: EMPTY）
- `--max-steps`: 每个任务的最大步数（默认: 100）
- `--testcase` / `-t`: 指定要执行的测试用例文件（不指定则执行所有）
- `--testcase-dir`: 测试用例目录路径（默认: testcase）
- `--quiet` / `-q`: 减少输出信息
- `--lang`: 系统提示语言（cn或en，默认: cn）
- `--skip-checks`: 跳过系统检查和模型API检查

### run_android.py 特有参数

- `--device-id` / `-d`: ADB设备ID
- `--device-type`: 设备类型（adb或hdc，默认: adb）

### run_ios.py 特有参数

- `--device-id` / `-d`: iOS设备UDID
- `--wda-url`: WebDriverAgent URL（默认: http://localhost:8100）

## 环境变量

可以通过环境变量设置默认值：

```bash
export PHONE_AGENT_BASE_URL="http://localhost:8000/v1"
export PHONE_AGENT_MODEL="autoglm-phone-9b"
export PHONE_AGENT_API_KEY="your-api-key"
export PHONE_AGENT_MAX_STEPS="100"
export PHONE_AGENT_DEVICE_ID="device-id"
export PHONE_AGENT_LANG="cn"
```

对于iOS：

```bash
export PHONE_AGENT_WDA_URL="http://localhost:8100"
```

## 执行流程

1. **系统检查**: 检查设备连接、工具安装等（可通过 `--skip-checks` 跳过）
2. **模型API检查**: 检查模型API是否可访问（可通过 `--skip-checks` 跳过）
3. **加载测试用例**: 从 `testcase/` 目录加载YAML文件
4. **逐一执行**: 对每个测试用例：
   - 加载YAML文件
   - **直接将YAML内容作为任务输入传递给AI模型**（不进行自然语言转换）
   - 重置Agent状态（开始新的对话）
   - 执行任务
   - 记录结果
5. **输出总结**: 显示执行结果统计

**重要说明**: YAML测试用例文件的内容会直接作为输入传递给AI模型，AI模型需要能够理解YAML格式的测试用例并执行相应的操作。

## 输出示例

```
======================================================================
Android UI自动化测试 - 批量执行测试用例
======================================================================
模型: autoglm-phone-9b
基础URL: http://localhost:8000/v1
最大步数: 100
语言: cn
设备类型: ADB
======================================================================

📋 找到 2 个测试用例

======================================================================
📝 执行测试用例 1/2: test_01_enter_myhome.yaml
======================================================================

测试用例ID: 01
测试用例名称: enter_Myhome
描述: 已登录状态下，启动 App，进入我的页面

YAML测试用例内容:
meta:
  id: 01
  name: enter_Myhome
  description: >
    已登录状态下，启动 App，
    进入我的页面

config:
  platform: android | ios
  app: 希望学
  precondition:
    logged_in: true

steps:
  - step_id: 1
    action: launch_app
    params:
      app: 希望学
    wait:
      seconds: 4
  ...

🚀 开始执行任务...

...

✅ 测试用例 test_01_enter_myhome.yaml 执行完成
结果: Task completed

======================================================================
📊 测试执行总结
======================================================================
总测试用例数: 2
✅ 成功: 2
❌ 失败: 0
======================================================================
```

## 注意事项

1. **每个测试用例都是独立的**: 每次执行测试用例时，Agent会重置状态，开始新的对话
2. **测试用例顺序**: 测试用例按文件名排序执行
3. **错误处理**: 如果某个测试用例执行失败，会继续执行下一个
4. **退出码**: 如果有测试用例失败，脚本会以退出码1退出

## 与原有脚本的区别

- **main.py** 和 **ios.py**: 保留原有功能，支持交互式模式和单任务执行
- **run_android.py** 和 **run_ios.py**: 新增的UI自动化测试入口，专门用于批量执行YAML测试用例

## 故障排查

如果遇到问题：

1. 确保设备已连接并可用
2. 检查模型API是否可访问
3. 验证YAML文件格式是否正确
4. 查看详细错误信息（不使用 `--quiet` 参数）
