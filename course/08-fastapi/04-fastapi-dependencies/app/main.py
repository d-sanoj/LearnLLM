from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException

from .deps import ServiceDep, SettingsDep, require_api_key

app = FastAPI()


@app.get("/info")
def info(settings: SettingsDep) -> dict[str, str]:
    return {"service": settings.service_name}


@app.get("/tickets/{ticket_id}", dependencies=[Depends(require_api_key)])
def ticket(ticket_id: int, service: ServiceDep) -> dict[str, object]:
    title = service.title(ticket_id)
    if title is None:
        raise HTTPException(404, "not found")
    return {"id": ticket_id, "title": title}
