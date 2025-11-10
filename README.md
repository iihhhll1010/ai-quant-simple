# AI Quant Simple

一个基于AI的量化交易分析工具，助您洞察市场先机。

## 功能

- **多智能体分析**: 利用多个AI智能体从不同角度（如基本面、技术分析、市场情绪）对股票进行综合分析。
- **数据驱动**: 使用 `AKShare` 获取实时和历史股票数据。
- **AI驱动的洞察**: 集成 `DeepSeek` LLM，从原始数据中提取有价值的见解。
- **双重界面**:
    - **Web界面**: 通过 `Streamlit` 提供用户友好的图形界面，方便交互式分析。
    - **命令行界面 (CLI)**: 为喜欢命令行的用户提供强大的脚本和自动化功能。
- **可配置**: 通过 `.env` 文件轻松配置API密钥和其他参数。
- **模块化设计**: 清晰的项目结构，易于扩展和维护。

## 安装

1.  **克隆仓库**:
    ```bash
    git clone [https://github.com/your-username/ai-quant-simple.git](https://github.com/iihhhll1010/ai-quant-simple.git)
    ```

2.  **创建并激活虚拟环境**:
    ```bash
    python -m venv env
    env\Scripts\activate
    ```

3.  **安装依赖**:
    ```bash
    pip install -r requirements.txt
    ```

## 用法

### Web界面

通过 `Streamlit` 启动Web应用，享受交互式分析体验。

1.  **启动应用**:
    ```bash
    streamlit run app.py
    ```

2.  **使用方法**:
    - 在侧边栏输入股票代码。
    - 选择分析天数和结束日期。
    - 点击“开始分析”按钮，AI将开始工作。
    - 分析完成后，报告将显示在主页面，并可下载。

### 命令行界面 (CLI)

对于偏爱命令行的用户，`main.py` 提供了直接的分析功能。

1.  **运行分析**:
    ```bash
    python main.py
    ```

2.  **使用方法**:
    - 程序将提示您输入股票代码。
    - 输入代码后，系统将执行分析，并将报告打印到控制台。
    - 报告同时会保存为Markdown文件。

## 配置

项目通过根目录下的 `.env` 文件进行配置。

1.  **创建 `.env` 文件**:
    在项目根目录创建一个名为 `.env` 的文件。

2.  **添加配置**:
    ```env
    # DeepSeek API配置
    DEEPSEEK_API_KEY="your_deepseek_api_key"
    DEEPSEEK_BASE_URL=https://api.deepseek.com
    
    # 日志配置
    LOG_LEVEL=INFO
    LOG_FILE=logs/app.log
    
    # 数据配置
    DATA_CACHE_ENABLED=true
    DATA_CACHE_EXPIRE=3600
    ```
    **重要**: `DEEPSEEK_API_KEY` 是必需的。

## 项目结构
```
ai-quant-simple/
├── .env                # 环境变量
├── agents/             # AI智能体
├── app.py              # Streamlit Web应用
├── config/             # 配置管理
├── data/               # 数据提供程序
├── llm/                # 大语言模型适配器
├── logs/               # 日志文件
├── main.py             # 命令行应用
└── requirements.txt    # Python依赖
```
