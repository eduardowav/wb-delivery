"""Coordenadas e distância em linha reta (Haversine) — base do frete RN20 e do CSP RN11.2."""

from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal

from wb.shared_kernel.errors import DomainError
from wb.shared_kernel.money import DecimalLike, to_decimal

EARTH_RADIUS_KM = 6371.0


@dataclass(frozen=True, slots=True, init=False)
class GeoPoint:
    latitude: Decimal
    longitude: Decimal

    def __init__(self, latitude: DecimalLike, longitude: DecimalLike) -> None:
        lat, lon = to_decimal(latitude), to_decimal(longitude)
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise DomainError("COORDENADA_INVALIDA", "Latitude ou longitude fora do intervalo.")
        object.__setattr__(self, "latitude", lat)
        object.__setattr__(self, "longitude", lon)

    @classmethod
    def for_address(cls, latitude: DecimalLike, longitude: DecimalLike) -> GeoPoint:
        """Coordenada de endereço: recusa (0, 0), que zeraria o frete (RN19)."""
        point = cls(latitude, longitude)
        if point.latitude == 0 and point.longitude == 0:
            raise DomainError("COORDENADA_INVALIDA", "Endereço sem coordenada válida.")
        return point

    def distance_km(self, other: GeoPoint) -> Decimal:
        """Distância em linha reta (Haversine). Trigonometria em float; resultado em Decimal."""
        lat1, lat2 = math.radians(self.latitude), math.radians(other.latitude)
        dlat = lat2 - lat1
        dlon = math.radians(other.longitude - self.longitude)
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        km = 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))
        return Decimal(repr(km))
