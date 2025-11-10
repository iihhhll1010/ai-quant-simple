import streamlit as st
import sys
import os
from datetime import datetime, timedelta

# 将项目根目录添加到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import AIQuantSystem, validate_stock_code

def main():
    """
    主函数，用于运行Streamlit应用
    """
    st.set_page_config(page_title="AI量化交易分析", layout="wide")

    st.title("🤖 AI量化交易分析平台")
    st.caption("一个基于AI的量化交易分析工具，助您洞察市场先机")

    # 初始化系统
    if 'system' not in st.session_state:
        with st.spinner("🚀 系统初始化中，请稍候..."):
            try:
                st.session_state.system = AIQuantSystem()
                st.success("✅ 系统初始化完成！")
            except Exception as e:
                st.error(f"❌ 系统初始化失败: {e}")
                st.stop()

    system = st.session_state.system

    # 侧边栏输入
    with st.sidebar:
        st.header("📊 分析参数")
        stock_code = st.text_input("请输入股票代码 (例如: 000001)", "000001")
        
        days = st.slider("选择分析天数", 30, 365, 90)
        
        end_date = st.date_input("结束日期", datetime.now())
        end_date_str = end_date.strftime('%Y-%m-%d')

        if st.button("📈 开始分析"):
            if not validate_stock_code(stock_code):
                st.warning("❌ 无效的股票代码格式，请输入正确的代码。")
            else:
                try:
                    with st.spinner(f"🧠 正在分析 {stock_code}，请稍候..."):
                        result = system.analyze_stock(stock_code, days, end_date_str)
                        report = system.generate_report(result)
                        st.session_state.report = report
                        st.session_state.stock_code = stock_code
                except Exception as e:
                    st.error(f"❌ 分析失败: {e}")

    # 主页面显示
    if 'report' in st.session_state:
        st.header(f"📈 {st.session_state.stock_code} 分析报告")
        st.markdown(st.session_state.report)

        # 下载报告
        st.download_button(
            label="📄 下载报告",
            data=st.session_state.report,
            file_name=f"analysis_report_{st.session_state.stock_code}_{datetime.now().strftime('%Y%m%d')}.md",
            mime="text/markdown",
        )

if __name__ == "__main__":
    main()