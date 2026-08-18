from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.conversation import ConversationResponse
from app.schemas.message import MessageCreate, MessageResponse, SendMessageResponse
from app.services.conversation_service import ConversationService
from app.gateway.gateway import AIGateway, get_ai_gateway
from app.gateway.base import AIGatewayError, AIProviderTimeoutError, AIProviderUnavailableError

router = APIRouter()


@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Conversation",
    description="Retrieves metadata for a specific conversation session.",
)
def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
):
    conversation = ConversationService.get_conversation(db=db, conversation_id=conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation with id '{conversation_id}' not found.",
        )
    return conversation


@router.get(
    "/{conversation_id}/messages",
    response_model=List[MessageResponse],
    status_code=status.HTTP_200_OK,
    summary="Get Conversation Messages",
    description="Retrieves the chronological message history for a conversation.",
)
def get_conversation_messages(
    conversation_id: str,
    db: Session = Depends(get_db),
):
    conversation = ConversationService.get_conversation(db=db, conversation_id=conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation with id '{conversation_id}' not found.",
        )
    return ConversationService.get_messages(db=db, conversation_id=conversation_id)


@router.post(
    "/{conversation_id}/messages",
    response_model=SendMessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Send Message to AI Employee",
    description="Persists user message, performs scoped RAG knowledge retrieval, dispatches grounded prompt frame to AI Gateway, persists assistant response, and returns messages with sources.",
)
def send_message(
    conversation_id: str,
    message_in: MessageCreate,
    db: Session = Depends(get_db),
    ai_gateway: AIGateway = Depends(get_ai_gateway),
):
    conversation = ConversationService.get_conversation(db=db, conversation_id=conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation with id '{conversation_id}' not found.",
        )

    try:
        user_msg, assistant_msg, sources, tool_executions = ConversationService.send_message(
            db=db,
            conversation_id=conversation_id,
            content=message_in.content,
            ai_gateway=ai_gateway,
        )
        return {
            "user_message": user_msg,
            "assistant_message": assistant_msg,
            "sources": sources,
            "tool_executions": tool_executions,
        }
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(val_err),
        ) from val_err
    except AIProviderTimeoutError as timeout_err:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=timeout_err.message,
        ) from timeout_err
    except AIProviderUnavailableError as unavail_err:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=unavail_err.message,
        ) from unavail_err
    except AIGatewayError as gateway_err:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=gateway_err.message,
        ) from gateway_err
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred processing your message.",
        ) from exc
