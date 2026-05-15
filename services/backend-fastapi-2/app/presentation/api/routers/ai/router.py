from __future__ import annotations

import logging
import re

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.features.complaints import ComplaintService
from app.application.features.map_objects import MapObjectService
from app.auth.security import decode_access_token
from app.core import settings
from app.presentation.api.contracts.ai.schemas import ChatRequest, ChatResponse
from app.presentation.api.dependencies.complaints import get_complaint_service
from app.presentation.api.dependencies.map_objects import get_map_object_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["ai"])
_bearer = HTTPBearer(auto_error=False)

_SYSTEM_PROMPT = (
    "Ты краткий вежливый помощник по сайту «Волонтёрская платформа»: карта объектов, задачи, "
    "жалобы, профиль, роли пользователей. Отвечай по-русски, без выдуманных фактов о данных "
    "пользователя. Если вопрос не про сайт — вежливо скажи, что помогаешь только по платформе."
)

_DRAFT_HEADER = "Черновик обращения:"
_SELECT_HEADER = "Черновик обращения (требуется выбор объекта):"
_CONFIRM_HINT = "Напишите: подтверждаю создание обращения"
_RE_CREATE_COMPLAINT = re.compile(
    r"(созда(й|ть)|оформ(и|ить)|подай|добав(ь|ить)).{0,40}(обращени|жалоб)",
    re.IGNORECASE | re.DOTALL,
)
_RE_OBJECT_ID = re.compile(r"(object_id|объект[а-я ]*id)\D*(\d+)", re.IGNORECASE)
_RE_BARE_OBJECT = re.compile(r"\bобъект\D*(\d+)\b", re.IGNORECASE)
_RE_CONFIRM = re.compile(
    r"\b(подтверждаю|подтвердить|создавай|да[, ]*созда(вай|ть)|ок[, ]*созда(вай|ть))\b",
    re.IGNORECASE,
)
_RE_SELECT = re.compile(r"\b(выбрать|вариант)\D*(\d+)\b", re.IGNORECASE)


def _optional_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> int | None:
    if credentials is None:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        return int(payload.subject)
    except Exception:
        return None


def _last_user_message(messages: list[dict[str, str]]) -> str:
    for msg in reversed(messages):
        if msg.get("role") == "user":
            return msg.get("content", "").strip()
    return ""


def _last_assistant_message(messages: list[dict[str, str]]) -> str:
    for msg in reversed(messages):
        if msg.get("role") == "assistant":
            return msg.get("content", "").strip()
    return ""


def _parse_create_draft(message: str) -> tuple[int | None, str | None, bool, str | None]:
    if not _RE_CREATE_COMPLAINT.search(message):
        return None, None, False, None

    object_id: int | None = None
    match = _RE_OBJECT_ID.search(message) or _RE_BARE_OBJECT.search(message)
    if match:
        object_id = int(match.group(match.lastindex or 1))

    # Keep it robust: text after ":" or "-" is complaint body.
    text: str | None = None
    for separator in (":", "-", "—"):
        if separator in message:
            maybe_text = message.split(separator, 1)[1].strip()
            if maybe_text:
                text = maybe_text
                break

    is_anonymous = bool(re.search(r"\bаноним", message, re.IGNORECASE))
    object_query: str | None = None
    query_match = re.search(r"по объекту\s+([^:—-]+)", message, re.IGNORECASE)
    if query_match:
        object_query = query_match.group(1).strip().strip(",.")
    return object_id, text, is_anonymous, object_query


def _build_draft_message(object_id: int, text: str, is_anonymous: bool) -> str:
    anonymous_text = "да" if is_anonymous else "нет"
    return (
        f"{_DRAFT_HEADER}\n"
        f"object_id: {object_id}\n"
        f"text: {text}\n"
        f"is_anonymous: {anonymous_text}\n\n"
        f"{_CONFIRM_HINT}"
    )


def _parse_draft_from_assistant(message: str) -> tuple[int, str, bool] | None:
    if _DRAFT_HEADER not in message:
        return None

    object_match = re.search(r"object_id:\s*(\d+)", message, re.IGNORECASE)
    text_match = re.search(r"text:\s*(.+)", message, re.IGNORECASE)
    anon_match = re.search(r"is_anonymous:\s*(да|нет)", message, re.IGNORECASE)
    if not object_match or not text_match or not anon_match:
        return None

    object_id = int(object_match.group(1))
    text = text_match.group(1).strip()
    is_anonymous = anon_match.group(1).lower() == "да"
    if not text:
        return None
    return object_id, text, is_anonymous


def _parse_selection_block(message: str) -> tuple[list[int], str, bool] | None:
    if _SELECT_HEADER not in message:
        return None
    text_match = re.search(r"text:\s*(.+)", message, re.IGNORECASE)
    anon_match = re.search(r"is_anonymous:\s*(да|нет)", message, re.IGNORECASE)
    ids = [int(m.group(1)) for m in re.finditer(r"\[\s*(\d+)\s*\]", message)]
    if not text_match or not anon_match or not ids:
        return None
    return ids, text_match.group(1).strip(), anon_match.group(1).lower() == "да"


def _build_selection_message(
    *,
    text: str,
    is_anonymous: bool,
    candidates: list[tuple[int, str, str | None]],
) -> str:
    anonymous_text = "да" if is_anonymous else "нет"
    rows = []
    for idx, (obj_id, name, address) in enumerate(candidates, start=1):
        address_part = f" — {address}" if address else ""
        rows.append(f"{idx}) [{obj_id}] {name}{address_part}")
    return (
        f"{_SELECT_HEADER}\n"
        f"text: {text}\n"
        f"is_anonymous: {anonymous_text}\n"
        "Варианты объекта:\n"
        + "\n".join(rows)
        + "\n\nНапишите: выбрать <номер варианта>"
    )


def _normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def _extract_query_from_text(text: str) -> str:
    text = re.sub(r"\b(по|на|у|возле|рядом)\b", " ", text, flags=re.IGNORECASE)
    words = [w for w in re.split(r"[^\wа-яА-Я]+", text) if len(w) > 2]
    return " ".join(words[:5]).strip()


async def _find_object_candidates(
    service: MapObjectService, query: str, *, limit: int = 5
) -> list[tuple[int, str, str | None]]:
    normalized_query = _normalize_text(query)
    query_terms = [t for t in normalized_query.split(" ") if t]
    if not query_terms:
        return []
    objects = await service.list_all()
    scored: list[tuple[int, int, str, str | None]] = []
    for obj in objects:
        haystack = _normalize_text(f"{obj.name} {obj.address or ''}")
        if not haystack:
            continue
        score = sum(1 for term in query_terms if term in haystack)
        if score > 0:
            scored.append((score, obj.id, obj.name, obj.address))
    scored.sort(key=lambda row: (-row[0], row[2]))
    return [(obj_id, name, address) for _, obj_id, name, address in scored[:limit]]


async def _chat_openrouter(api_messages: list[dict[str, str]]) -> str:
    url = f"{settings.OPENROUTER_BASE_URL.rstrip('/')}/chat/completions"
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            resp = await client.post(
                url,
                headers={
                    "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.OPENROUTER_MODEL,
                    "messages": api_messages,
                    "max_tokens": 1024,
                }
            )
    except httpx.RequestError as exc:
        logger.exception("OpenRouter request failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Не удалось связаться с OpenRouter. Попробуйте позже.",
        ) from exc

    if resp.status_code != 200:
        logger.error("OpenRouter error %s: %s", resp.status_code, resp.text[:500])
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="OpenRouter вернул ошибку. Попробуйте позже.",
        )

    try:
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        # Some providers can return segmented content blocks.
        if isinstance(content, list):
            content = "".join(
                part.get("text", "")
                for part in content
                if isinstance(part, dict)
            )
    except (KeyError, IndexError, TypeError) as exc:
        logger.exception("Unexpected OpenRouter response: %s", resp.text[:500])
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Некорректный ответ OpenRouter.",
        ) from exc

    return str(content or "").strip() or "…"


async def _chat_openai(api_messages: list[dict[str, str]]) -> str:
    url = f"{settings.OPENAI_BASE_URL.rstrip('/')}/chat/completions"
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            resp = await client.post(
                url,
                headers={
                    "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.OPENAI_MODEL,
                    "messages": api_messages,
                    "max_tokens": 1024,
                },
            )
    except httpx.RequestError as exc:
        logger.exception("OpenAI request failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Не удалось связаться с сервисом ИИ. Попробуйте позже.",
        ) from exc

    if resp.status_code != 200:
        logger.error("OpenAI error %s: %s", resp.status_code, resp.text[:500])
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Сервис ИИ вернул ошибку. Попробуйте позже.",
        )

    try:
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        logger.exception("Unexpected OpenAI response: %s", resp.text[:500])
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Некорректный ответ сервиса ИИ.",
        ) from exc

    return (content or "").strip() or "…"


@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Чат с ИИ-помощником",
    description="OpenRouter (OPENROUTER_API_KEY) с fallback на OpenAI (OPENAI_API_KEY).",
)
async def chat(
    payload: ChatRequest,
    user_id: int | None = Depends(_optional_user_id),
    service: ComplaintService = Depends(get_complaint_service),
    map_object_service: MapObjectService = Depends(get_map_object_service),
) -> ChatResponse:
    if not settings.ai_assistant_configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "ИИ-помощник не настроен: задайте OPENROUTER_API_KEY для OpenRouter "
                "или OPENAI_API_KEY для fallback на OpenAI."
            ),
        )

    api_messages: list[dict[str, str]] = [{"role": "system", "content": _SYSTEM_PROMPT}]
    serialized_messages = [m.model_dump() for m in payload.messages]
    api_messages.extend(serialized_messages)

    user_text = _last_user_message(serialized_messages)
    object_id, draft_text, draft_is_anonymous, object_query = _parse_create_draft(user_text)
    if _RE_CREATE_COMPLAINT.search(user_text) and (object_id is None or not draft_text):
        return ChatResponse(
            message=(
                "Чтобы создать обращение, пришлите команду в формате:\n"
                "создай обращение по объекту <id>: <текст обращения>\n"
                "или: создай обращение по объекту <название/адрес>: <текст обращения>\n"
                "Пример: создай обращение по объекту 12: не работает освещение."
            )
        )

    previous_assistant = _last_assistant_message(serialized_messages)
    pending_selection = _parse_selection_block(previous_assistant)
    selection_match = _RE_SELECT.search(user_text)
    if pending_selection and selection_match:
        ids, selected_text, selected_anonymous = pending_selection
        selected_index = int(selection_match.group(2)) - 1
        if selected_index < 0 or selected_index >= len(ids):
            return ChatResponse(
                message=f"Неверный номер варианта. Выберите от 1 до {len(ids)}."
            )
        return ChatResponse(
            message=_build_draft_message(
                object_id=ids[selected_index],
                text=selected_text,
                is_anonymous=selected_anonymous,
            )
        )

    if object_id is None and draft_text:
        query = (object_query or _extract_query_from_text(draft_text)).strip()
        candidates = await _find_object_candidates(map_object_service, query)
        if not candidates:
            return ChatResponse(
                message=(
                    "Не нашел подходящий объект по описанию. "
                    "Укажите object_id явно: создай обращение по объекту <id>: <текст>."
                )
            )
        if len(candidates) == 1:
            object_id = candidates[0][0]
        else:
            return ChatResponse(
                message=_build_selection_message(
                    text=draft_text,
                    is_anonymous=draft_is_anonymous,
                    candidates=candidates,
                )
            )

    if object_id is not None and draft_text:
        return ChatResponse(
            message=_build_draft_message(
                object_id=object_id,
                text=draft_text,
                is_anonymous=draft_is_anonymous,
            )
        )

    pending_draft = _parse_draft_from_assistant(previous_assistant)
    if pending_draft and _RE_CONFIRM.search(user_text):
        object_id, complaint_text, is_anonymous = pending_draft
        complaint = await service.create(
            object_id=object_id,
            user_id=None if is_anonymous else user_id,
            text=complaint_text,
            is_anonymous=is_anonymous,
        )
        return ChatResponse(
            message=(
                "Обращение создано.\n"
                f"id: {complaint.id}\n"
                f"object_id: {complaint.object_id}\n"
                f"status: {complaint.status}"
            )
        )

    if settings.openrouter_configured:
        text = await _chat_openrouter(api_messages)
    else:
        text = await _chat_openai(api_messages)

    return ChatResponse(message=text)
