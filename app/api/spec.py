import yaml
from fastapi import APIRouter, Request
from fastapi.openapi.utils import get_openapi
from fastapi.responses import PlainTextResponse

router = APIRouter(tags=["spec"])


@router.get("/api/spec", response_class=PlainTextResponse)
def get_spec(request: Request) -> str:
    """OpenAPI 스펙을 YAML로 반환. 레거시 SpecController 대응."""
    app = request.app
    schema = get_openapi(
        title=app.title,
        version=app.version,
        routes=app.routes,
    )
    return yaml.safe_dump(schema, allow_unicode=True, sort_keys=False)
