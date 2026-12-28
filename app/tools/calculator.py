import ast
import operator



OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def evaluate_node(node):
    """
    通过ast递归计算结果
    """

    if isinstance(node,ast.Expression):
        return evaluate_node(node.body)

    
    # 得到数字
    if isinstance(node,ast.Constant):
        if type(node.value) not in (int,float):
            raise ValueError("只允许数字")

        return node.value

    # 得到符号
    if isinstance(node,ast.BinOp):
        operator_func = OPERATORS.get(type(node.op))

        if operator_func is None:
            raise ValueError("不支持的运算符")

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 50:
            raise ValueError("指数过大")

        result = operator_func(left, right)

        if isinstance(result, (int, float)):
            if abs(result) > 1e100:
                raise ValueError("计算结果过大")

        return result


    # 处理一元运算
    if isinstance(node, ast.UnaryOp):
        operator_func = OPERATORS.get(type(node.op))

        if operator_func is None:
            raise ValueError("不支持的运算符")

        return operator_func(evaluate_node(node.operand))

    raise ValueError("表达式包含不允许的语法")


def calculate_or_raise(expression: str) -> str:
    '''为统一工具执行器提供异常'''

    if len(expression) > 200:
        raise ValueError("表达式过长")

    tree = ast.parse(
        expression,
        mode="eval",
    )

    result = evaluate_node(tree)

    return str(result)


def calculator(expression: str) -> str:
    '''AI调用的函数'''
    
    try:

        return calculate_or_raise(expression)

    except (
        SyntaxError, 
        ZeroDivisionError, 
        OverflowError, 
        ValueError
    ) as exc:
        return f"计算失败：{exc}"
