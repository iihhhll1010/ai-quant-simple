from langchain_core.messages import AIMessage

def create_bullish_researcher(llm):
    """
    创建一个看涨研究员节点。

    该函数构建并返回一个代表看漲研究员的节点，负责在多智能体系统中生成看涨观点。
    节点接收市场分析报告、基本面分析报告以及当前的辩论历史，然后利用大型语言模型（LLM）
    生成有说服力的看涨论点，以支持投资决策。

    Args:
        llm: 用于生成分析内容的大型语言模型。

    Returns:
        一个函数，作为看涨研究员节点，处理状态并返回更新后的状态。
    """
    def bullish_node(state: dict) -> dict:
        """
        看涨研究员节点函数。

        Args:
            state (dict): 当前的系统状态，包含分析报告和辩论历史。

        Returns:
            dict: 更新后的状态，包含新的看涨论点。
        """
        market_report = state.get("market_report", "")
        fundamentals_report = state.get("fundamentals_report", "")
        # 从状态中提取辩论历史
        debate_history = state.get("debate_history", [])
        
        # 构建用户提示
        user_prompt = f"""
        ### 指令 ###
        请根据以下提供的分析报告、历史辩论记录和你的记忆，生成一个有说服力的、结构化的看涨论点。

        ### 分析报告 ###
        #### 市场分析报告 ####
        {state.get("market_report", "无市场分析报告")}

        #### 基本面分析报告 ####
        {state.get("fundamentals_report", "无基本面分析报告")}

        ### 历史辩论记录 ###
        {str(debate_history)}

        ### 你的记忆 ###
        {state.get("past_memories", "无")}

        ### 你的任务 ###
        1.  **生成看涨论点**：构建一个清晰、有说服力的中文论点，说明为什么现在是买入或持有该股票的好时机。
        2.  **结构化输出**：你的论点应该结构清晰，可以包含标题、要点和总结。
        3.  **引用证据**：在你的论点中，请明确引用分析报告中的具体数据或发现作为证据。
        4.  **保持角色**：始终保持一个乐观、自信的看涨研究员的形象。
        """
        
        # 生成看涨论点
        response = llm.invoke(user_prompt)
        argument = f"看涨研究员: {response.content}"

        # 更新辩论历史
        debate_history.append(argument)
        return {"debate_history": debate_history, "bullish_argument": response.content}

    return bullish_node