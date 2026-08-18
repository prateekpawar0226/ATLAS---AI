import pytest
from app.tools.base import ToolExecutionContext, ToolValidationError
from app.tools.builtin.calculator import CalculatorTool


@pytest.fixture
def calculator_tool():
    return CalculatorTool()


@pytest.fixture
def dummy_context():
    return ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")


def test_calculator_basic_arithmetic(calculator_tool, dummy_context):
    """Verify standard arithmetic operations evaluate accurately."""
    assert calculator_tool.execute({"expression": "125000 * 0.18"}, dummy_context)["result"] == 22500
    assert calculator_tool.execute({"expression": "100 + 250"}, dummy_context)["result"] == 350
    assert calculator_tool.execute({"expression": "1000 - 350"}, dummy_context)["result"] == 650
    assert calculator_tool.execute({"expression": "100 / 4"}, dummy_context)["result"] == 25
    assert calculator_tool.execute({"expression": "10 % 3"}, dummy_context)["result"] == 1
    assert calculator_tool.execute({"expression": "2 ** 8"}, dummy_context)["result"] == 256


def test_calculator_operator_precedence_and_parentheses(calculator_tool, dummy_context):
    """Verify operator precedence and nested parentheses handling."""
    assert calculator_tool.execute({"expression": "2 + 3 * 4"}, dummy_context)["result"] == 14
    assert calculator_tool.execute({"expression": "(2 + 3) * 4"}, dummy_context)["result"] == 20
    assert calculator_tool.execute({"expression": "((10 + 5) * 3) / 5"}, dummy_context)["result"] == 9
    assert calculator_tool.execute({"expression": "100 - (20 + 30) * 2"}, dummy_context)["result"] == 0


def test_calculator_decimals_and_unary(calculator_tool, dummy_context):
    """Verify floating point numbers and unary signs."""
    res = calculator_tool.execute({"expression": "10.5 * 2.0"}, dummy_context)["result"]
    assert res == 21
    assert calculator_tool.execute({"expression": "-50 + 100"}, dummy_context)["result"] == 50
    assert calculator_tool.execute({"expression": "+25 * -4"}, dummy_context)["result"] == -100


def test_calculator_division_by_zero_rejection(calculator_tool, dummy_context):
    """Verify division and modulo by zero are strictly rejected."""
    with pytest.raises(ToolValidationError) as exc:
        calculator_tool.execute({"expression": "100 / 0"}, dummy_context)
    assert "zero" in str(exc.value).lower()

    with pytest.raises(ToolValidationError) as exc:
        calculator_tool.execute({"expression": "50 % 0"}, dummy_context)
    assert "zero" in str(exc.value).lower()


def test_calculator_exponent_explosion_rejection(calculator_tool, dummy_context):
    """Verify excessive exponents that could cause DoS are blocked."""
    with pytest.raises(ToolValidationError) as exc:
        calculator_tool.execute({"expression": "2 ** 10000"}, dummy_context)
    assert "exponent" in str(exc.value).lower() or "safe" in str(exc.value).lower()


def test_calculator_malformed_syntax_rejection(calculator_tool, dummy_context):
    """Verify malformed mathematical syntax is rejected."""
    malformed = ["", "   ", "100 +", "(50 *", "++--", "10 / / 2", None, 123]
    for expr in malformed:
        with pytest.raises(ToolValidationError):
            calculator_tool.execute({"expression": expr}, dummy_context)


def test_calculator_code_injection_prevention(calculator_tool, dummy_context):
    """Verify arbitrary Python code, function calls, imports, and variables are blocked without executing."""
    malicious_payloads = [
        "__import__('os').system('ls')",
        "eval('2 + 2')",
        "exec('x = 10')",
        "open('/etc/passwd')",
        "[x for x in range(10)]",
        "lambda x: x + 1",
        "print('malicious')",
        "import os",
        "sys.exit(0)",
        "getattr(object, '__subclasses__')()",
        "math.sqrt(16)",
        "x + 5",
    ]

    for payload in malicious_payloads:
        with pytest.raises(ToolValidationError) as exc:
            calculator_tool.execute({"expression": payload}, dummy_context)
        assert "unsupported" in str(exc.value).lower() or "invalid" in str(exc.value).lower()
