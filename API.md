# BusQuest transit API

Run these commands in PowerShell from BusQuest_Back. The first two are for a new checkout. An existing virtual environment can be reused.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements-api.txt
.\venv\Scripts\python.exe -m uvicorn main.app:app --host 0.0.0.0 --port 8082 --reload
```

Use Ctrl+C to stop a foreground server. Use the default host 127.0.0.1 for computer-only access. Binding to 0.0.0.0 lets a phone reach the public transit data over a trusted network. There is no login.

Open [the interactive route list](http://127.0.0.1:8082/docs) on the computer. The data folder is ignored by Git. Put the local transit files in the paths below before requesting them. Missing files return HTTP 404.

| GET path | File |
| --- | --- |
| `/routes` | `data/main/routes.json` |
| `/routes_data` | `data/main/routes_data.json` |
| `/shapes` | `data/main/shapes.json` |
| `/stops` | `data/main/stops.json` |
| `/stop_times` | `data/main/stop_times.json` |
| `/trips` | `data/main/trips.json` |
| `/route_shapes` | `data/routes/route_shapes.json` |
| `/blue_stops` | `data/routes/BLUE_stops.json` |
| `/gtfs/<filename>` | Each listed file in `data/raw gtfs`, including `routes.txt` and `LICENCE` |

## Route map

GET /routes/BLUE returns both representative directions with destination names, ordered coordinates and stops. Replace BLUE with any key from /routes. The feed refreshes when a source file changes.

## Expo client

Run Expo and Uvicorn on the same computer. In LAN mode the development client uses the Expo host on port 8082. On a phone, open the computer's LAN address with port 8082 and path `/docs` to check connectivity. If the API runs elsewhere, set `EXPO_PUBLIC_API_URL` in the frontend's `.env.local` to the full base URL and reload Expo. Only use a public address in this variable, never a secret.

```ts
import { getRoute, getTransitData, getGtfsText } from '@/api/transit';

const routes = await getTransitData('routes');
const directions = await getRoute('BLUE');
const points = directions[0].coordinates;
const rawRoutes = await getGtfsText('routes.txt');
```

The file endpoints return complete files. The client parses JSON in memory. Avoid fetching the 99 MB stop times file during startup. The backend reads data from disk on each request so replacing an existing data file needs no restart.
