import json
import time
from typing import Any, Dict, Optional
from app.core.config import settings
from app.core.logging import logger
from app.models.tool_execution import ToolExecution
from app.tools.base import (
    BaseTool,
    ToolError,
    ToolExecutionContext,
    ToolExecutionResult,
    ToolPermission,
    ToolPermissionError,
    ToolValidationError,
    ToolTimeoutError,
)
from app.tools.registry import ToolRegistry, tool_registry


class ToolExecutor:
    """Safely validates, executes, times, limits, and audits tool invocations."""

    def __init__(self, registry: Optional[ToolRegistry] = None):
        self.registry = registry or tool_registry

    def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        context: ToolExecutionContext,
        call_id: Optional[str] = None,
    ) -> ToolExecutionResult:
        """Executes a single tool call with safety bounds, error sanitization, and DB audit logging."""
        start_time = time.perf_counter()
        status = "success"
        output: Dict[str, Any] = {}
        error_message: Optional[str] = None

        tool: Optional[BaseTool] = self.registry.get_tool(tool_name)

        try:
            # 1. Validation of tool registration
            if not tool:
                raise ToolValidationError(f"Unknown tool '{tool_name}'. Tool is not registered.")

            if not tool.definition.enabled:
                raise ToolValidationError(f"Tool '{tool_name}' is currently disabled.")

            # 2. Input size check
            arg_str = json.dumps(arguments)
            if len(arg_str) > settings.MAX_TOOL_INPUT_LENGTH:
                raise ToolValidationError(
                    f"Tool arguments size ({len(arg_str)} chars) exceeds maximum allowed length of {settings.MAX_TOOL_INPUT_LENGTH} chars."
                )

            # 3. Permission verification (extensible for future role-based policies)
            if tool.definition.permission not in (ToolPermission.READ_ONLY, ToolPermission.COMPUTATION, ToolPermission.ACTION):
                raise ToolPermissionError(f"Permission '{tool.definition.permission}' is not permitted in current execution context.")

            # 4. Safe execution
            output = tool.execute(arguments=arguments, context=context)

            # 5. Output size bounds check
            out_str = json.dumps(output)
            if len(out_str) > settings.MAX_TOOL_OUTPUT_LENGTH:
                output = {
                    "truncated": True,
                    "summary": f"Tool output was truncated because it exceeded {settings.MAX_TOOL_OUTPUT_LENGTH} characters.",
                    "data": out_str[: settings.MAX_TOOL_OUTPUT_LENGTH],
                }

        except ToolValidationError as e:
            status = "error"
            error_message = str(e)
            output = {"error": error_message}
            logger.warning("Tool validation error for '%s': %s", tool_name, error_message)

        except ToolPermissionError as e:
            status = "permission_denied"
            error_message = str(e)
            output = {"error": error_message}
            logger.warning("Tool permission denied for '%s': %s", tool_name, error_message)

        except Exception as e:
            status = "error"
            error_message = f"Tool execution failed: {type(e).__name__} - {str(e)}"
            output = {"error": f"Tool execution encountered an error ({type(e).__name__})."}
            logger.error("Unexpected tool execution failure on '%s': %s", tool_name, str(e), exc_info=True)

        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

        # 6. Audit Logging to Database
        if context.db_session:
            try:
                audit_record = ToolExecution(
                    employee_id=context.employee_id,
                    conversation_id=context.conversation_id,
                    tool_name=tool_name,
                    status=status,
                    input_metadata=self._sanitize_payload(arguments),
                    output_metadata=self._sanitize_payload(output),
                    error_message=error_message,
                    duration_ms=duration_ms,
                )
                context.db_session.add(audit_record)
                context.db_session.commit()
            except Exception as audit_err:
                logger.error("Failed to persist tool execution audit log: %s", str(audit_err))
                if context.db_session:
                    context.db_session.rollback()

        return ToolExecutionResult(
            tool_name=tool_name,
            call_id=call_id,
            status=status,
            output=output,
            error=error_message,
            duration_ms=duration_ms,
        )

    def _sanitize_payload(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Strips potential secrets and keys from payload dictionaries before audit logging."""
        sanitized = {}
        for k, v in payload.items():
            key_lower = k.lower()
            if any(secret_term in key_lower for secret_term in ("api_key", "password", "secret", "token", "auth")):
                sanitized[k] = "[REDACTED]"
            elif isinstance(v, dict):
                sanitized[k] = self._sanitize_payload(v)
            else:
                sanitized[k] = v
        return sanitized


tool_executor = ToolExecutor()
