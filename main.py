from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import ast
import operator as op

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExpressionRequest(BaseModel):
    expression: str

operators = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.USub: op.neg,
}

def safe_eval(expr):
    def eval_node(node):
        if isinstance(node, ast.Constant):  # Python 3.8+
            return node.value

        elif isinstance(node, ast.BinOp):
            return operators[type(node.op)](
                eval_node(node.left),
                eval_node(node.right)
            )

        elif isinstance(node, ast.UnaryOp):
            return operators[type(node.op)](
                eval_node(node.operand)
            )

        else:
            raise ValueError("Invalid expression")

    tree = ast.parse(expr, mode="eval")
    return eval_node(tree.body)

@app.post("/calculate")
def calculate(data: ExpressionRequest):
    try:
        expression = data.expression.replace(" ", "")
        result = safe_eval(expression)
        return {"result": result}
    except ZeroDivisionError:
        return {"error": "Division by zero"}
    except Exception:
        return {"error": "Invalid expression"}