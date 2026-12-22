from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.api.exception_handlers import (
    document_read_exception_handler,
    document_too_large_exception_handler,
    duplicate_slug_exception_handler,
    internal_error_exception_handler,
    invalid_credentials_exception_handler,
    invalid_document_exception_handler,
    permission_denied_exception_handler,
    request_validation_exception_handler,
    unsupported_document_exception_handler,
    workspace_limit_exception_handler,
    workspace_not_found_exception_handler,
    workspace_quota_exception_handler,
)
from app.api.middleware import RequestContextMiddleware
from app.api.upload_guard import UploadGuardMiddleware
from app.api.v1.router import router as api_v1_router
from app.core.config import settings
from app.core.exceptions import (
    CredentialVerificationError,
    DocumentDeleteError,
    DocumentReadError,
    DocumentTooLargeError,
    DocumentUploadError,
    DuplicateSlugError,
    InvalidCredentialsError,
    InvalidDocumentError,
    PermissionDeniedError,
    UnsupportedDocumentTypeError,
    WorkspaceLimitExceededError,
    WorkspaceNotFoundError,
    WorkspaceQuotaExceededError,
)
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    configure_logging()
    docs_url = "/docs" if settings.expose_openapi else None
    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        debug=settings.fastapi_debug,
        docs_url=docs_url,
        redoc_url="/redoc" if settings.expose_openapi else None,
        openapi_url="/openapi.json" if settings.expose_openapi else None,
    )
    application.include_router(api_v1_router)
    # O handler padrão do FastAPI devolveria error["input"], inclusive a senha.
    application.add_exception_handler(
        RequestValidationError,
        request_validation_exception_handler,
    )
    application.add_exception_handler(
        InvalidCredentialsError,
        invalid_credentials_exception_handler,
    )
    application.add_exception_handler(
        CredentialVerificationError,
        internal_error_exception_handler,
    )
    application.add_exception_handler(
        DuplicateSlugError,
        duplicate_slug_exception_handler,
    )
    application.add_exception_handler(
        UnsupportedDocumentTypeError,
        unsupported_document_exception_handler,
    )
    application.add_exception_handler(
        InvalidDocumentError,
        invalid_document_exception_handler,
    )
    application.add_exception_handler(
        DocumentTooLargeError,
        document_too_large_exception_handler,
    )
    application.add_exception_handler(
        DocumentDeleteError,
        internal_error_exception_handler,
    )
    application.add_exception_handler(
        DocumentReadError,
        document_read_exception_handler,
    )
    application.add_exception_handler(
        DocumentUploadError,
        internal_error_exception_handler,
    )
    application.add_exception_handler(
        WorkspaceNotFoundError,
        workspace_not_found_exception_handler,
    )
    application.add_exception_handler(
        PermissionDeniedError,
        permission_denied_exception_handler,
    )
    application.add_exception_handler(
        WorkspaceQuotaExceededError,
        workspace_quota_exception_handler,
    )
    application.add_exception_handler(
        WorkspaceLimitExceededError,
        workspace_limit_exception_handler,
    )
    # Ordem: o último adicionado é o mais externo. O guarda fica DENTRO do contexto
    # de request (X-Request-ID nas respostas dele) e antes de qualquer leitura.
    application.add_middleware(UploadGuardMiddleware)
    application.add_middleware(RequestContextMiddleware)
    return application


app = create_app()
