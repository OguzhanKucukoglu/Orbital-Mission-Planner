"""
Orbital Mission Planner - Space Data API Module

Provides the SpaceDataAPI class for fetching real-time data from
NASA, NOAA, and other space data providers, with rate limiting,
specific error handling, and graceful fallbacks.
"""

import logging
import os
import threading
import time
from datetime import datetime

import requests

from type_defs import (
    SpaceWeatherData, ISSLocationData, ISSData,
    XRayFluxData, JWSTData, MarsMissionData,
)

from constants import (
    API_TIMEOUT_DEFAULT, API_TIMEOUT_ISS, API_MIN_REQUEST_INTERVAL,
    NOAA_SOLAR_WIND_URL, NOAA_XRAY_FLUX_URL, ISS_LOCATION_URL,
    DEFAULT_SOLAR_WIND_SPEED, DEFAULT_SOLAR_WIND_DENSITY,
    DEFAULT_XRAY_FLUX, DEFAULT_GEOMAGNETIC_ACTIVITY,
    ACTIVE_MISSIONS, ROCKET_ENGINES,
)
from physics import calculate_fuel_requirements, calculate_fuel_cost, optimize_stages

logger = logging.getLogger(__name__)

# Load environment variables
from dotenv import load_dotenv

load_dotenv()

NASA_API_KEY: str = os.getenv("NASA_API_KEY", "DEMO_KEY")
N2YO_API_KEY: str | None = os.getenv("N2YO_API_KEY", None)


def _default_timestamp() -> str:
    """Return a UTC-formatted timestamp string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M UTC")


def _default_weather() -> dict:
    """Return fallback space weather data."""
    return {
        "solar_wind_speed": DEFAULT_SOLAR_WIND_SPEED,
        "solar_wind_density": DEFAULT_SOLAR_WIND_DENSITY,
        "magnetic_field": 0,
        "temperature": 0,
        "solar_x_ray_flux": DEFAULT_XRAY_FLUX,
        "geomagnetic_activity": DEFAULT_GEOMAGNETIC_ACTIVITY,
        "last_updated": _default_timestamp(),
    }


# Default cache TTL in seconds
DEFAULT_CACHE_TTL: float = 300.0  # 5 minutes
DEFAULT_MAX_RETRIES: int = 3
RETRY_BACKOFF_BASE: float = 0.5  # seconds


class SpaceDataAPI:
    """Client for retrieving real-time space data from public APIs.

    Features:
        - Rate limiting (minimum interval between requests)
        - Response caching with configurable TTL
        - Specific exception handling per error category
        - Graceful fallback to default values on failure
    """

    def __init__(
        self,
        nasa_api_key: str | None = None,
        n2yo_api_key: str | None = None,
        cache_ttl: float = DEFAULT_CACHE_TTL,
    ) -> None:
        self.nasa_api_key = nasa_api_key or NASA_API_KEY
        self.n2yo_api_key = n2yo_api_key or N2YO_API_KEY
        self._last_request_time: float = 0.0
        self._cache: dict[str, tuple[float, dict]] = {}
        self._cache_ttl = cache_ttl
        self._cache_lock = threading.Lock()
        self._max_retries = DEFAULT_MAX_RETRIES

        if self.nasa_api_key == "DEMO_KEY":
            logger.warning(
                "NASA API key not set — using DEMO_KEY with rate limits. "
                "Get a free key at https://api.nasa.gov/"
            )
        if self.n2yo_api_key is None:
            logger.info("N2YO API key not set — satellite tracking unavailable.")

    # --------------------------------------------------------------------- #
    #  Rate Limiting & Caching
    # --------------------------------------------------------------------- #

    def _rate_limit(self) -> None:
        """Enforce minimum interval between outgoing API requests."""
        elapsed = time.time() - self._last_request_time
        if elapsed < API_MIN_REQUEST_INTERVAL:
            time.sleep(API_MIN_REQUEST_INTERVAL - elapsed)
        self._last_request_time = time.time()

    def _get_cached(self, key: str) -> dict | None:
        """Return cached data if still valid, otherwise None (thread-safe)."""
        with self._cache_lock:
            if key in self._cache:
                ts, data = self._cache[key]
                if time.time() - ts < self._cache_ttl:
                    logger.debug("Cache hit for '%s'", key)
                    return data
        return None

    def _set_cache(self, key: str, data: dict) -> None:
        """Store data in the cache (thread-safe)."""
        with self._cache_lock:
            self._cache[key] = (time.time(), data)

    def clear_cache(self) -> None:
        """Invalidate all cached data (thread-safe)."""
        with self._cache_lock:
            self._cache.clear()
        logger.info("API response cache cleared.")

    def _safe_get(self, url: str, timeout: int = API_TIMEOUT_DEFAULT) -> requests.Response | None:
        """Send a GET request with rate limiting, retry, and error handling.

        Retries up to ``_max_retries`` times with exponential backoff on
        transient failures (connection errors, timeouts).

        Returns:
            The Response object on success, or None on failure.
        """
        for attempt in range(self._max_retries):
            self._rate_limit()
            try:
                response = requests.get(url, timeout=timeout)
                response.raise_for_status()
                return response
            except requests.ConnectionError:
                logger.error("Connection failed for %s (attempt %d/%d).",
                             url, attempt + 1, self._max_retries)
            except requests.Timeout:
                logger.error("Timeout after %ds for %s (attempt %d/%d).",
                             timeout, url, attempt + 1, self._max_retries)
            except requests.HTTPError as exc:
                logger.error("HTTP %s for %s", exc.response.status_code, url)
                return None  # Do not retry HTTP errors (4xx/5xx)
            except requests.RequestException as exc:
                logger.error("Request error for %s: %s", url, exc)
                return None  # Unknown error — do not retry

            # Exponential backoff for retryable errors
            if attempt < self._max_retries - 1:
                delay = RETRY_BACKOFF_BASE * (2 ** attempt)
                logger.info("Retrying in %.1fs...", delay)
                time.sleep(delay)

        return None

    # --------------------------------------------------------------------- #
    #  Space Weather
    # --------------------------------------------------------------------- #

    def get_space_weather(self) -> SpaceWeatherData:
        """Fetch current space weather data from NOAA.

        Results are cached for ``cache_ttl`` seconds to reduce API load.

        Returns:
            Dictionary with solar wind speed, density, magnetic field, etc.
            Falls back to defaults on any failure.
        """
        cached = self._get_cached("space_weather")
        if cached is not None:
            return cached

        response = self._safe_get(NOAA_SOLAR_WIND_URL)
        xray_data = self.get_xray_flux()

        if response is not None:
            try:
                data = response.json()
                if data and len(data) > 0:
                    latest = data[-1]
                    result = {
                        "solar_wind_speed": float(latest.get("speed", DEFAULT_SOLAR_WIND_SPEED)),
                        "solar_wind_density": float(latest.get("density", DEFAULT_SOLAR_WIND_DENSITY)),
                        "magnetic_field": float(latest.get("bz", 0)),
                        "temperature": float(latest.get("temperature", 0)),
                        "solar_x_ray_flux": xray_data["flux_level"],
                        "geomagnetic_activity": latest.get("kp_index", DEFAULT_GEOMAGNETIC_ACTIVITY),
                        "last_updated": latest.get("time_tag", _default_timestamp()),
                    }
                    self._set_cache("space_weather", result)
                    return result
            except (ValueError, KeyError) as exc:
                logger.warning("Failed to parse space weather JSON: %s", exc)

        return _default_weather()

    # --------------------------------------------------------------------- #
    #  ISS Data
    # --------------------------------------------------------------------- #

    def get_iss_location(self) -> ISSLocationData:
        """Fetch real-time ISS latitude/longitude.

        Results are cached for ``cache_ttl`` seconds.

        Returns:
            Dictionary with latitude, longitude, timestamp.
        """
        cached = self._get_cached("iss_location")
        if cached is not None:
            return cached

        default = {
            "latitude": 0.0,
            "longitude": 0.0,
            "timestamp": int(datetime.now().timestamp()),
        }

        response = self._safe_get(ISS_LOCATION_URL, timeout=API_TIMEOUT_ISS)
        if response is not None:
            try:
                data = response.json()
                if data and "iss_position" in data:
                    result = {
                        "latitude": float(data["iss_position"].get("latitude", 0)),
                        "longitude": float(data["iss_position"].get("longitude", 0)),
                        "timestamp": data.get("timestamp", int(datetime.now().timestamp())),
                    }
                    self._set_cache("iss_location", result)
                    return result
            except (ValueError, KeyError) as exc:
                logger.warning("Failed to parse ISS location JSON: %s", exc)

        return default

    def get_iss_data(self) -> ISSData:
        """Combine ISS location with static operational data.

        Returns:
            Dictionary with altitude, velocity, crew, lat/lon, etc.
        """
        location = self.get_iss_location()
        return {
            "altitude": 408,       # km (approximate)
            "velocity": 7.66,      # km/s
            "crew": 7,
            "latitude": location.get("latitude", 0),
            "longitude": location.get("longitude", 0),
            "next_event": "Crew change next month",
            "last_updated": _default_timestamp(),
        }

    # --------------------------------------------------------------------- #
    #  JWST & Mars Missions
    # --------------------------------------------------------------------- #

    def get_jwst_data(self) -> JWSTData:
        """Get James Webb Space Telescope operational data (static)."""
        return {
            "distance_from_earth": 1.5e6,  # km
            "status": "Active",
            "current_observation": "Deep space observation",
            "temperature": "-233°C",
            "fuel_remaining": "20 years estimated",
            "last_updated": _default_timestamp(),
        }

    def get_mars_missions(self) -> MarsMissionData:
        """Get Mars rover mission data (static)."""
        return {
            "location": "Jezero Crater",
            "status": "Active",
            "last_activity": "Rock sample collection",
            "temperature": "-63°C",
            "distance_traveled": "12.8 km",
        }

    # --------------------------------------------------------------------- #
    #  X-Ray Flux
    # --------------------------------------------------------------------- #

    def get_xray_flux(self) -> XRayFluxData:
        """Fetch GOES X-Ray flux data from NOAA.

        Results are cached for ``cache_ttl`` seconds.

        Returns:
            Dictionary with flux_level and timestamp.
        """
        cached = self._get_cached("xray_flux")
        if cached is not None:
            return cached

        default = {"flux_level": DEFAULT_XRAY_FLUX, "timestamp": _default_timestamp()}

        response = self._safe_get(NOAA_XRAY_FLUX_URL)
        if response is not None:
            try:
                data = response.json()
                if data and len(data) > 0:
                    latest = data[-1]
                    result = {
                        "flux_level": latest.get("observed_flux", DEFAULT_XRAY_FLUX),
                        "timestamp": latest.get("time_tag", _default_timestamp()),
                    }
                    self._set_cache("xray_flux", result)
                    return result
            except (ValueError, KeyError) as exc:
                logger.warning("Failed to parse X-Ray flux JSON: %s", exc)

        return default

    # --------------------------------------------------------------------- #
    #  Detailed Fuel Calculations
    # --------------------------------------------------------------------- #

    def calculate_detailed_fuel(self, delta_v: float, payload_mass: float) -> dict:
        """Compare fuel requirements across all available rocket engines.

        Args:
            delta_v: Required delta-v (m/s).
            payload_mass: Payload mass (kg).

        Returns:
            Dictionary keyed by engine name with single-stage, optimized,
            fuel cost, and efficiency metrics.
        """
        results = {}

        for engine_name, engine_data in ROCKET_ENGINES.items():
            single_stage = calculate_fuel_requirements(engine_name, delta_v, payload_mass, 1)
            multi_stage = optimize_stages(engine_name, delta_v, payload_mass)

            results[engine_name] = {
                "single_stage": single_stage,
                "optimized": multi_stage,
                "fuel_cost": calculate_fuel_cost(
                    multi_stage["total_fuel_mass"], engine_data["fuel_type"]
                ),
                "efficiency": multi_stage["total_cost"] / payload_mass,
            }

        return results

    # --------------------------------------------------------------------- #
    #  Stub Methods (to be implemented)
    # --------------------------------------------------------------------- #

    def get_nasa_data(self) -> None:
        """Fetch general NASA data. Not yet implemented."""
        logger.debug("get_nasa_data() is not yet implemented.")

    def get_satellite_data(
        self, sat_id: int, lat: float = 0, lng: float = 0, alt: float = 0
    ) -> None:
        """Fetch satellite tracking data via N2YO. Not yet implemented."""
        logger.debug("get_satellite_data() is not yet implemented.")
