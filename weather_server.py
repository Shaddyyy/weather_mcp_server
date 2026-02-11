from typing import Any
#imports
import httpx
from mcp.server.fastmcp import FastMCP

#instantiation
mcp_server=FastMCP("weather")

#setting up constants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"

#helper function
async def make_news_request(url: str) -> dict[str,Any] | None:
    headers={"User-Agent":USER_AGENT, "Accept":"application/geo-json"}
    async with httpx.AsyncClient() as client:
        try:
            response=await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            '''If the status code is:
                   200–299 → nothing happens
                   400–599 → it raises an exception'''
            return response.json()
        except Exception:
            return None
    
#formatting alert coming from the news api
def format_alert(feature: dict) -> str:
    properties=feature["properties"]
    alert_string=f"""
    Event={properties.get("event", "Unknown")};
    Area={properties.get("areaDesc", "Unknown")};
    Severity={properties.get("severity", "Unknown")};
    Description={properties.get("description", "Unavailable")};
    Instructions={properties.get("instruction", "Unavailable")};
    """
    return alert_string


@mcp_server.tool()
async def get_alerts(state: str) -> str:
    alerts_url=f"{NWS_API_BASE}/alerts/active/area/{state}"
    alerts_result= await make_news_request(alerts_url)

    if not alerts_result or "features" not in alerts_result:
        return f"Unable to get alerts for {state}........./n just for debugging /n {alerts_result}"
    
    if not alerts_result["features"]:
        return f"No active alerts for {state}"
    
    alerts=[format_alert(feature) for feature in alerts_result["features"]]
    return "\n---\n".join(alerts)

@mcp_server.tool()
async def get_forecast(latitude:float ,longitude:float, periods: int = 5) -> str:
    points_url=f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data=await make_news_request(points_url)

    if not points_data:
        return f"Unable to fetch forecast data for latitude {latitude},longitude {longitude}"
    
    forecast_url=points_data["properties"]["forecast"]
    forecast_data=await make_news_request(forecast_url)

    if not forecast_data:
        return f"Unable to fetch forecast data for latitude{latitude},longitude{longitude}"
    
    #printing forecast for the no. of periods sent from the host via client

    forecasts=[]
    for p in forecast_data["properties"]["periods"][:periods]: 
        each_forecast=f"""
          Period: {p["name"]},
          Temperature: {p["temperature"]}°{p["temperatureUnit"]},
          Wind: {p["windSpeed"]} {p["windDirection"]},
          Forecast: {p["detailedForecast"]}
          """
        forecasts.append(each_forecast)

    return "\n---\n".join(forecasts)

def main():
    mcp_server.run(transport="stdio")


if __name__ == "__main__":
    main()





