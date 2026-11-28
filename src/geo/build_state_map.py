import geopandas as gpd

from src.config import ROOT
from src.utils.logger import get_logger

logger = get_logger(__name__)

RAW_PATH = ROOT / "data" / "geo" / "india.geojson"
OUT_PATH = ROOT / "data" / "geo" / "india_states.geojson"


def main():
    gdf = gpd.read_file(RAW_PATH)
    logger.info("Read %s district shapes", len(gdf))

    states = gdf.dissolve(by="st_nm").reset_index()
    states["state_name"] = states["st_nm"].str.lower()
    states = states[["state_name", "geometry"]]
    states["geometry"] = states.geometry.simplify(0.01)

    states.to_file(OUT_PATH, driver="GeoJSON")
    size_kb = OUT_PATH.stat().st_size / 1024
    logger.info("Saved %s states, %.0f KB", len(states), size_kb)


if __name__ == "__main__":
    main()