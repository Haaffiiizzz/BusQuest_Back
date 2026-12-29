# BusQuest transit API

Run these commands in PowerShell from BusQuest_Back. The first two are for a new checkout. An existing virtual environment can be reused.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements-api.txt
.\venv\Scripts\python.exe -m uvicorn main.app:app --host 0.0.0.0 --port 8081 --reload
```

Use Ctrl+C to stop a foreground server. Use the default host 127.0.0.1 for computer-only access. Binding to 0.0.0.0 lets a phone reach the public transit data over a trusted network. There is no login.

Open [the interactive route list](http://127.0.0.1:8081/docs) on the computer. The data folder is ignored by Git.

## Reading transit data

For the first download, call `GET /transit?requestedAt=<current Unix milliseconds>`. The response contains `lastChanged` and `routes` keyed by route ID. Route fields include `routeShortName`, `routeLongName`, `routeColor`, `routeType`, `routeUrl`, `routeTextColor`, `routeSortOrder` and `directions`. Save both the timestamp and routes together. The optional request time comes from the client. Only the backend publication time determines freshness.

With a saved copy, call `GET /transit/lastChanged`. The response contains only `lastChanged` in Unix milliseconds. Download the full feed only when this value is greater than the saved time. If either request fails, keep the saved copy and try again on the next open.

Deploy the API and app together. Previous saved files use different field names and require one fresh download. The API converts the original GTFS field names when building the response.

## Publishing an update

Finish writing `data/main/routes.json`, `routes_data.json`, `shapes.json`, `trips.json` and `data/raw gtfs/stops.txt` before publishing. From BusQuest_Back run the following command once per update.

```powershell
python update_transit.py
```

An import script can also call `setLastChanged()` from `update_transit`. To publish manually, set `lastChanged` in `last_changed.json` to a later Unix timestamp in milliseconds. The server reads this small file on each request and rebuilds the full response on the next download after the time changes. Editing the source files alone will not notify devices.

## Expo client

Run Expo and Uvicorn on the same computer. With the API on port 8081, start Expo with `npx expo start --port 8082` to avoid a port conflict. In LAN mode the development client uses the Expo host on port 8081. On a phone, open the computer's LAN address with port 8081 and path `/docs` to check connectivity. If the API runs elsewhere, set `EXPO_PUBLIC_API_URL` in the frontend's `.env.local` to the full base URL and reload Expo. Only use a public address in this variable, never a secret.
