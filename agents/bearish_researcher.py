from langchain_core.messages import AIMessage

def create_bearish_researcher(llm):
    """
    创建一个看跌研究员节点。

    该函数构建并返回一个代表看跌研究员的节点，负责在多智能体系统中生成看跌观点。
    节点接收市场分析报告、基本面分析报告以及当前的辩论历史，然后利用大型语言模型（LLM）
    生成有说服力的看跌论点，以挑战看涨观点并识别潜在风险。

    Args:
        llm: 用于生成分析内容的大型语言模型。

    Returns:
        一个函数，作为看跌研究员节点，处理状态并返回更新后的状态。
    """
    def bearish_node(state: dict) -> dict:
        """
        看跌研究员节点函数。

        Args:
            state (dict): 当前的系统状态，包含分析报告和辩论历史。

        Returns:
            dict: 更新后的状态，包含新的看跌论点。
        """
        # 从状态中提取辩论历史
        debate_history = state.get("debate_history", [])
        
        # 构建用户提示
        user_prompt = f"""
        ### 指令 ###
        请根据以下提供的分析报告、历史辩论记录和你的记忆，生成一个有说服力的、结构化的看跌论点。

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
        1.  **生成看跌论点**：构建一个清晰、有说服力的中文论点，说明为什么现在是卖出或做空该股票的好时机。
        2.  **结构化输出**：你的论点应该结构清晰，可以包含标题、要点和总结。
        3.  **引用证据**：在你的论点中，请明确引用分析报告中的具体数据或发现作为证据。
        4.  **保持角色**：始终保持一个谨慎、批判性的看跌研究员的形象。
        """
        
        # 生成看跌论点
        response = llm.invoke(user_prompt)
        argument = f"看跌研究员: {response.content}"

        # 更新辩论历史
        debate_history.append(argument)
        return {"debate_history": debate_history, "bearish_argument": response.content}

    return bearish_node