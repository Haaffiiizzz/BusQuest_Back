from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase

# These tables describe the transit data in PostgreSQL. The live map currently uses the file feed.
class Base(DeclarativeBase):
    pass

class City(Base):
    __tablename__ = "cities"

    __table_args__ = (
        UniqueConstraint("cityName", "province", "country", name="uqCityLocation", postgresql_nulls_not_distinct=True),
    )

    cityId: Mapped[int] = mapped_column("cityId", Integer, primary_key=True, autoincrement=True)
    cityName: Mapped[str] = mapped_column("cityName", String(100), nullable=False)
    province: Mapped[str | None] = mapped_column("province", String(100), nullable=True)
    country: Mapped[str] = mapped_column("country", String(100), nullable=False)
    isActive: Mapped[bool] = mapped_column("isActive", Boolean, default=True)

    activeUsers: Mapped[list["User"]] = relationship(back_populates="activeCity")
    userCities: Mapped[list["UserCity"]] = relationship(back_populates="city")


class User(Base):
    __tablename__ = "users"

    userId: Mapped[UUID] = mapped_column("userId", primary_key=True, default=uuid4)
    username: Mapped[str] = mapped_column("username", String(30), unique=True, nullable=False)
    email: Mapped[str] = mapped_column("email", String(254), unique=True, nullable=False)
    passwordHash: Mapped[str | None] = mapped_column("passwordHash", Text, nullable=True)
    activeCityId: Mapped[int] = mapped_column("activeCityId", ForeignKey("cities.cityId"), nullable=False)
    createdAt: Mapped[datetime] = mapped_column("createdAt", DateTime(timezone=True), server_default=func.now())
    updatedAt: Mapped[datetime] = mapped_column("updatedAt", DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    lastLogin: Mapped[datetime | None] = mapped_column("lastLogin", DateTime(timezone=True), nullable=True)
    isActive: Mapped[bool] = mapped_column("isActive", Boolean, default=True)
    isVerified: Mapped[bool] = mapped_column("isVerified", Boolean, default=False)

    activeCity: Mapped["City"] = relationship(back_populates="activeUsers")
    userCities: Mapped[list["UserCity"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class UserCity(Base):
    __tablename__ = "userCities"

    userId: Mapped[UUID] = mapped_column("userId", ForeignKey("users.userId"), primary_key=True)
    cityId: Mapped[int] = mapped_column("cityId", ForeignKey("cities.cityId"), primary_key=True)
    joinedAt: Mapped[datetime] = mapped_column("joinedAt", DateTime(timezone=True), server_default=func.now())
    lastVisited: Mapped[datetime] = mapped_column("lastVisited", DateTime(timezone=True), server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="userCities")
    city: Mapped["City"] = relationship(back_populates="userCities")




# # A route groups the scheduled trips behind one entry in the Bus routes list.
# class Route(Base):
#     __tablename__ = "routes"

#     routeId: Mapped[str] = mapped_column("route_id", String(50), primary_key=True)
#     routeShortName: Mapped[str | None] = mapped_column("route_short_name", String(50))
#     routeLongName: Mapped[str | None] = mapped_column("route_long_name", String(255))
#     routeType: Mapped[int] = mapped_column("route_type")
#     routeUrl: Mapped[str | None] = mapped_column("route_url", String(500))
#     # The route color corresponds to the badge stripe, map line and stop outlines.
#     routeColor: Mapped[str | None] = mapped_column("route_color", String(6))
#     routeTextColor: Mapped[str | None] = mapped_column("route_text_color", String(6))
#     routeSortOrder: Mapped[int | None] = mapped_column("route_sort_order")

#     trips: Mapped[list["Trip"]] = relationship(back_populates="route")

#     def __repr__(self) -> str:
#         return f"Route(routeId={self.routeId!r}, routeShortName={self.routeShortName!r}, routeLongName={self.routeLongName!r})"


# # Several trips can share one shape when they follow the same streets.
# class Shape(Base):
#     __tablename__ = "shapes"

#     shapeId: Mapped[str] = mapped_column("shape_id", String(50), primary_key=True)

#     trips: Mapped[list["Trip"]] = relationship(back_populates="shape")
#     points: Mapped[list["ShapePoint"]] = relationship(back_populates="shape")

#     def __repr__(self) -> str:
#         return f"Shape(shapeId={self.shapeId!r})"


# # A shape point marks a bend or position along the line. It need not be a boarding stop.
# class ShapePoint(Base):
#     __tablename__ = "shape_points"

#     # Sequence numbers restart for each shape, so both columns identify a point.
#     shapeId: Mapped[str] = mapped_column("shape_id", String(50), ForeignKey("shapes.shape_id"), primary_key=True)
#     shapePtSequence: Mapped[int] = mapped_column("shape_pt_sequence", primary_key=True)
#     shapePtLat: Mapped[float] = mapped_column("shape_pt_lat")
#     shapePtLon: Mapped[float] = mapped_column("shape_pt_lon")

#     shape: Mapped["Shape"] = relationship(back_populates="points")

#     def __repr__(self) -> str:
#         return f"ShapePoint(shapeId={self.shapeId!r}, sequence={self.shapePtSequence!r}, lat={self.shapePtLat!r}, lon={self.shapePtLon!r})"


# # A stop corresponds to a circle on the map. Its name and public code appear when tapped.
# class Stop(Base):
#     __tablename__ = "stops"

#     # The timetable links by internal ID. Riders see the public stop code.
#     stopId: Mapped[str] = mapped_column("stop_id", String(50), primary_key=True)
#     stopCode: Mapped[str | None] = mapped_column("stop_code", String(50))
#     stopName: Mapped[str] = mapped_column("stop_name", String(255))
#     stopLat: Mapped[float] = mapped_column("stop_lat")
#     stopLon: Mapped[float] = mapped_column("stop_lon")
#     stopUrl: Mapped[str | None] = mapped_column("stop_url", String(500))

#     stopTimes: Mapped[list["StopTime"]] = relationship(back_populates="stop")

#     def __repr__(self) -> str:
#         return f"Stop(stopId={self.stopId!r}, stopName={self.stopName!r}, lat={self.stopLat!r}, lon={self.stopLon!r})"


# # A trip is one scheduled run. The app shows one example run per direction.
# class Trip(Base):
#     __tablename__ = "trips"

#     tripId: Mapped[str] = mapped_column("trip_id", String(50), primary_key=True)
#     routeId: Mapped[str] = mapped_column("route_id", String(50), ForeignKey("routes.route_id"))
#     serviceId: Mapped[str] = mapped_column("service_id", String(50))
#     # The headsign supplies the destination label. Direction separates the choices under Switch.
#     tripHeadsign: Mapped[str | None] = mapped_column("trip_headsign", String(255))
#     directionId: Mapped[int | None] = mapped_column("direction_id")
#     blockId: Mapped[str | None] = mapped_column("block_id", String(50))
#     shapeId: Mapped[str] = mapped_column("shape_id", String(50), ForeignKey("shapes.shape_id"))
#     wheelchairAccessible: Mapped[int | None] = mapped_column("wheelchair_accessible")

#     # These links connect a trip to its route, the path it follows and each scheduled stop visit.
#     route: Mapped["Route"] = relationship(back_populates="trips")
#     shape: Mapped["Shape"] = relationship(back_populates="trips")
#     stopTimes: Mapped[list["StopTime"]] = relationship(back_populates="trip")

#     def __repr__(self) -> str:
#         return f"Trip(tripId={self.tripId!r}, routeId={self.routeId!r}, directionId={self.directionId!r}, shapeId={self.shapeId!r})"


# # Stop times describe visits in travel order. Arrival and departure times are not shown on the map.
# class StopTime(Base):
#     __tablename__ = "stop_times"

#     # A trip may visit the same stop twice, so sequence distinguishes the visits.
#     tripId: Mapped[str] = mapped_column("trip_id", String(50), ForeignKey("trips.trip_id"), primary_key=True)
#     stopSequence: Mapped[int] = mapped_column("stop_sequence", primary_key=True)
#     arrivalTime: Mapped[str | None] = mapped_column("arrival_time", String(20))
#     departureTime: Mapped[str | None] = mapped_column("departure_time", String(20))
#     stopId: Mapped[str] = mapped_column("stop_id", String(50), ForeignKey("stops.stop_id"))

#     trip: Mapped["Trip"] = relationship(back_populates="stopTimes")
#     stop: Mapped["Stop"] = relationship(back_populates="stopTimes")

#     def __repr__(self) -> str:
#         return f"StopTime(tripId={self.tripId!r}, stopId={self.stopId!r}, sequence={self.stopSequence!r})"