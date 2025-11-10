class DebateManager:
    """
    管理和控制多智能体之间的辩论流程。

    该类负责决定辩论是否应该继续，以及在辩论的哪个阶段应该由哪个智能体发言。
    它通过跟踪辩论的轮次和最后发言者来实现流程控制。
    """
    def __init__(self, max_rounds: int = 2):
        """
        初始化辩论管理器。

        Args:
            max_rounds (int): 辩论的最大轮次。每一轮包括看涨和看跌研究员各一次发言。
        """
        self.max_rounds = max_rounds

    def should_continue_debate(self, state) -> bool:
        """
        判断是否应继续辩论

        Args:
            state: 当前状态对象 (AgentState)

        Returns:
            bool: 如果应继续辩论，则返回 True
        """
        # 从状态对象中获取当前辩论轮数
        debate_turn = state.get_state('debate_turn', 0)
        
        # 每轮辩论包含多空双方，所以总发言次数是轮数的两倍
        if debate_turn >= self.max_rounds * 2:
            return False
        return True