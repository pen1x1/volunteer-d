from pydantic import BaseModel, Field


class MapObjectRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    address: str | None = Field(None, max_length=512)
    lat: float | None = None
    lng: float | None = None
    object_type: str | None = Field(None, max_length=64)
    external_id: str | None = Field(None, max_length=128)
    source: str = Field("manual", max_length=32)


class MapObjectResponse(BaseModel):
    id: int
    name: str
    address: str | None
    lat: float | None
    lng: float | None
    object_type: str | None
    external_id: str | None
    source: str

    model_config = {"from_attributes": True}
